"""Combate 0.09: economia de stamina, combos, guarda e especiais."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch

import pygame
from constants import CHAR_ORDER
from entities import Player, Enemy
from main import Game
from test_regressions import SilentSounds, unlock_test_party


class CombatTests(unittest.TestCase):
    def setUp(self):
        self.sounds = SilentSounds()
        self.keys = defaultdict(bool)
        self.shots = []
        self.ground = pygame.Rect(0, 300, 4000, 100)

    def player(self, cid):
        p = Player(cid, 300, 228)
        p.on_ground = True
        return p

    def step(self, p, n=1, mouse=(False, False, False)):
        for _ in range(n):
            p.update(1/60, self.keys, mouse, [self.ground], [], [], 0, self.sounds, self.shots)

    def wait_attack(self, p):
        for _ in range(100):
            if p.attack_timer <= 0:
                return
            self.step(p)
        self.fail("Attack cooldown did not expire")

    def test_combo_damage_and_input_buffer_all_heroes(self):
        for cid in CHAR_ORDER:
            p = self.player(cid)
            self.assertTrue(p.try_attack(self.shots, self.sounds))
            self.assertEqual(p.combo_step, 1)
            while p.attack_timer > .12:
                self.step(p)
            self.assertFalse(p.try_attack(self.shots, self.sounds))
            self.assertTrue(p.attack_buffered)
            for _ in range(12):
                self.step(p)
            self.assertEqual(p.combo_step, 2)
            self.wait_attack(p)
            self.assertTrue(p.try_attack(self.shots, self.sounds))
            self.assertEqual(p.combo_step, 3)
            self.assertEqual(p.attack_damage, round(p.cfg["attack_dmg"]*1.5))
            self.assertEqual(p.stamina, p.max_stamina)
            self.step(p, 120)
            self.assertEqual(p.combo_step, 0)
            self.assertTrue(p.try_attack(self.shots, self.sounds))
            self.assertEqual(p.combo_step, 1)

    def test_dodge_cost_cooldown_and_facing(self):
        for cid in CHAR_ORDER:
            p = self.player(cid)
            self.assertTrue(p.try_dodge(self.sounds))
            self.assertEqual(p.stamina, p.max_stamina-p.cfg["dodge_cost"])
            self.assertFalse(p.try_dodge(self.sounds))
            self.assertFalse(p.take_damage(40,self.sounds,p.rect.centerx+30))
            self.keys[pygame.K_a] = True
            self.step(p, 5)
            self.assertGreater(p.vx, 0)
            self.assertEqual(p.facing, 1)
            self.keys.clear()
            self.step(p, 240)
            self.assertEqual(p.stamina, p.max_stamina)
            p.stamina = 0
            self.assertFalse(p.try_dodge(self.sounds))
            self.assertFalse(p.try_secondary(self.shots,self.sounds))
            self.assertEqual(p.stamina, 0)

    def test_guard_front_back_break_and_rearm(self):
        for scheme in ("modern","classic"):
            with self.subTest(scheme=scheme):
                self.keys.clear()
                p = self.player("forty")
                p.control_scheme=scheme
                def guard(n=1):
                    self.keys[pygame.K_e]=(scheme=="modern")
                    self.step(p,n,mouse=(False,False,scheme=="classic"))
                guard()
                self.assertTrue(p.blocking)
                stamina = p.stamina
                self.assertTrue(p.take_damage(40,self.sounds,p.rect.centerx+50))
                self.assertEqual(p.max_hp-p.hp, 8)
                self.assertEqual(p.stamina, stamina-p.cfg["guard_cost"])
                p.invuln = 0
                hp = p.hp
                p.take_damage(40,self.sounds,p.rect.centerx-50)
                self.assertEqual(hp-p.hp,24)
                p.invuln = 0
                p.stamina = 1
                p.take_damage(40,self.sounds,p.rect.centerx+50)
                self.assertTrue(p.guard_locked)
                self.assertFalse(p.blocking)
                guard(120)
                self.assertFalse(p.blocking)
                self.assertGreater(p.stamina, 1)
                self.keys.clear()
                self.step(p)
                guard()
                self.assertTrue(p.blocking)

    def test_guard_and_attacks_exclude_each_other(self):
        p = self.player("happidoh")
        self.keys[pygame.K_LSHIFT] = True
        self.step(p)
        self.assertTrue(p.blocking)
        self.assertFalse(p.try_attack(self.shots, self.sounds))
        self.assertFalse(p.try_secondary(self.shots, self.sounds))
        self.assertTrue(p.try_dodge(self.sounds))
        self.assertFalse(p.blocking)
        self.assertFalse(p.try_attack(self.shots,self.sounds))

    def test_secondaries_and_actual_hitbox(self):
        for cid in CHAR_ORDER:
            self.shots.clear()
            p = self.player(cid)
            x = p.rect.x
            self.assertTrue(p.try_secondary(self.shots,self.sounds))
            self.assertEqual(p.stamina,p.max_stamina-p.cfg["secondary_cost"])
            self.assertFalse(p.try_secondary(self.shots,self.sounds))
            self.step(p)
            if cid == "form":
                self.assertEqual(len(self.shots),1)
                self.assertEqual(self.shots[0].hits_left,2)
                self.assertEqual(self.shots[0].dmg,p.attack_damage)
            else:
                e = Enemy("nogard_guard",p.rect.right+75,p.rect.y,0,4000)
                self.assertTrue(p.claim_melee_hit(e))
                self.assertFalse(p.claim_melee_hit(e))
            if cid == "forty":
                self.assertGreater(p.rect.x,x)
            self.step(p, 180)
            self.assertEqual(p.secondary_cd,0)
            self.assertTrue(p.try_secondary(self.shots,self.sounds))

    def test_unguarded_damage_cancels_combo_and_hitbox(self):
        p = self.player("happidoh")
        p.try_attack(self.shots,self.sounds)
        self.step(p)
        self.assertIsNotNone(p.melee_hitbox)
        p.take_damage(20,self.sounds,p.rect.centerx-40)
        self.assertEqual(p.combo_step,0)
        self.assertIsNone(p.melee_hitbox)
        self.assertEqual(p.attack_active,0)


class CombatIntegrationTests(unittest.TestCase):
    def test_piercing_hits_two_distinct_targets_only_and_renders(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game()
        unlock_test_party(g)
        g.selected_char_idx=CHAR_ORDER.index("form")
        g.start_stage()
        p=g.player
        p.rect.topleft=(100,228)
        p.pos_x,p.pos_y=100.,228.
        g.level["platforms"]=[pygame.Rect(0,300,3000,150)]
        for k in ("moving_plats","crumble_plats","hazards","pickups"):
            g.level[k]=[]
        enemies=[Enemy("nogard_guard",x,228,0,3000) for x in (156,200,244)]
        # Freeze AI here: test the projectile collision, not adversary timing.
        for e in enemies:
            e.update=lambda *a: None
        g.level["enemies"]=enemies[:]
        p.try_secondary(g.projectiles,g.sounds)
        for _ in range(20):
            g.update(1/60)
            g.draw_play()
        self.assertEqual(enemies[0].max_hp-enemies[0].hp,p.attack_damage)
        self.assertEqual(enemies[1].max_hp-enemies[1].hp,p.attack_damage)
        self.assertEqual(enemies[2].hp,enemies[2].max_hp)
        pygame.quit()
