import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from levels import build_level
from entities import Player, Enemy, Projectile, Pickup
from constants import CHARACTERS
from test_regressions import SilentSounds


class ProgressionIntegration(unittest.TestCase):
    def setUp(self):
        with patch("main.SoundManager", return_value=SilentSounds()):
            self.g = Game()
        self.g.start_stage()

    def tearDown(self):
        pygame.quit()

    def test_level_applies_and_checkpoint_does_not_duplicate(self):
        g = self.g
        p = g.player
        p.hp -= 20
        p.stamina -= 20
        g.capture_checkpoint()
        key = g.level["enemies"][0].xp_key
        gained = g.award_xp(key, 160)
        self.assertEqual(gained.new_level, 2)
        self.assertEqual(p.hp, p.max_hp - 20)
        self.assertEqual(p.stamina, p.max_stamina - 20)
        self.assertGreater(p.attack_damage, CHARACTERS[p.char_id]["attack_dmg"])
        self.assertGreater(g.level_up_timer, 0)
        g.draw_play()
        g.start_stage(True)
        self.assertEqual(g.player.level, 2)
        self.assertEqual(g.award_xp(key, 160).amount, 0)
        g.start_stage()
        self.assertEqual(g.player.level, 2)
        self.assertEqual(g.award_xp(key, 160).amount, 0)
        g.new_campaign()
        self.assertEqual(g.campaign.progress.xp("happidoh"), 0)

    def test_actual_scroll_and_projectile_award(self):
        g = self.g
        p = g.player
        g.level["platforms"] = [pygame.Rect(0, 550, 1000, 100)]
        for name in ("hazards", "moving_plats", "crumble_plats"):
            g.level[name] = []
        scroll = Pickup(p.rect.x+8, p.rect.y+20, "scroll")
        scroll.xp_key = "pickup:test"
        enemy = Enemy("wolf", 230, 500, 0, 1000)
        enemy.xp_key = "enemy:test"
        enemy.update = lambda *a: None
        projectile = Projectile(enemy.rect.centerx, enemy.rect.centery, 0, 0, 999)
        g.level["pickups"] = [scroll]
        g.level["enemies"] = [enemy]
        g.projectiles = [projectile]
        g.update(1/60)
        self.assertTrue(scroll.collected)
        self.assertEqual(len(g.level["enemies"]), 0)
        self.assertEqual(g.campaign.progress.xp("happidoh"), 15 + enemy.pts//10)
        self.assertEqual(p.score, 100 + enemy.pts)

    def test_keys_stable_for_seed(self):
        a, b = build_level(5, seed=987), build_level(5, seed=987)
        for group in ("enemies", "pickups"):
            ka, kb = [[item.xp_key for item in level[group]] for level in (a,b)]
            self.assertEqual(ka, kb)
            self.assertEqual(len(ka), len(set(ka)))

    def test_clear_grants_once_and_party_screen(self):
        g = self.g
        g.begin_stage_clear()
        self.assertEqual(g.campaign.progress.xp("happidoh"), 100)
        g.start_stage()
        g.begin_stage_clear()
        self.assertEqual(g.campaign.progress.xp("happidoh"), 100)
        g.state = "MAP"
        pygame.event.clear()
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p, mod=0))
        g.handle_events()
        self.assertEqual(g.state, "PARTY")
        g.draw_select(party_only=True)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0))
        g.handle_events()
        self.assertEqual(g.state, "MAP")

    def test_levelup_does_not_change_active_attack_or_resurrect(self):
        p = Player("happidoh", 0, 0)
        p.attack_active = 0.1
        p.attack_damage = 36
        p.hp = 0
        p.apply_level(3)
        self.assertEqual(p.attack_damage, 36)
        self.assertEqual(p.hp, 0)
        self.assertEqual(p.level, 3)
