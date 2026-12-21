"""Corda, empunhadura, cadência e sincronização do arqueiro."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import math
from collections import defaultdict
import unittest
import pygame
from assets import AssetManager
from bow_motion import pose,frame,RELEASE,END
from entities import Player
from test_regressions import SilentSounds

class BowTests(unittest.TestCase):
    def setUp(self):
        self.p=Player("happidoh",200,100,loadout={"attack_type":"ranged","primary_style":"bow"})
        self.floor=pygame.Rect(0,172,2000,100);self.p.on_ground=True
        self.shots=[];self.sounds=SilentSounds()
    def tick(self,key=None):
        self.p.update(1/60,defaultdict(bool,{key:True} if key else {}),(False,)*3,[self.floor],[],[],0,self.sounds,self.shots)
    def test_release_clock_movement_and_facing(self):
        p=self.p
        self.assertTrue(p.try_attack(self.shots,self.sounds))
        cooldown=p.attack_timer
        for i in range(1,RELEASE):
            self.tick(pygame.K_a)
            self.assertEqual(frame(p.bow_elapsed),i)
            self.assertFalse(self.shots)
        self.tick(pygame.K_a)
        self.assertEqual(len(self.shots),1)
        shot=self.shots[0]
        self.assertGreater(shot.vx,0)  # direction locked to initial aim
        self.assertEqual(shot.visual_style,"arrow")
        self.assertGreater(shot.pos_x,p.rect.centerx)
        self.assertAlmostEqual(p.attack_timer,cooldown-RELEASE/60)
        self.assertTrue(p.gait_moving)
        for _ in range(END-RELEASE+2):self.tick(pygame.K_a)
        self.assertIsNone(p.bow_elapsed);self.assertEqual(len(self.shots),1)
        self.assertLess(p.rect.x,200)
    def test_cancel_before_release_and_secondary(self):
        p=self.p
        p.try_attack(self.shots,self.sounds);self.tick()
        p.take_damage(10,self.sounds)
        for _ in range(20):self.tick()
        self.assertEqual(self.shots,[]);self.assertIsNone(p.bow_elapsed)
        p.attack_timer=0
        self.assertTrue(p.try_secondary(self.shots,self.sounds))
        self.tick()
        self.assertIsNotNone(p.melee_hitbox);self.assertFalse(self.shots)
    def test_art_joint_lengths_mirror_and_cache(self):
        a=AssetManager();rig=a.rigs[a.actors["hero:happidoh"]]
        for state in ("idle","walk","crouch","jump"):
            images=[]
            for i in range(END+1):
                world,grip,nock,tilt,tension,loaded=pose(rig,state,0,i)
                for side,hand in (("far",grip),("near",nock)):
                    shoulder=world[side+"_upper"][:2];elbow=world[side+"_fore"][:2]
                    self.assertAlmostEqual(math.dist(shoulder,elbow),rig.bones[side+"_fore"]["offset"][1])
                    self.assertAlmostEqual(math.dist(elbow,hand),rig.bones["dagger"]["offset"][1])
                self.assertEqual(loaded,0<i<RELEASE)
                if i>=RELEASE:self.assertEqual(tension,0)
                right=a.armed_hero("happidoh",1,state,0,0,"bow",i)
                left=a.armed_hero("happidoh",-1,state,0,0,"bow",i)
                self.assertEqual(pygame.image.tobytes(pygame.transform.flip(right,True,False),"RGBA"),pygame.image.tobytes(left,"RGBA"))
                self.assertTrue(right.get_rect().contains(right.get_bounding_rect()))
                self.assertIs(right,a.armed_hero("happidoh",1,state,0,0,"bow",i))
                images.append(pygame.image.tobytes(right,"RGBA"))
            self.assertGreater(len(set(images)),8)
            self.assertEqual(images[0],images[-1])
        self.assertLessEqual(a.hero_cache.bytes,a.hero_cache.max_bytes)
