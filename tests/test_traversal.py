"""Geometria contextual e sequência de conclusão da v0.09.2."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch
import pygame
from constants import CHAR_ORDER, STAGE_INFO
from entities import Player, Pickup
from levels import build_level, RUNWAY, MIN_HEADROOM, MAX_GAP, MAX_STEP
from main import Game
from test_regressions import SilentSounds, unlock_test_party

class TraversalTests(unittest.TestCase):
    def test_geometry_and_context_many_seeds(self):
        for meta in STAGE_INFO:
            for seed in range(10):
                lvl=build_level(meta["id"],seed=seed)
                ground=lvl["ground"]
                self.assertEqual(ground[0].left,0)
                self.assertEqual(ground[-1].right,lvl["width"])
                for left,right in zip(ground,ground[1:]):
                    self.assertLessEqual(right.left-left.right,MAX_GAP)
                    self.assertLessEqual(abs(right.top-left.top),MAX_STEP)
                for r,base_y,_ in lvl["ledges"]:
                    base=next(b for b in ground if b.left<=r.left and r.right<=b.right)
                    self.assertGreaterEqual(base.top-r.bottom,MIN_HEADROOM)
                    self.assertGreaterEqual(r.left-base.left,RUNWAY)
                    self.assertGreaterEqual(base.right-r.right,RUNWAY)
                for cp in lvl["crumble_plats"]:
                    self.assertTrue(cp.context)
                    self.assertTrue(any(r.right==cp.rect.left and r.top==cp.rect.top for r in lvl["platforms"]))
                    self.assertTrue(any(r.left==cp.rect.right and r.top==cp.rect.top for r in lvl["platforms"]))
                for mp in lvl["moving_plats"]:
                    self.assertTrue(mp.context)
                    left,right=next((a,b) for a,b in zip(ground,ground[1:]) if a.right<mp.start_x<b.left)
                    self.assertGreaterEqual(mp.start_y-abs(mp.dy),max(left.top,right.top))
                    self.assertLessEqual(mp.start_x+mp.rect.width,right.left)
                self.assertTrue(lvl["crumble_plats"])
                self.assertTrue(lvl["moving_plats"])
                self.assertGreater(lvl["goal"].x,ground[-1].left+800)

    def test_normal_jump_crosses_every_main_gap_all_heroes(self):
        sounds=SilentSounds()
        for meta in STAGE_INFO:
            lvl=build_level(meta["id"])
            for cid in CHAR_ORDER:
                for a,b in zip(lvl["ground"],lvl["ground"][1:]):
                    p=Player(cid,a.right-42,a.top-Player.STAND_H)
                    p.on_ground=True
                    self.assertTrue(p.try_jump(sounds,lvl["platforms"]))
                    for _ in range(100):
                        keys=defaultdict(bool)
                        keys[pygame.K_d]=p.rect.left < b.left+5
                        wind=-1.35 if meta["theme"]=="desert" and keys[pygame.K_d] else 0
                        p.update(1/60,keys,(False,False,False),lvl["platforms"],[],[],wind,sounds)
                        if p.on_ground and p.rect.left>=b.left and p.rect.bottom==b.top:
                            break
                    else:
                        self.fail(f"Gap {meta['id']} {cid}: {a.right}->{b.left}; {p.rect}")

class CompletionTests(unittest.TestCase):
    def setUp(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            self.g=Game()
        self.g.start_stage()

    def tearDown(self):
        pygame.quit()

    def test_pickups_effect_and_full_health(self):
        g=self.g;p=g.player
        berry=Pickup(p.rect.x+8,p.rect.y+20,"berry")
        scroll=Pickup(p.rect.x+8,p.rect.y+20,"scroll")
        g.level["pickups"]=[berry,scroll]
        g.update(1/60)
        self.assertFalse(berry.collected)
        self.assertTrue(scroll.collected)
        self.assertEqual(p.scrolls,1)
        self.assertEqual(p.score,100)
        p.hp-=12
        g.update(1/60)
        self.assertTrue(berry.collected)
        self.assertEqual(p.hp,p.max_hp)

    def test_stage_clear_once_and_gesture_each_hero(self):
        g=self.g
        unlock_test_party(g)
        for i,cid in enumerate(CHAR_ORDER):
            g.selected_char_idx=i;g.start_stage()
            p=g.player;p.score=120
            p.rect.centerx=g.level["goal"].centerx
            p.rect.bottom=g.level["goal"].bottom
            g.begin_stage_clear()
            self.assertEqual(g.state,"CELEBRATE")
            self.assertEqual(g.total_score,620)
            self.assertFalse(g.projectiles)
            g.begin_stage_clear()
            self.assertEqual(g.total_score,620)
            for _ in range(60):g.update(1/60)
            self.assertEqual(p.state,"victory")
            g.draw_play()
            for _ in range(220):g.update(1/60)
            self.assertEqual(g.state,"STAGE_CLEAR")
            self.assertGreater(p.rect.left,g.level["width"])
            self.assertEqual(p.hp,p.max_hp)
            self.assertEqual(g.total_score,620)

if __name__=="__main__":
    unittest.main()
