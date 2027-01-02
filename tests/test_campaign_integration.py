import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from constants import CHAR_ORDER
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

    def drain_dialogue(self):
        g = self.g
        if g.state != "DIALOGUE":
            return None
        scene = g.dialogue
        original_party = g.campaign.story.party
        for i in range(len(scene.lines)):
            self.assertEqual(g.state, "DIALOGUE")
            self.assertEqual(g.dialogue_index, i)
            self.assertEqual(g.campaign.story.party, original_party)
            g.map_view.draw(g.screen, g.campaign)
            g.dialogue_view.draw(g.screen, scene, i, g.time_s)
            if i == 0:
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                                       pos=g.dialogue_view.next_rect.center))
                g.handle_events()
            else:
                self.press(pygame.K_RETURN)
        # Última fala oferece escolhas da v0.90; concluir a resposta escolhida.
        while g.state=="DIALOGUE":
            self.press(pygame.K_RETURN)
        self.assertIn(scene.id, g.campaign.story.seen)
        self.assertIsNone(g.dialogue)
        return scene.id

    def select(self,node, hero=None):

        self.g.campaign.focus = node
        self.press(pygame.K_RETURN)
        scene = self.drain_dialogue()
        if self.g.state=="REVISIT":self.press(pygame.K_1)
        self.assertEqual(self.g.state,"SELECT")
        if hero:
            self.g.selected_char_idx = CHAR_ORDER.index(hero)
        self.press(pygame.K_RETURN)
        self.assertEqual(self.g.state,"PLAY")
        if hero:
            self.assertEqual(self.g.player.char_id, hero)
        return scene

    def finish(self,points=100):
        self.g.player.score += points
        self.g.begin_stage_clear()
        for _ in range(280):
            self.g.update(1/60)
        self.assertEqual(self.g.state,"STAGE_CLEAR")
        self.press(pygame.K_RETURN)
        scene = self.drain_dialogue()
        if scene == "finale":
            self.assertEqual(self.g.state,"EPILOGUE")
            for _ in range(5):
                self.g.epilogue_view.draw(self.g.screen,0.)
                self.press(pygame.K_RETURN)
            self.assertEqual(self.g.state,"SUMMARY")
            self.g.journey_view.draw(self.g.screen,self.g.campaign)
            self.press(pygame.K_RETURN)
            self.assertTrue(self.g.campaign.journey.acknowledged)
        self.assertEqual(self.g.state,"MAP")
        self.g.map_view.draw(self.g.screen,self.g.campaign)
        return scene

    def test_campaign_flow_with_optional_branch_and_replay(self):
        g=self.g
        self.press(pygame.K_RETURN)
        self.assertEqual(g.state,"MAP")
        g.map_view.draw(g.screen,g.campaign)
        g.campaign.focus="forte_aurenval"
        self.press(pygame.K_RETURN)
        self.assertEqual(g.state,"MAP")
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=g.map_view.point(g.campaign.nodes["aurenval"].position)))
        g.handle_events()
        self.assertEqual(g.campaign.focus,"aurenval")
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=g.map_view.start_rect.center))
        g.handle_events()
        self.assertEqual(self.drain_dialogue(),"intro")
        self.assertEqual(g.state,"SELECT")
        self.press(pygame.K_RIGHT)
        self.assertEqual(g.selected_char_idx,0)
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=(600,250)))
        g.handle_events()
        self.assertEqual(g.selected_char_idx,0)
        self.press(pygame.K_RETURN)
        self.assertEqual(g.player.char_id,"happidoh")
        self.assertEqual(self.finish(),"routes")
        self.assertEqual(g.campaign.completed,{"aurenval"})
        self.assertEqual(g.total_score,600)
        self.select("margens")
        self.assertEqual(g.campaign.story.party,("happidoh",))
        self.assertEqual(self.finish(),"forty")
        self.assertEqual(g.campaign.story.party,("happidoh","forty"))
        self.select("depositos", "forty")
        self.finish()
        self.assertEqual(self.select("forte_aurenval","form"),"form")
        self.assertEqual(g.campaign.story.party,("happidoh","forty","form"))
        self.assertEqual(self.finish(),"forte5")
        self.assertFalse(g.campaign.finished)
        self.assertEqual(g.total_score,2400)
        self.assertIsNone(self.select("aurenval","happidoh"))
        self.assertIsNone(self.finish(0))
        self.assertEqual(g.total_score,2400)
        self.select("clareiras")
        self.assertIsNone(self.finish())
        self.assertEqual(g.total_score,3000)
        self.assertEqual(len(g.campaign.completed),5)
        for stage in (6,7,9,10,11,12,14,15,16,17,19,20):
            self.select(g.campaign.node_for_stage(stage),"form")
            scene=self.finish()
            self.assertEqual(scene,{10:"forte10",15:"forte15",20:"ending"}.get(stage))
        self.assertFalse(g.campaign.finished)
        for stage in range(21,31):
            self.select(g.campaign.node_for_stage(stage),"form")
            self.assertEqual(self.finish(),{25:"coastal_victory",28:"towers",30:"finale"}.get(stage))
        self.assertTrue(g.campaign.finished)
        self.assertEqual(len(g.campaign.completed),27)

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

    def test_other_route_unlocks_same_party_and_checkpoint_preserves_hero(self):
        g = self.g
        self.press(pygame.K_RETURN)
        self.select("aurenval")
        self.finish()
        self.select("clareiras")
        self.assertEqual(self.finish(),"forty")
        self.assertEqual(g.campaign.story.party,("happidoh","forty"))
        self.select("depositos","forty")
        g.level["checkpoint_active"] = True
        g.capture_checkpoint()
        g.state = "GAME_OVER"
        self.press(pygame.K_RETURN)
        self.assertEqual(g.player.char_id,"forty")
        self.assertEqual(g.campaign.story.party,("happidoh","forty"))
        self.finish()
        self.assertEqual(self.select("forte_aurenval","form"),"form")
        self.finish()
        self.press(pygame.K_ESCAPE)
        self.press(pygame.K_n)
        self.assertEqual(g.campaign.story.party,("happidoh",))
        self.assertFalse(g.campaign.story.seen)
        self.assertEqual(g.state,"MAP")

    def test_unrecruited_hero_cannot_start(self):
        g = self.g
        g.selected_char_idx = CHAR_ORDER.index("form")
        g.start_stage()
        self.assertEqual(g.player.char_id,"happidoh")
        self.assertEqual(g.available_hero_indices(),(0,))
