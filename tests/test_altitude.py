"""Escala 1:3 aferida em superfícies reais, transições e animação de escada."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from collections import defaultdict
import unittest
import pygame
from constants import CHAR_ORDER,STAGE_INFO
from difficulty_curve import altitude_ratio
from entities import Player
from exploration import attach,position
from assets import AssetManager
from levels import build_level
from test_regressions import SilentSounds

class AltitudeTests(unittest.TestCase):
    def test_ratio_and_supported_platforms(self):
        for meta in STAGE_INFO:
            sid=meta["id"]
            for seed in range(12):
                level=build_level(sid,seed)
                self.assertLessEqual(level["ground"][-1].width,1500 if sid in (5,10,15,20,25,28,30) else 1120)
                if sid in (1,2,22,23):
                    self.assertNotIn("altitude_routes",level)
                    continue
                self.assertGreaterEqual(level["vertical_span"],level["width"]*altitude_ratio(sid))
                self.assertGreaterEqual(len(level["altitude_routes"]),1 if sid<5 else 2)
                for path in level["altitude_routes"]:
                    for p in path:
                        l=next(l for l in level["ladders"] if l.top==p.top and p.left<=l.landing_x<=p.right)
                        self.assertTrue(any(q.top==l.bottom and q.left+20<=l.x<=q.right-20 for q in level["platforms"]))
                        self.assertFalse(any(pygame.Rect(l.x-20,l.top-72,40,l.bottom-l.top+72).colliderect(q)
                                             for q in level["platforms"]))
                for door in (d for d in level["portals"] if d.id.startswith("altitude:")):
                    self.assertTrue(any(p.top==door.feet and p.left+20<=door.x<=p.right-20 for p in level["platforms"]))

    def test_climb_phase_render_pause_reverse(self):
        asset=AssetManager()
        level=build_level(6,786)
        l=next(l for l in level["ladders"] if l.bottom-l.top>220)
        for hero in CHAR_ORDER:
            p=Player(hero,0,0)
            position(p,l.x,l.bottom-80)
            self.assertTrue(attach(p,l,level["platforms"]))
            def tick(key=None):
                keys=defaultdict(bool,{key:True} if key else {})
                p.update(1/60,keys,(False,)*3,level["platforms"],[],[],0,SilentSounds(),[])
            frames=[]
            for i in range(8):
                tick(pygame.K_w)
                frames.append(pygame.image.tobytes(asset.hero(hero,state="climb",state_t=asset.gait_time(hero,"climb",p.climb_phase)),"RGBA"))
            self.assertGreater(len(set(frames)),3)
            phase=p.climb_phase
            tick()
            self.assertEqual(p.climb_phase,phase)
            tick(pygame.K_s)
            self.assertLess(p.climb_phase,phase)
