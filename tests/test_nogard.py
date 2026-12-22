"""Novos adversários: distribuição, telegráficos e janelas de combate."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from constants import STAGE_INFO
from enemy_design import PROFILES, BOSSES
from stage_catalog import CAVALRY_STAGES
from entities import Enemy, Player
from levels import build_level
from test_regressions import SilentSounds


class NogardTests(unittest.TestCase):
    def setUp(self):
        self.sounds=SilentSounds()
        self.shots=[]

    def enemy(self,kind,x=250,ground=550):
        return Enemy(kind,x,ground-PROFILES[kind].height,0,1600)

    def hero(self,x=350,ground=550):
        return Player("happidoh",x,ground-72)

    def until(self,enemy,hero,state,limit=300):
        for _ in range(limit):
            enemy.update(1/60,hero,self.shots,self.sounds)
            if enemy.ai_state==state:return
        self.fail(f"{enemy.kind} não alcançou {state}: {enemy.ai_state}")

    def test_new_unit_roster_and_placement(self):
        for meta in STAGE_INFO:
            stage=meta["id"]
            for seed in range(20):
                level=build_level(stage,seed)
                kinds={e.kind for e in level["enemies"]}
                self.assertEqual("nogard_lancer" in kinds,stage>=2)
                self.assertEqual("nogard_heavy" in kinds,stage>=4)
                self.assertEqual("nogard_cavalry" in kinds,stage in CAVALRY_STAGES)
                self.assertEqual("nogard_boss" in kinds,stage in BOSSES)
                for e in level["enemies"]:
                    self.assertGreaterEqual(e.rect.left,e.patrol_left)
                    self.assertLessEqual(e.rect.right,e.patrol_right)
                    if e.kind=="nogard_cavalry":
                        seg=next(s for s in level["segments"] if s.x<=e.rect.x<s.right)
                        self.assertEqual(seg.kind,"quiet")
                        self.assertEqual(e.rect.bottom,seg.y)
                        self.assertGreaterEqual(e.patrol_right-e.patrol_left,600)
                        self.assertFalse(any(t["floor"].top==e.rect.bottom and t["floor"].left<=e.rect.centerx<=t["floor"].right for t in level["tunnels"]))

    def test_lancer_windup_direction_and_single_hit(self):
        enemy=self.enemy("nogard_lancer")
        hero=self.hero(316)
        self.until(enemy,hero,"windup")
        self.assertFalse(enemy.claim_player_hit(hero))
        direction=enemy.facing
        hero.rect.x=enemy.rect.x-60
        self.until(enemy,hero,"attack")
        self.assertEqual(enemy.facing,direction)
        self.assertFalse(enemy.claim_player_hit(hero))
        hero.rect.x=enemy.rect.right+25
        self.assertTrue(enemy.claim_player_hit(hero))
        self.assertFalse(enemy.claim_player_hit(hero))
        self.until(enemy,hero,"recover")
        self.assertIsNone(enemy.attack_rect)

    def test_heavy_guard_front_only_and_recovery(self):
        enemy=self.enemy("nogard_heavy")
        hero=self.hero(315)
        self.until(enemy,hero,"guard")
        direction=enemy.facing
        hp=enemy.hp
        enemy.take_damage(40,-direction)
        self.assertEqual(hp-enemy.hp,14)
        hp=enemy.hp
        enemy.take_damage(40,direction)
        self.assertEqual(hp-enemy.hp,40)
        self.until(enemy,hero,"windup")
        self.until(enemy,hero,"attack")
        self.until(enemy,hero,"recover")
        hp=enemy.hp
        enemy.take_damage(40,-direction)
        self.assertEqual(hp-enemy.hp,40)

    def test_cavalry_commits_to_charge_and_stops(self):
        cavalry=self.enemy("nogard_cavalry")
        hero=self.hero(520)
        self.until(cavalry,hero,"windup")
        before=cavalry.rect.x
        direction=cavalry.facing
        hero.rect.x=170
        self.until(cavalry,hero,"attack")
        self.assertEqual(cavalry.facing,direction)
        for _ in range(20):
            cavalry.update(1/60,hero,self.shots,self.sounds)
        self.assertGreater(cavalry.rect.x,before+100)
        self.until(cavalry,hero,"recover")
        self.assertFalse(cavalry.deals_contact_damage)
        self.assertLessEqual(cavalry.rect.right,cavalry.patrol_right)

    def test_archer_announces_before_firing(self):
        archer=self.enemy("nogard_archer")
        hero=self.hero(435)
        archer.shoot_cd=0
        self.until(archer,hero,"windup")
        self.assertFalse(self.shots)
        direction=archer.facing
        hero.rect.x=archer.rect.x-60
        self.until(archer,hero,"attack")
        self.assertEqual(len(self.shots),1)
        self.assertGreater(self.shots[0].vx*direction,0)

    def test_boss_cycles_patterns_and_second_phase_volley(self):
        for phase in (1,2):
            boss=self.enemy("nogard_boss",500)
            hero=self.hero(590)
            if phase==2:boss.hp=boss.max_hp//2
            self.shots=[]
            patterns=[]
            for _ in range(3):
                hero.rect.x=boss.rect.right+10
                self.until(boss,hero,"windup")
                patterns.append(boss.attack_pattern)
                self.assertFalse(boss.deals_contact_damage)
                self.until(boss,hero,"attack")
                if boss.attack_pattern=="volley":
                    self.assertFalse(boss.deals_contact_damage)
                self.until(boss,hero,"recover")
                self.assertFalse(boss.deals_contact_damage)
            self.assertEqual(patterns,["sweep","volley","charge"])
            self.assertEqual(len(self.shots),1 if phase==1 else 3)


    def test_five_commander_patterns(self):
        self.assertEqual(len({spec.name for spec in BOSSES.values()}),5)
        for stage,spec in BOSSES.items():
            boss=next(e for e in build_level(stage,786)["enemies"] if e.kind=="nogard_boss")
            self.assertEqual(boss.boss_name,spec.name)
            for phase in (1,2):
                boss=Enemy("nogard_boss",500,460,0,1800,boss_spec=spec)
                if phase==2:boss.hp=boss.max_hp//2
                hero=self.hero(590)
                self.shots=[]
                patterns=spec.patterns if phase==1 else spec.phase2_patterns
                for pattern in patterns:
                    hero.rect.x=boss.rect.right+10
                    self.until(boss,hero,"windup")
                    self.assertEqual(boss.attack_pattern,pattern)
                    self.until(boss,hero,"attack")
                    self.until(boss,hero,"recover")
                self.assertEqual(len(self.shots),patterns.count("volley")*(spec.volley if phase==2 else 1)+patterns.count("shockwave")*(2 if phase==2 else 1))
