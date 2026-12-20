"""Percursos reais com hitbox e física do jogador, usando Pygame no CI."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch
import pygame
from constants import CHAR_ORDER,STAGE_INFO
from entities import Player
from levels import build_level,active_tunnel
from main import Game
from test_regressions import SilentSounds


class LowerRoutesTests(unittest.TestCase):
    def setUp(self):
        self.sounds=SilentSounds()

    def step(self,p,level,target,wind=0):
        keys=defaultdict(bool)
        if target-p.rect.x>2:keys[pygame.K_d]=True
        elif p.rect.x-target>2:keys[pygame.K_a]=True
        if active_tunnel(level,p.rect):wind=0
        p.update(1/60,keys,(False,False,False),level["platforms"],[],[],wind,self.sounds)

    def land(self,p,level,target,y,wind=0):
        for _ in range(250):
            self.step(p,level,target,wind)
            if p.on_ground and p.rect.bottom==y and abs(p.rect.x-target)<8:return
        self.fail(f"Não alcançou ({target}, {y}): {p.char_id} {p.rect}")

    def test_enter_cross_and_exit_in_both_directions_every_hero(self):
        for meta in STAGE_INFO:
            for seed in (0,1,10,786):
                level=build_level(meta["id"],seed)
                for tunnel in level["tunnels"]:
                    deck,floor,sl,sr=(tunnel[k] for k in ("deck","floor","left_step","right_step"))
                    west,east=level["ground"][tunnel["index"]-1],level["ground"][tunnel["index"]+1]
                    for char in CHAR_ORDER:
                        wind=-1.35 if meta["theme"]=="desert" else 0
                        for reverse in (False,True):
                            if reverse:
                                start,entry,bank,other,step,shaft,target,step_target = (
                                    east.left+5,sr.left-44,east,west,sl,deck.left-43,west.right-45,sl.left+1)
                            else:
                                start,entry,bank,other,step,shaft,target,step_target = (
                                    west.right-45,sl.right+4,west,east,sr,deck.right+3,east.left+5,sr.left+1)
                            player=Player(char,start,bank.top-72)
                            player.on_ground=True
                            self.land(player,level,entry,floor.top,wind)
                            self.land(player,level,shaft,floor.top,wind)
                            self.assertTrue(player.try_jump(self.sounds,level["platforms"]))
                            self.land(player,level,step_target,step.top,wind)
                            self.assertTrue(player.try_jump(self.sounds,level["platforms"]))
                            self.land(player,level,target,other.top,wind)

    def test_happidoh_double_jump_reaches_high_cache(self):
        for stage in range(1,21):
            level=build_level(stage,10)
            high=level["lookouts"][0]
            base=next(b for b in level["ground"] if b.left<=high.left and high.right<=b.right)
            p=Player("happidoh",high.left-80,base.top-72)
            p.on_ground=True
            self.assertTrue(p.try_jump(self.sounds,level["platforms"]))
            for _ in range(23):self.step(p,level,p.rect.x)
            self.assertTrue(p.try_jump(self.sounds,level["platforms"]))
            self.land(p,level,high.centerx-20,high.top)
            self.assertTrue(any(pk.route=="high" and high.left<=pk.rect.x<high.right for pk in level["pickups"]))


class LowerRouteIntegration(unittest.TestCase):
    def test_discovery_loot_and_checkpoint(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game()
        try:
            g.start_stage()
            tunnel=g.level["tunnels"][0]
            pk=next(pk for pk in g.level["pickups"] if pk.route=="lower" and pk.kind=="scroll")
            g.player.rect.topleft=(pk.rect.x,tunnel["floor"].top-72)
            g.player.pos_x,g.player.pos_y=map(float,g.player.rect.topleft)
            g.player.on_ground=True
            g.cam_x=max(0,g.player.rect.centerx-440)
            g.update(1/60)
            self.assertTrue(pk.collected)
            self.assertEqual(g.player.score,100)
            self.assertIn(tunnel["index"],g.level["discovered_tunnels"])
            g.draw_play()
            seed=g.level["seed"]
            g.respawn_pos=g.player.rect.topleft
            g.capture_checkpoint()
            g.start_stage(True)
            self.assertEqual(g.level["seed"],seed)
            self.assertIn(tunnel["index"],g.level["discovered_tunnels"])
            self.assertEqual(g.player.score,100)
            g.start_stage(False)
            self.assertEqual(g.level["seed"],seed)
            self.assertFalse(g.level["discovered_tunnels"])
            self.assertEqual(g.player.score,0)
        finally:
            pygame.quit()
