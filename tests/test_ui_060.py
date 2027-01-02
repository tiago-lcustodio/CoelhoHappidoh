import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
from collections import defaultdict
import pygame
from main import Game
from campaign import Campaign
from savegame import snapshot,restore
from equipment_view import options,equip
from journal_entries import entries
from exploration import Ladder,Vine,position,attach,follow
from entities import Player
from test_regressions import SilentSounds

class Ui060(unittest.TestCase):
    def test_ownership_and_equipment_roundtrip(self):
        c=Campaign();inv=c.inventory;inv.coins=500
        for k in ("armor","armor_coastal"):self.assertTrue(inv.buy(k,"happidoh",c.story.party)[0])
        self.assertTrue(equip(inv,"happidoh",("hp","armor","")))
        self.assertEqual(inv.stat_bonuses("happidoh")["hp"],12)
        inv.mark(7,"gear:h_boots")
        self.assertTrue(equip(inv,"happidoh",("passive","h_boots","")))
        self.assertAlmostEqual(inv.stat_bonuses("happidoh")["speed"],-.10)  # armadura equipada, botas retiradas
        loaded=restore(snapshot(c,"happidoh"))[0].inventory
        self.assertEqual(loaded.owned_catalog("happidoh"),{"armor","armor_coastal"})
        self.assertEqual(loaded.equipped_for("happidoh","hp"),"armor")
        self.assertIn("h_boots",loaded.disabled_gear["happidoh"])
        self.assertFalse(inv.buy("armor","happidoh",c.story.party)[0])

    def test_journal_no_spoilers_and_keys(self):
        c=Campaign();self.assertEqual([(r.category,r.stage,r.kind) for r in entries(c)],[("Principal",0,"campaign"),("Principal",1,"stage")])
        c.journal.accept(1);c.inventory.mark(1,"cavern:exit:key")
        self.assertTrue(any(r.title=="Chave da saída alternativa" for r in entries(c)))
        self.assertTrue(any(r.category=="Secundárias" and r.stage==1 for r in entries(c)))
        self.assertFalse(any(r.stage>1 for r in entries(c)))

    def test_map_revisit_and_ui(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.state="MAP";self.assertNotIn(g.campaign.node_for_stage(30),g.map_targets())
            g.map_view.draw(g.screen,g.campaign)
            g.open_loadout();g.draw_loadout()
            self.assertEqual(g.loadout_return,"MAP")
            g.state="MAP"
            g.open_journal();g.journal_view.draw(g.screen,g.campaign)
            g.state="MAP";g.campaign.complete(g.campaign.start,100)
            self.assertTrue(g.enter_map_node());self.assertEqual(g.state,"REVISIT")
            g.revisit_middle=True;g.start_stage()
            self.assertTrue(g.level["checkpoint_active"])
            self.assertEqual(g.player.rect.bottom,g.level["checkpoint"].bottom)
            self.assertIsNotNone(g.checkpoint_snapshot)
            g.open_loadout();g.draw_loadout()
            self.assertEqual(g.loadout_return,"PLAY")
        finally:pygame.quit()

    def test_directional_jump_middle_and_vine_facing(self):
        p=Player("happidoh",0,0);l=Ladder(250,100,500,320)
        position(p,250,300);self.assertTrue(attach(p,l,[]))
        follow(p,1/60,defaultdict(bool,{pygame.K_w:True,pygame.K_d:True}),[])
        self.assertIsNone(p.attachment);self.assertEqual(p.vy,p.cfg["jump"])
        self.assertEqual(p.facing,1)
        v=Vine(250,100,180,280,True)
        x,y=v.tip()
        position(p,x,y+p.STAND_H-12)
        self.assertTrue(attach(p,v,[]))
        for key,direction in ((pygame.K_a,-1),(pygame.K_d,1)):
            follow(p,1/60,defaultdict(bool,{key:True}),[])
            self.assertIs(p.attachment,v)
            self.assertEqual(p.facing,direction)
