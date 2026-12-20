import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from test_regressions import SilentSounds


class CampaignIntegration(unittest.TestCase):
    def setUp(self):
        with patch("main.SoundManager", return_value=SilentSounds()):
            self.g = Game()
        pygame.event.clear()

    def tearDown(self):
        pygame.quit()

    def press(self,key):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=key,mod=0))
        self.g.handle_events()

    def select(self,node):
        self.g.campaign.focus = node
        self.press(pygame.K_RETURN)
        self.assertEqual(self.g.state,"SELECT")
        self.press(pygame.K_RETURN)
        self.assertEqual(self.g.state,"PLAY")

    def finish(self,points=100):
        self.g.player.score += points
        self.g.begin_stage_clear()
        for _ in range(280):
            self.g.update(1/60)
        self.assertEqual(self.g.state,"STAGE_CLEAR")
        self.press(pygame.K_RETURN)
        self.assertEqual(self.g.state,"MAP")
        self.g.map_view.draw(self.g.screen,self.g.campaign)

    def test_campaign_flow_with_optional_branch_and_replay(self):
        g=self.g
        self.press(pygame.K_RETURN)
        self.assertEqual(g.state,"MAP")
        g.map_view.draw(g.screen,g.campaign)
        g.campaign.focus="nogard"
        self.press(pygame.K_RETURN)
        self.assertEqual(g.state,"MAP")
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=g.map_view.point(g.campaign.nodes["aurenval"].position)))
        g.handle_events()
        self.assertEqual(g.campaign.focus,"aurenval")
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=g.map_view.start_rect.center))
        g.handle_events()
        self.assertEqual(g.state,"SELECT")
        self.press(pygame.K_RETURN)
        self.finish()
        self.assertEqual(g.campaign.completed,{"aurenval"})
        self.assertEqual(g.total_score,600)
        self.select("dunas")
        self.finish()
        self.select("estreito")
        self.finish()
        self.select("nogard")
        self.finish()
        self.assertTrue(g.campaign.finished)
        self.assertEqual(g.total_score,2400)
        self.select("aurenval")
        self.finish(0)
        self.assertEqual(g.total_score,2400)
        self.select("clareiras")
        self.finish()
        self.assertEqual(g.total_score,3000)
        self.assertEqual(len(g.campaign.completed),5)

    def test_cancel_attempt_and_reset(self):
        g=self.g
        self.press(pygame.K_RETURN)
        self.select("aurenval")
        g.player.score += 200
        self.press(pygame.K_ESCAPE)
        g.pause_idx=2
        self.press(pygame.K_RETURN)
        self.assertEqual(g.state,"MAP")
        self.assertEqual(g.total_score,0)
        self.select("aurenval")
        self.finish()
        self.press(pygame.K_ESCAPE)
        self.press(pygame.K_n)
        self.assertEqual(g.state,"MAP")
        self.assertFalse(g.campaign.completed)
        self.assertEqual(g.total_score,0)
