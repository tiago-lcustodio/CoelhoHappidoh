"""Corda, empunhadura, cadência e sincronização do arqueiro."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import math
from collections import defaultdict
import unittest
import pygame
from assets import AssetManager
from bow_motion import pose,frame,RELEASE,END,LOW_CROUCH_HEIGHT,LOW_SHOT_OFFSET
from entities import Player,Enemy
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
    def test_low_shots_hit_real_low_enemy_hitboxes(self):
        from enemy_design import PROFILES
        for kind in ("wolf","scorpion"):
            for direction in (-1,1):
                for moving in (False,True):
                    with self.subTest(kind=kind,direction=direction,moving=moving):
                        p=Player("happidoh",400,100,loadout={"attack_type":"ranged","primary_style":"bow"})
                        p.on_ground=True;p.facing=direction
                        shots=[]
                        keys=defaultdict(bool,{pygame.K_s:True})
                        if moving:keys[pygame.K_d if direction>0 else pygame.K_a]=True
                        p.update(1/60,keys,(False,)*3,[self.floor],[],[],0,self.sounds,shots)
                        self.assertEqual(p.rect.height,LOW_CROUCH_HEIGHT)
                        self.assertEqual(p.rect.bottom,self.floor.top)
                        self.assertTrue(p.try_attack(shots,self.sounds))
                        for _ in range(RELEASE):
                            p.update(1/60,keys,(False,)*3,[self.floor],[],[],0,self.sounds,shots)
                        self.assertEqual(len(shots),1)
                        arrow=shots[0]
                        self.assertAlmostEqual(arrow.pos_y,self.floor.top-LOW_SHOT_OFFSET,delta=2)
                        self.assertGreater(direction*arrow.vx,0)
                        profile=PROFILES[kind]
                        enemy=Enemy(kind,p.rect.centerx+direction*150-profile.width//2,
                                    self.floor.top-profile.height,0,2000)
                        for _ in range(30):
                            arrow.update(1/60,[self.floor])
                            self.assertGreater(arrow.life,0)
                            if arrow.rect.colliderect(enemy.rect):break
                        self.assertTrue(arrow.rect.colliderect(enemy.rect))
                        hp=enemy.hp
                        enemy.take_damage(arrow.dmg,direction,0)
                        self.assertLess(enemy.hp,hp)
                        p.update(1/60,defaultdict(bool),(False,)*3,[self.floor],[],[],0,self.sounds,shots)
                        self.assertEqual(p.rect.height,p.STAND_H)
                        self.assertEqual(p.rect.bottom,self.floor.top)

    def test_ordinary_crouch_and_standing_shot_unchanged(self):
        for hero in ("happidoh","forty","form"):
            p=Player(hero,400,100);p.on_ground=True
            p.update(1/60,defaultdict(bool,{pygame.K_s:True}),(False,)*3,[self.floor],[],[],0,self.sounds,[])
            self.assertEqual(p.rect.height,p.CROUCH_H)
        self.assertTrue(self.p.try_attack(self.shots,self.sounds))
        for _ in range(RELEASE):self.tick()
        self.assertGreater(self.floor.top-self.shots[0].pos_y,40)

    def test_full_extension_and_draw(self):
        a=AssetManager();rig=a.rigs[a.actors["hero:happidoh"]]
        for state in ("idle","walk","jump","crouch","crouch_walk"):
            world,grip,nock,tilt,tension,loaded=pose(rig,state,0,RELEASE-1)
            shoulder=world["far_upper"][:2]
            if not state.startswith("crouch"):
                upper=rig.bones["far_fore"]["offset"][1]
                fore=rig.bones["dagger"]["offset"][1]
                self.assertGreater(math.dist(shoulder,grip)/(upper+fore),.96)
            self.assertGreater(grip[0]-nock[0],10)
            self.assertTrue(loaded)
            self.assertEqual(tension,1)
        self.assertLessEqual(END/60,self.p.cfg["attack_cd"])
        
    def test_art_joint_lengths_mirror_and_cache(self):
        a=AssetManager();rig=a.rigs[a.actors["hero:happidoh"]]
        for state in ("idle","walk","crouch","crouch_walk","jump"):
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
