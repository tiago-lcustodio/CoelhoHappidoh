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
from stage_layout import MAX_ESCARPMENT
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
                    if abs(right.top-left.top)>MAX_STEP:
                        step=next(r for r in lvl["transition_steps"] if r.left==left.right)
                        if abs(right.top-left.top)>MAX_ESCARPMENT:
                            self.assertTrue(any(l.top==min(left.top,right.top) and l.bottom==step.top for l in lvl["cliffs"]))
                        else:
                            self.assertLessEqual(abs(step.top-left.top),MAX_STEP)
                            self.assertLessEqual(abs(right.top-step.top),MAX_STEP)
                for r,base_y,_ in lvl["ledges"]:
                    base=next(b for b in ground if b.left<=r.left and r.right<=b.right)
                    self.assertGreaterEqual(base.top-r.bottom,MIN_HEADROOM)
                    self.assertGreaterEqual(r.left-base.left,RUNWAY)
                    self.assertGreaterEqual(base.right-r.right,RUNWAY)
                for cp in lvl["crumble_plats"]:
                    if getattr(cp,"challenge",False):continue
                    self.assertTrue(cp.context)
                    self.assertTrue(any(r.right==cp.rect.left and r.top==cp.rect.top for r in lvl["platforms"]))
                    self.assertTrue(any(r.left==cp.rect.right and r.top==cp.rect.top for r in lvl["platforms"]))
                for mp in lvl["moving_plats"]:
                    if getattr(mp,"challenge",False):continue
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
            for seed in (0,1,10,786,999,meta["id"]*786):
                lvl=build_level(meta["id"],seed)
                path=sorted(lvl["ground"]+lvl["transition_steps"],key=lambda r:r.left)
                for cid in CHAR_ORDER:
                    for backward in (False,True):
                        route=path[::-1] if backward else path
                        for a,b in zip(route,route[1:]):
                            # Escarpas são verificadas pela suíte de escadas,
                            # não exigem um salto vertical impossível.
                            if abs(a.top-b.top)>MAX_ESCARPMENT:continue
                            p=Player(cid,a.left+5 if backward else a.right-42,a.top-Player.STAND_H)
                            p.on_ground=True
                            self.assertTrue(p.try_jump(sounds,lvl["platforms"]))
                            for _ in range(100):
                                keys=defaultdict(bool)
                                if backward:
                                    keys[pygame.K_a]=p.rect.right>b.right-5
                                else:
                                    keys[pygame.K_d]=p.rect.left<b.left+5
                                wind=(1.35 if backward else -1.35) if meta["theme"]=="desert" else 0
                                p.update(1/60,keys,(False,False,False),lvl["platforms"],[],[],wind,sounds)
                                arrived=p.rect.right<=b.right if backward else p.rect.left>=b.left
                                if p.on_ground and arrived and p.rect.bottom==b.top:
                                    break
                            else:
                                self.fail(f"Gap {meta['id']} seed={seed} {cid} retorno={backward}: {a}->{b}; {p.rect}")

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
            for _ in range(60):g.update(1/60)
            self.assertEqual(p.state,"walk")
            self.assertTrue(p.gait_moving)
            phase=p.gait_phase
            g.update(1/60)
            self.assertNotEqual(phase,p.gait_phase)
            for _ in range(159):g.update(1/60)
            self.assertEqual(g.state,"STAGE_CLEAR")
            self.assertGreater(p.rect.left,g.level["width"])
            self.assertEqual(p.hp,p.max_hp)
            self.assertEqual(g.total_score,620)

if __name__=="__main__":
    unittest.main()
