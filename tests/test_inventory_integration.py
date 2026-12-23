import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from levels import build_level
from inventory import CLEAR_COINS
from test_regressions import SilentSounds


class InventoryIntegration(unittest.TestCase):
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

    def test_shop_controls_gear_and_level_growth(self):
        g=self.g
        inv=g.campaign.inventory
        inv.collect(1,"reward","coin",200)
        g.state="MAP"
        self.press(pygame.K_o)
        self.assertEqual(g.state,"MAP")
        g.campaign.complete(g.campaign.start,100)
        self.press(pygame.K_o)
        self.assertEqual(g.state,"SHOP")
        self.press(pygame.K_DOWN)
        self.press(pygame.K_DOWN)
        self.press(pygame.K_RETURN)
        self.assertIn("weapon",inv.equipment["happidoh"])
        g.inventory_view.draw(g.screen,g.campaign,"happidoh",g.shop_focus,g.shop_message)
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,
            pos=g.inventory_view.row_rects[3].center))
        g.handle_events()
        self.assertIn("armor",inv.equipment["happidoh"])
        self.press(pygame.K_ESCAPE)
        self.assertEqual(g.state,"MAP")
        g.start_stage()
        self.assertEqual(g.player.max_hp,107)
        self.assertEqual(g.player.cfg["attack_dmg"],27)
        g.award_xp("level-test",160)
        self.assertEqual(g.player.max_hp,112)
        self.assertEqual(g.player.cfg["attack_dmg"],28)
        g.draw_play()
        g.draw_select()

    def test_consumption_and_checkpoint_no_duplication(self):
        g=self.g
        inv=g.campaign.inventory
        pk=next(p for p in g.level["pickups"] if p.kind=="bandage")
        g.capture_checkpoint()
        g.player.rect.topleft=(pk.rect.x,pk.base_y+35-g.player.rect.height)
        g.player.pos_x,g.player.pos_y=map(float,g.player.rect.topleft)
        g.update(1/60)
        self.assertEqual(inv.supplies["bandage"],2)
        g.player.hp-=20
        self.press(pygame.K_1)
        self.assertEqual(g.player.hp,g.player.max_hp)
        self.assertEqual(inv.supplies["bandage"],1)
        g.start_stage(True)
        self.assertEqual(inv.supplies["bandage"],1)
        restored=next(p for p in g.level["pickups"] if p.xp_key==pk.xp_key)
        self.assertTrue(restored.collected)
        g.start_stage()
        self.assertTrue(next(p for p in g.level["pickups"] if p.xp_key==pk.xp_key).collected)
        self.assertEqual(inv.supplies["bandage"],1)

    def test_completion_and_new_campaign(self):
        g=self.g
        g.begin_stage_clear()
        self.assertEqual(g.campaign.inventory.coins,20+CLEAR_COINS)
        g.start_stage()
        g.begin_stage_clear()
        self.assertEqual(g.campaign.inventory.coins,20+CLEAR_COINS)
        g.new_campaign()
        self.assertEqual(g.campaign.inventory.coins,20)

    def test_provisions_procedural_placement(self):
        for stage in range(1,21):
            level=build_level(stage,seed=42)
            kinds={pk.kind for pk in level["pickups"]}
            self.assertTrue({"bandage","tonic","coin"}.issubset(kinds))
