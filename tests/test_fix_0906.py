import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import pygame
from main import Game
from levels import build_level
from party import support_position,SUPPORT_DURATION
from entities import Player
from exploration import position
from test_regressions import SilentSounds,unlock_test_party
from journal_entries import entries
from narrative import choices,with_companions
from story import Scene,Line
from equipment_view import skills_rows

class Fix0906(unittest.TestCase):
    def test_house_document_return_and_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("main.SoundManager",return_value=SilentSounds()):
                g=Game(save_path=Path(tmp)/"save.json")
            try:
                g.campaign.complete(g.campaign.start,100)
                self.assertTrue(g.enter_settlement("posto_bosque"))
                g.street.x=334;self.assertTrue(g.street.toggle_house());g.street.x=407
                for _ in range(2):
                    self.assertTrue(g.interact_settlement())
                    self.assertEqual(g.state,"DOCUMENT")
                    self.assertTrue(g.document_queue[0].text)
                    self.assertTrue(any(r.category=="Lore" and "Caderno" in r.title for r in entries(g.campaign)))
                    g.close_document();self.assertEqual(g.state,"SETTLEMENT")
                self.assertEqual(g.street.x,407)
            finally:pygame.quit()
    def test_support_safe_space(self):
        pygame.init()
        try:
            p=Player("happidoh",0,0);position(p,100,200);p.facing=1
            floor=pygame.Rect(0,200,400,40)
            self.assertEqual(support_position(p,[floor]),(142,200))
            self.assertIsNone(support_position(p,[floor,pygame.Rect(120,100,60,100)]))
            self.assertIsNone(support_position(p,[pygame.Rect(0,200,115,40)]))
            self.assertEqual(SUPPORT_DURATION,1.15)
        finally:pygame.quit()
    def test_early_shrines_and_lore_questions(self):
        for sid in (2,6,11):
            level=build_level(sid,786)
            kinds={m.kind for m in level["landmarks"]}
            self.assertIn("temple",kinds)
            self.assertIn("altar",kinds)
        from campaign import Campaign
        c=Campaign()
        sc=Scene("site:test","Test","Test",(Line("rima","Maelis observou as trilhas."),))
        self.assertEqual(choices(sc,"happidoh",1,c)[1][0].key,"lore:topic:maelis")
        self.assertEqual(with_companions(c,sc,1).lines[0],sc.lines[0])
        self.assertTrue(any(r[0]=="Ultimate" and r[3]=="Não descoberta" for r in skills_rows(c.inventory,c,"happidoh")))
