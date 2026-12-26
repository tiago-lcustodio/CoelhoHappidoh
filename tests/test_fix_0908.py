import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from types import SimpleNamespace
import pygame
from campaign import Campaign
from compendium import articles,observe_text,encounter,mark
from lore_questions import questions
from field_houses import install,is_house
from exploration import Portal,build_room
from npc_art import world_size
from journal_view import JournalView
from savegame import snapshot,restore

class Fix0908(unittest.TestCase):
    def test_codex_no_spoilers_and_save(self):
        c=Campaign()
        self.assertEqual([r.title for r in articles(c)],["Happidoh"])
        observe_text(c,1,"Maelis Varen conhece o bosque.","rima")
        rows=articles(c)
        self.assertIn("Maelis Varen",[r.title for r in rows])
        self.assertNotIn("Nancy",[r.title for r in rows])
        self.assertIn("mencionado",next(r.body for r in rows if r.title=="Maelis Varen"))
        c.inventory.mark(1,"lore:topic:maelis")
        encounter(c,1,SimpleNamespace(kind="wolf"))
        mark(c,1,"stage:1")
        mark(c,1,"inspect:rabbit_carving")
        new=restore(snapshot(c,"happidoh"))[0]
        self.assertEqual(articles(c),articles(new))
        self.assertIn("Lobo selvagem",[r.title for r in articles(new)])
        self.assertNotIn("Cidadela do Estreito",[r.title for r in articles(new)])
    def test_perspective_house_and_sprite_scale(self):
        self.assertIn("comigo",next(questions("Maelis","rima"))[2])
        self.assertIn("com Rima Vel",next(questions("Maelis","ima"))[2])
        self.assertLess(world_size("rima")[1],world_size("nogard_keeper")[1])
        floor=pygame.Rect(0,550,1000,120)
        level={"stage_id":4,"portals":[Portal("surface",450,550,"Abrigo")],"ground":[floor],"platforms":[floor]}
        install(level)
        p=level["portals"][0]
        self.assertTrue(is_house(p));self.assertEqual((p.id,p.x,p.feet),("surface",450,550))
        room=build_room(4,p,786,"deep_forest")
        self.assertTrue(room["field_house"]);self.assertEqual(room["portals"][0].id,"exit")
    def test_codex_ui(self):
        pygame.init()
        try:
            screen=pygame.display.set_mode((1280,720));c=Campaign()
            observe_text(c,1,"Maelis Varen","rima")
            j=JournalView();j.reset();j.handle_key(pygame.K_b,c)
            self.assertEqual(j.page,"codex");j.draw(screen,c)
            j.handle_key(pygame.K_s,c);j.draw(screen,c)
            j.handle_click(j.tabs["records"].center,c)
            self.assertEqual(j.page,"records")
        finally:pygame.quit()
