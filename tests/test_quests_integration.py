import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from levels import build_level
from quests import QUESTS
from test_regressions import SilentSounds


class QuestIntegration(unittest.TestCase):
    def setUp(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            self.g=Game()
        self.g.start_stage()
        pygame.event.clear()

    def tearDown(self):
        pygame.quit()

    def press(self,key):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=key,mod=0))
        self.g.handle_events()

    def move(self,x,bottom):
        p=self.g.player
        p.rect.bottomleft=(x,bottom)
        p.pos_x,p.pos_y=map(float,p.rect.topleft)
        p.on_ground=True
        p.vy=0

    def test_dialogue_optional_reward_and_journal(self):
        g=self.g
        q=QUESTS[1]
        self.assertFalse(g.talk_to_npc())
        npc=g.level["npc"]["rect"]
        self.move(npc.x-35,npc.bottom)
        self.press(pygame.K_r)
        self.assertEqual(g.state,"FIELD_DIALOGUE")
        g.draw_play()
        g.dialogue_view.draw(g.screen,g.dialogue,g.dialogue_index,g.time_s)
        self.press(pygame.K_ESCAPE)
        self.assertNotIn(1,g.campaign.journal.accepted)
        self.press(pygame.K_r)
        self.press(pygame.K_RETURN)
        self.press(pygame.K_RETURN)
        self.assertEqual(g.state,"PLAY")
        self.assertIn(1,g.campaign.journal.accepted)
        g.capture_checkpoint()
        record=next(p for p in g.level["pickups"] if p.kind=="record" and p.record_index==0)
        self.move(record.rect.x,record.base_y+35)
        g.update(1/60)
        self.assertTrue(record.collected)
        self.assertIn("record:0",g.campaign.journal.facts[1])
        coins=g.campaign.inventory.coins
        xp=g.campaign.progress.xp("happidoh")
        g.observe_quest("gallery")
        self.assertEqual(g.campaign.inventory.coins,coins+q.coins)
        self.assertEqual(g.campaign.progress.xp("happidoh"),xp+q.xp)
        self.assertIn(1,g.campaign.journal.completed)
        g.start_stage(True)
        self.assertTrue(next(p for p in g.level["pickups"] if p.kind=="record" and p.record_index==0).collected)
        g.observe_quest("gallery")
        self.assertEqual(g.campaign.inventory.coins,coins+q.coins)
        self.press(pygame.K_j)
        self.assertEqual(g.state,"JOURNAL")
        g.journal_view.draw(g.screen,g.campaign,g.journal_focus)
        self.press(pygame.K_ESCAPE)
        self.assertEqual(g.state,"PLAY")
        g.start_stage()
        self.assertTrue(next(p for p in g.level["pickups"] if p.kind=="record" and p.record_index==0).collected)
        g.new_campaign()
        self.assertFalse(g.campaign.journal.completed)

    def test_no_mandatory_quest_and_guaranteed_placement(self):
        g=self.g
        g.begin_stage_clear()
        self.assertEqual(g.state,"CELEBRATE")
        self.assertFalse(g.campaign.journal.accepted)
        for stage,q in QUESTS.items():
            for seed in (42,786,9932):
                level=build_level(stage,seed=seed)
                npc=level["npc"]["rect"]
                self.assertEqual(npc.bottom,level["ground"][0].top)
                self.assertLess(npc.right,level["ground"][0].right)
                self.assertFalse(any(npc.colliderect(e.rect) for e in level["enemies"]))
                records=[p for p in level["pickups"] if p.kind=="record"]
                self.assertEqual([(p.record_index,p.route) for p in records],[(0,"upper"),(1,"lower")])
                for event,_ in q.objectives:
                    if event.startswith("defeat:"):
                        self.assertTrue(any(e.kind==event.split(":")[1] for e in level["enemies"]))
