"""Rede de galerias, quedas, impulso físico e desembarque lateral."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch
import pygame
from levels import build_level
from constants import STAGE_INFO,CHAR_ORDER
from entities import Player
from exploration import Ladder,position,attach
from main import Game
from test_regressions import SilentSounds
from underworld import CaveLink,Spring

class UnderworldTests(unittest.TestCase):
    def tick(self,p,l,key=None):
        p.update(1/60,defaultdict(bool,{key:True} if key else {}),(False,)*3,l["platforms"],[],[],0,SilentSounds(),[])

    def test_connected_geometries(self):
        for meta in STAGE_INFO:
            for seed in range(16):
                l=build_level(meta["id"],seed)
                if l["maritime"] or meta["id"]<3:
                    self.assertFalse(l["cavern_links"]);self.assertFalse(l["springs"]);continue
                galleries=[g for g in l["caverns"] if g.get("soil")]
                self.assertGreaterEqual(len(galleries),1 if meta["id"]<5 else 2)
                roots={g["id"] for g in l["caverns"] if not g.get("soil") or g["spring"] or g["surface_ladder"]}
                graph=defaultdict(set)
                for link in l["cavern_links"]:
                    a,b=link.id.split(":")[1:];graph[a].add(b)
                    self.assertTrue(any(o.id==link.target and o.target==link.id and (o.x,o.feet)==(link.dest_x,link.dest_y) for o in l["cavern_links"]))
                    r=pygame.Rect(link.x-20,link.feet-90,40,90)
                    self.assertFalse(any(r.colliderect(p) for p in l["platforms"]))
                    self.assertTrue(any(r.move(0,1).colliderect(p) for p in l["platforms"]))
                reached=set(roots)
                for _ in range(len(galleries)+2):reached|={b for a in list(reached) for b in graph[a]}
                self.assertTrue({g["id"] for g in galleries}<=reached,(meta["id"],seed))
                for g in galleries:
                    for hole in g["holes"]:self.assertFalse(any(hole.colliderect(p) for p in l["platforms"]))

    def test_drop_and_spring_reaches_surface_all_heroes(self):
        for sid in (5,6,7,14,21,25):
            l=build_level(sid,786)
            for spring in l["springs"]:
                g=next(g for g in l["caverns"] if g.get("spring")==spring)
                toward=pygame.K_d if spring.x<g["host"].centerx else pygame.K_a
                for hero in CHAR_ORDER:
                    p=Player(hero,0,0)
                    position(p,spring.x,spring.surface-10);p.on_ground=False
                    for _ in range(100):
                        self.tick(p,l)
                        if p.on_ground:break
                    self.assertEqual(p.rect.bottom,spring.feet)
                    self.assertTrue(spring.launch(p,l["platforms"]))
                    high=p.rect.bottom
                    for _ in range(100):
                        self.tick(p,l,toward)
                        high=min(high,p.rect.bottom)
                        if p.on_ground:break
                    self.assertLessEqual(high,spring.surface-50)
                    self.assertTrue(p.on_ground)
                    self.assertLess(p.rect.bottom,spring.feet)
    def test_ladder_disembark_both_sides_and_wall(self):
        ladder=Ladder(250,100,500,300)
        for hero in CHAR_ORDER:
            for key,sign in ((pygame.K_a,-1),(pygame.K_d,1)):
                p=Player(hero,0,0);position(p,250,300)
                self.assertTrue(attach(p,ladder,[]))
                self.tick(p,{"platforms":[]},key)
                self.assertIsNone(p.attachment);self.assertFalse(p.on_ground)
                self.assertGreater(sign*(p.rect.centerx-250),0)
                self.assertGreater(p.traversal_cd,0)
                p=Player(hero,0,0);position(p,250,300)
                wall=pygame.Rect(p.rect.right if sign>0 else p.rect.left-40,180,40,200)
                self.assertTrue(attach(p,ladder,[wall]))
                self.tick(p,{"platforms":[wall]},key)
                self.assertIs(p.attachment,ladder)

    def test_game_portal_round_trip_inside_same_level(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.campaign.seed=786;g.stage_idx=6;g.start_stage()
            l=g.level;link=l["cavern_links"][0]
            position(g.player,link.x,link.feet);g.player.on_ground=True
            self.assertTrue(g.interact_exploration())
            self.assertIs(g.level,l);self.assertIsNone(g.room_return)
            self.assertEqual(g.player.rect.midbottom,(link.dest_x,link.dest_y))
            self.assertTrue(g.interact_exploration())
            self.assertEqual(g.player.rect.midbottom,(link.x,link.feet))
            g.draw_play()
        finally:pygame.quit()
