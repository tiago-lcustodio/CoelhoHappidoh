import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import pygame
from campaign import Campaign
from inventory import Inventory
from hero_gear import owned
from savegame import snapshot,restore
from journal_entries import entries
from journal_view import map_geometry,map_focus
from challenges import validate_pits
from test_regressions import SilentSounds

class Fix0913(unittest.TestCase):
    def test_confirmed_sale_of_active_and_spare(self):
        c=Campaign();inv=c.inventory;h="happidoh";party=c.story.party
        inv.coins=500
        inv.buy("armor",h,party);inv.buy("armor_coastal",h,party)
        self.assertEqual(inv.gear_sale_status(h,"armor"),"Guardado")
        from equipment_view import options
        self.assertEqual([r[1] for r in options(inv,h,True)],["armor"])
        self.assertTrue(inv.sell_equipment(h,"armor",party)[0])
        self.assertFalse(inv.sell_equipment(h,"armor_coastal",party)[0])
        self.assertTrue(inv.sell_equipment(h,"armor_coastal",party,release=True)[0])
        self.assertIsNone(inv.equipped_for(h,"hp"))
        inv.mark(4,"gear:h_bow");inv.mark(7,"gear:h_boots")
        self.assertTrue(inv.sell_equipment(h,"h_bow",party,release=True)[0])
        self.assertNotIn("h_bow",[g.id for g in owned(inv,h)])
        self.assertTrue(inv.sell_equipment(h,"h_boots",party,release=True)[0])
        inv=restore(snapshot(c,h))[0].inventory
        self.assertTrue(inv.buyback(h,"h_bow",party)[0])
        self.assertEqual(inv.gear_sale_status(h,"h_bow"),"Guardado")

    def test_distinct_maps_and_depth_geometry(self):
        c=Campaign();i=c.inventory
        for event in ("chest:upper:chart","chest:sky:map","chest:depth:map","chest:gallery:map"):
            i.mark(4,event)
        i.collect(4,"pickup:new","map")
        maps=[r for r in entries(c) if r.category=="Mapas"]
        self.assertEqual(len(maps),5)
        self.assertEqual(len({r.title for r in maps}),5)
        c=restore(snapshot(c,"happidoh"))[0]
        self.assertEqual(len([r for r in entries(c) if r.category=="Mapas"]),5)
        self.assertEqual(map_geometry(4,42,False,"chest:depth:map")[-1],1280)
        self.assertEqual(map_focus(4,42,False,"chest:depth:map"),(1100,930))

    def test_landing_cannot_be_fatal_pit(self):
        p=pygame.Rect(100,600,100,350)
        level={"fatal_pits":[p],"platforms":[pygame.Rect(110,500,80,22)]}
        validate_pits(level)
        self.assertEqual(level["fatal_pits"],[])
        level={"fatal_pits":[p],"platforms":[]}
        validate_pits(level)
        self.assertEqual(level["fatal_pits"],[p])

    def test_document_only_enter(self):
        from main import Game
        from field_documents import Document
        with TemporaryDirectory() as tmp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(tmp)/"save.json")
            try:
                g.start_stage()
                g.queue_document(Document("Livro","Teste","Conteúdo"))
                for event in (pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=(600,500)),
                              pygame.event.Event(pygame.KEYDOWN,key=pygame.K_SPACE),
                              pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE),
                              pygame.event.Event(pygame.KEYDOWN,key=pygame.K_j)):
                    pygame.event.post(event);g.handle_events()
                    self.assertEqual(g.state,"DOCUMENT")
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN));g.handle_events()
                self.assertEqual(g.state,"PLAY")
            finally:pygame.quit()

    def test_portraits_and_new_sprites(self):
        from assets import AssetManager
        from portrait_view import bust,cast_photo
        from npc_art import npc_sprite,world_size
        pygame.init();pygame.display.set_mode((320,240))
        try:
            a=AssetManager()
            self.assertGreater(a.hero("liana").get_bounding_rect().height,a.hero("happidoh").get_bounding_rect().height)
            for key in ("npc_c29","npc_c13","npc_c22"):
                self.assertIsNotNone(cast_photo(key))
                self.assertEqual(bust(key,(210,230)).get_size(),(210,230))
                self.assertEqual(npc_sprite(key,world_size(key)).get_size(),world_size(key))
        finally:pygame.quit()

if __name__=="__main__":unittest.main()
