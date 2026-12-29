"""Caminhada Nogard: apoio visível em vez de deslize, por classe e escala."""
import math
import os
import unittest
from types import SimpleNamespace
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
from assets import AssetManager
from animation import rotate_offset
from enemy_design import PROFILES
from entities import Enemy
from locomotion import advance_phase, gait_spec, ALIASES
from nogard_motion import FOOT_SOLDIERS, shin_length
from test_regressions import SilentSounds


class NogardGaitTests(unittest.TestCase):
    def test_real_sole_is_planted_in_world_coordinates(self):
        a=AssetManager()
        for kind in (*FOOT_SOLDIERS,"nogard_boarder","nogard_mariner","camouflage_guard"):
            actor=ALIASES.get(kind,kind)
            rig=a.rigs[a.actors["enemy:"+actor]]
            e=Enemy(kind,100,400-PROFILES[kind].height,0,1000)
            scale=e.stature*.85
            for state in ("patrol","chase","retreat","guard_walk"):
                duration=rig.clip(state)["duration"]
                d,stance,lift=gait_spec(kind,state)
                for side,offset in (("near",0.),("far",.5)):
                    def sole(phase):
                        pose=rig.world_pose(state,phase*duration)
                        key=side+"_boot"
                        x,y,angle=pose[key]
                        ox,oy=rotate_offset(0,shin_length(actor)*rig.part_scales[key][1],angle)
                        return x+ox,y+oy
                    for facing in (-1,1):
                        for u in (.12,.4,.7):
                            phase=(stance*u-offset)%1
                            dx=d*scale*stance*.09*facing
                            next_phase=advance_phase(kind,state,phase,dx,facing,facing,scale)
                            x,y=sole(phase);nx,ny=sole(next_phase)
                            self.assertAlmostEqual(x*scale*facing,dx+nx*scale*facing,delta=.02)
                            self.assertAlmostEqual(y,rig.ground_y-1,delta=.02)
                            self.assertAlmostEqual(ny,y,delta=.02)
                    sx,sy=sole(((1+stance)/2-offset)%1)
                    self.assertAlmostEqual(sy,rig.ground_y-1-lift,delta=.02)

    def test_upright_support_and_painted_foot_contact(self):
        a=AssetManager()
        for kind in FOOT_SOLDIERS:
            name=a.actors["enemy:"+kind];rig=a.rigs[name]
            for state in ("patrol","chase","retreat","guard_walk"):
                duration=rig.clip(state)["duration"]
                old=rig.order
                try:
                    rig.order=["near_boot","far_boot"]
                    for i in range(24):
                        t=duration*i/24
                        pose=rig.pose(state,t)
                        self.assertLess(min(abs(pose["near_boot"][2]),abs(pose["far_boot"][2])),24)
                        self.assertLess(abs(pose["body"][2]),8)
                        for phenotype in (0,3):
                            sprite=a._rig_sprite(name,1,state,t,phenotype=phenotype)
                            self.assertAlmostEqual(sprite.get_bounding_rect().bottom,rig.ground_y,delta=1)
                finally:rig.order=old

    def test_heavy_advances_and_guard_steps_back_without_changing_ai(self):
        p=SimpleNamespace(rect=pygame.Rect(850,50,30,70))
        e=Enemy("nogard_heavy",100,400-PROFILES["nogard_heavy"].height,0,1000)
        e.facing=e.gait_facing=1
        origin=e.pos_x
        for _ in range(30): e.update(1/60,p,[],SilentSounds())
        self.assertAlmostEqual(e.pos_x-origin,30*e.speed)
        self.assertAlmostEqual(e.gait_phase,(30*e.speed/(gait_spec(e.kind,"patrol")[0]*e.stature*.85))%1)
        guard=Enemy("nogard_guard",200,300,0,1000)
        guard.ai_state="guard";guard.ai_timer=.8
        p.rect.center=(guard.rect.centerx+40,guard.rect.centery)
        x=guard.pos_x
        guard.update(1/60,p,[],SilentSounds())
        self.assertLess(guard.pos_x,x)
        self.assertEqual(guard.ai_state,"guard")
        self.assertTrue(guard.gait_moving)
        guard.draw(pygame.Surface((1280,720)),0)
