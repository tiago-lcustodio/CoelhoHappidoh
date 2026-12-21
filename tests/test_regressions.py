"""Regressões da v0.08.0; executáveis com SDL headless e Pygame real."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import unittest
from collections import defaultdict
from unittest.mock import patch
import pygame

from constants import STAGE_INFO, CHAR_ORDER
from entities import Player, Enemy, MovingPlatform, CrumblePlatform, Projectile, solid_rects
from levels import build_level
from main import Game
from story import forty_scene, FORM


def unlock_test_party(game):
    """Prepara o grupo completo para testes isolados de combate/arte."""
    game.campaign.story.finish(forty_scene(3))
    game.campaign.story.finish(FORM)


class SilentSounds:
    def play(self, name):
        pass

    def set_rain_volume(self, amount):
        pass

    def set_music(self, key, quiet=False):
        pass

    def set_ambient(self,key):
        pass


class PhysicsTests(unittest.TestCase):
    def setUp(self):
        self.sounds = SilentSounds()
        self.keys = defaultdict(bool)
        self.dt = 1 / 60

    def step(self, player, static=(), moving=(), crumble=()):
        player.update(self.dt, self.keys, (False, False, False), static, moving,
                      crumble, 0, self.sounds)

    def test_one_melee_hit_per_enemy_per_swing(self):
        p = Player("forty", 100, 100)
        e = Enemy("nogard_guard", 150, 100, 0, 400)
        second = Enemy("wolf", 170, 100, 0, 400)
        self.assertTrue(p.try_attack([], self.sounds))
        self.step(p)
        self.assertTrue(p.claim_melee_hit(e))
        self.assertTrue(p.claim_melee_hit(second))
        self.assertFalse(p.claim_melee_hit(e))
        self.assertFalse(p.claim_melee_hit(second))
        for _ in range(30):
            self.step(p)
        e.rect.y = p.rect.y
        self.assertTrue(p.try_attack([], self.sounds))
        self.step(p)
        self.assertTrue(p.claim_melee_hit(e))

    def test_contact_only_in_attack_states(self):
        e = Enemy("nogard_guard", 0, 100, 0, 400)
        for state in ("patrol", "guard", "windup", "retreat"):
            e.ai_state = state
            self.assertFalse(e.deals_contact_damage, state)
        e.ai_state = "attack"
        self.assertTrue(e.deals_contact_damage)
        archer = Enemy("nogard_archer", 0, 100, 0, 400)
        archer.ai_state = "attack"
        self.assertFalse(archer.deals_contact_damage)
        boss = Enemy("nogard_boss", 0, 100, 0, 400)
        boss.ai_state = "chase"
        self.assertFalse(boss.deals_contact_damage)
        boss.ai_state = "attack"
        boss.attack_pattern = "sweep"
        self.assertTrue(boss.deals_contact_damage)

    def test_guard_damage_reflects_reduction_and_clamps_hp(self):
        e = Enemy("nogard_guard", 0, 100, 0, 500)
        e.ai_state = "guard"
        before = e.hp
        self.assertFalse(e.take_damage(40))
        self.assertEqual(before-e.hp, 18)
        self.assertTrue(e.take_damage(999))
        self.assertEqual(e.hp, 0)

    def test_moving_platform_carries_once_each_frame(self):
        mp = MovingPlatform(100, 300, 160, 22, dx=25, dy=36)
        p = Player("happidoh", mp.rect.x+30, mp.rect.top-72)
        self.step(p, moving=[mp])
        self.assertIs(p.riding_platform, mp)
        offset = p.rect.x-mp.rect.x
        for _ in range(240):
            mp.update(self.dt)
            self.step(p, moving=[mp])
            self.assertEqual(p.rect.bottom, mp.rect.top)
            self.assertEqual(p.rect.x-mp.rect.x, offset)
            self.assertTrue(p.on_ground)
        self.assertTrue(p.try_jump(self.sounds))
        self.assertIsNone(p.riding_platform)

    def test_mobility_by_body_type_preserves_collision(self):
        ground = pygame.Rect(0, 200, 1600, 20)
        speeds = []
        for hero in ("happidoh", "form", "forty"):
            observed = []
            for modifier in (None, pygame.K_s, pygame.K_LSHIFT):
                p = Player(hero, 100, 128)
                p.on_ground = True
                self.keys = defaultdict(bool, {pygame.K_d: True})
                if modifier is not None:
                    self.keys[modifier] = True
                self.step(p, static=[ground])
                observed.append(p.vx)
                self.assertEqual(p.rect.size, (40, 46 if modifier == pygame.K_s else 72))
                self.assertEqual(p.rect.bottom, 200)
            speeds.append(observed)
        for fastest, middle, slowest in zip(*speeds):
            self.assertGreater(fastest, middle)
            self.assertGreater(middle, slowest)

    def test_landing_animation_does_not_delay_controls(self):
        from hero_motion import LANDING_TIME
        ground = pygame.Rect(0,200,1600,20)
        for hero in CHAR_ORDER:
            p = Player(hero,100,120)
            p.vy = 10
            self.keys = defaultdict(bool,{pygame.K_d:True})
            self.step(p,static=[ground])
            self.assertTrue(p.just_landed)
            self.assertEqual(p.landing_t, LANDING_TIME[hero])
            self.assertEqual(p.state,"walk")
            self.assertAlmostEqual(p.vx, p.cfg["speed"])
            self.assertTrue(p.try_jump(self.sounds))
            self.assertLess(p.vy,0)

    def test_crouch_cannot_stand_or_jump_under_ceiling(self):
        p = Player("form", 100, 128)
        ground = pygame.Rect(0, 200, 400, 20)
        ceiling = pygame.Rect(0, 110, 400, 40)
        p.on_ground = True
        self.keys[pygame.K_s] = True
        self.step(p, static=[ground])
        self.assertEqual(p.rect.height, p.CROUCH_H)
        self.keys.clear()
        self.step(p, static=[ground, ceiling])
        self.assertTrue(p.crouching)
        self.assertFalse(p.try_jump(self.sounds, [ground, ceiling]))
        self.step(p, static=[ground])
        self.assertFalse(p.crouching)
        self.assertEqual(p.rect.bottom, ground.top)

    def test_dynamic_platforms_block_projectiles_only_when_solid(self):
        mp = MovingPlatform(100, 200, 80, 20)
        cp = CrumblePlatform(250, 200, 80, 20)
        for platform in (mp, cp):
            pr = Projectile(platform.rect.x-10, 210, 10, 0, 10)
            pr.update(self.dt, solid_rects([], [mp], [cp]))
            self.assertEqual(pr.life, 0)
        cp.state = "fall"
        pr = Projectile(240, 210, 10, 0, 10)
        pr.update(self.dt, solid_rects([], [mp], [cp]))
        self.assertGreater(pr.life, 0)

    def test_all_level_bounds_and_spawns(self):
        for info in STAGE_INFO:
            level = build_level(info["id"])
            self.assertTrue(level["platforms"])
            self.assertGreater(level["goal"].left, level["checkpoint"].left)
            self.assertLessEqual(level["goal"].right, level["width"])
            self.assertTrue(all(p.width > 0 and p.right <= level["width"]
                                for p in level["platforms"]))


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        with patch("main.SoundManager", return_value=SilentSounds()):
            self.game = Game()
        self.game.start_stage()

    def test_checkpoint_restores_coherent_snapshot_on_repeated_deaths(self):
        g = self.game
        g.level["checkpoint_active"] = True
        cp = g.level["checkpoint"]
        g.respawn_pos = (cp.x, cp.bottom-80)
        g.player.score = 300
        g.player.scrolls = 2
        g.level["pickups"][0].collected = True
        g.level["enemies"].pop()
        count = len(g.level["enemies"])
        g.capture_checkpoint()
        for _ in range(2):
            g.level["enemies"].pop()
            g.level["pickups"][1].collected = True
            g.player.score = 900
            g.player.scrolls = 5
            g.player.hp = 0
            g.start_stage(True)
            self.assertEqual(g.player.score, 300)
            self.assertEqual(g.player.scrolls, 2)
            self.assertEqual(len(g.level["enemies"]), count)
            self.assertTrue(g.level["pickups"][0].collected)
            self.assertFalse(g.level["pickups"][1].collected)
            self.assertEqual(g.player.hp, g.player.max_hp)
        g.start_stage(False)
        self.assertIsNone(g.checkpoint_snapshot)
        self.assertFalse(g.level["checkpoint_active"])
        self.assertEqual(g.player.scrolls, 0)

    def test_render_and_update_all_stages_and_heroes(self):
        g = self.game
        unlock_test_party(g)
        g.draw_title()
        for stage_idx in range(len(STAGE_INFO)):
            g.stage_idx = stage_idx
            g.draw_select()
            for hero_idx in range(len(CHAR_ORDER)):
                g.selected_char_idx = hero_idx
                g.start_stage()
                self.assertEqual(g.player.char_id, CHAR_ORDER[hero_idx])
                for _ in range(5):
                    g.update(1/60)
                g.draw_play()
                g.draw_pause()


if __name__ == "__main__":
    unittest.main()
