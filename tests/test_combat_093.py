"""Variação de inimigos, segurança de expedições e curva de Nogard."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from enemy_design import PROFILES,VARIANTS
from entities import Enemy,Player
from levels import build_level
from stage_catalog import STAGE_BY_ID,difficulty
from expeditions import EXPEDITIONS,build
from compendium import BEASTS
from test_regressions import SilentSounds

class Combat093(unittest.TestCase):
    def enemy(self,kind):
        return Enemy(kind,300,550-PROFILES[kind].height,0,2000)
    def test_roster_and_spawn(self):
        self.assertEqual(len(PROFILES),21)
        self.assertEqual(len(VARIANTS),7)
        seen=set()
        for stage in range(1,31):
            for seed in (786,123,456,789,1001):
                l=build_level(stage,seed)
                for e in l["enemies"]:
                    if e.kind not in VARIANTS:continue
                    seen.add(e.kind)
                    self.assertIn(e.kind,BEASTS)
                    self.assertGreaterEqual(stage,3)
                    self.assertGreaterEqual(e.rect.left,e.patrol_left)
                    self.assertLessEqual(e.rect.right,e.patrol_right)
                    if e.kind=="scorpion_armored":self.assertEqual(STAGE_BY_ID[stage].theme,"desert")
                    if e.kind=="nogard_slinger":self.assertEqual(STAGE_BY_ID[stage].theme,"ships")
        self.assertEqual(seen,set(VARIANTS))
    def test_behavior(self):
        p=Player("happidoh",380,478); sounds=SilentSounds()
        wolf=self.enemy("wolf_runner");base=self.enemy("wolf")
        for e in (wolf,base):e.update(1/60,p,[],sounds)
        self.assertLess(wolf.ai_timer,base.ai_timer)
        s=self.enemy("scorpion_armored");s.ai_state="windup";s.facing=1
        s.take_damage(20,-1);self.assertEqual(s.max_hp-s.hp,11)
        sh=self.enemy("nogard_shieldbearer");sh.ai_state="guard";sh.facing=1
        sh.take_damage(40,-1);self.assertEqual(sh.max_hp-sh.hp,9)
        sh.take_damage(40,1);self.assertEqual(sh.max_hp-sh.hp,49)
        a=self.enemy("nogard_halberdier");a.ai_state="attack";a.attack_pattern="thrust";a.attack_facing=1
        b=self.enemy("nogard_lancer");b.ai_state="attack";b.attack_pattern="thrust";b.attack_facing=1
        self.assertGreater(a.attack_rect.right,b.attack_rect.right)
        p.rect.x=800
        for k in ("nogard_marksman","nogard_slinger"):
            e=self.enemy(k);e.shoot_cd=0;shots=[]
            if k=="nogard_slinger":p.rect.x=560
            for _ in range(120):
                e.update(1/60,p,shots,sounds)
                if shots:break
            self.assertEqual(len(shots),1)
            self.assertFalse(e.deals_contact_damage)
            if k=="nogard_slinger":
                self.assertLess(shots[0].vy,0);v=shots[0].vy;shots[0].update(.1,[]);self.assertGreater(shots[0].vy,v)
            else:self.assertGreater(shots[0].vx,10)
    def test_bestiary_and_render(self):
        pygame.init()
        try:
            surface=pygame.Surface((1280,720))
            for kind in VARIANTS:
                e=self.enemy(kind)
                e.draw(surface,0)
                e.ai_state="windup";e.draw(surface,0)
        finally:pygame.quit()
    def test_expeditions_and_island(self):
        for exp in EXPEDITIONS:
            level=build(exp,786)
            self.assertTrue(level["hazards"])
            for hz in level["hazards"]:
                g=next(r for r in level["ground"] if r.left<hz.rect.centerx<r.right)
                self.assertGreater(hz.rect.centerx-g.left,100)
                self.assertGreater(g.right-hz.rect.centerx,100)
            for e in level["enemies"]:
                self.assertLessEqual(e.rect.right,e.patrol_right)
            self.assertEqual(len({e.xp_key for e in level["enemies"]}),len(level["enemies"]))
        for stage in range(1,31):
            i=stage-1;early=min(i,4);late=max(0,i-4)
            oldhp=1+.045*early+.049*late+.0012*late*late
            olddmg=1+.031*i+.00052*i*i
            d=difficulty(stage)
            self.assertAlmostEqual(d["hp"],oldhp*(1+.02*max(0,stage-25)),places=3)
            self.assertAlmostEqual(d["dmg"],olddmg*(1+.012*max(0,stage-25)),places=3)
