"""Compatibilidade dos saves, câmera e coordenadas do relevo."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
import unittest
from unittest.mock import patch
from main import Game
from levels import build_level, draw_platform, draw_tunnel_backdrops
from stage_layout import base_layout
from test_regressions import SilentSounds


class VerticalTests(unittest.TestCase):
    def test_same_reward_ids_as_flat_layout(self):
        for stage in range(1,21):
            for seed in (0,1,786):
                current=build_level(stage,seed)
                with patch("levels.make_layout",base_layout):
                    old=build_level(stage,seed)
                self.assertEqual([(p.xp_key,p.kind,p.rect.x) for p in old["pickups"]],
                                 [(p.xp_key,p.kind,p.rect.x) for p in current["pickups"]])
                self.assertEqual([(e.xp_key,e.kind,e.rect.x) for e in old["enemies"]],
                                 [(e.xp_key,e.kind,e.rect.x) for e in current["enemies"]])

    def test_camera_and_fall_limit(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game()
        try:
            g.stage_idx=19
            g.start_stage()
            for ground in (min(g.level["ground"],key=lambda r:r.top),
                           max(g.level["ground"],key=lambda r:r.top)):
                g.player.rect.bottom=ground.top
                g.player.rect.x=ground.left+80
                g.player.pos_x,g.player.pos_y=map(float,g.player.rect.topleft)
                g.cam_x=max(0,ground.left-400)
                for _ in range(90):g.follow_vertical(1/60)
                self.assertGreaterEqual(g.player.rect.bottom-g.cam_y,469)
                self.assertLessEqual(g.player.rect.bottom-g.cam_y,571)
                g.draw_play()
                self.assertLess(g.player.rect.top,g.level["fall_limit"])
            tunnel=g.level["tunnels"][0]
            floor=tunnel["floor"]
            g.player.rect.bottom=floor.top
            g.player.rect.x=floor.centerx
            g.player.pos_x,g.player.pos_y=map(float,g.player.rect.topleft)
            g.cam_x=floor.centerx-500
            for _ in range(90):g.follow_vertical(1/60)
            sheltered=draw_tunnel_backdrops(g.screen,g.level,"dark_castle",g.cam_x,0,g.cam_y)
            self.assertTrue(any(room.colliderect(g.player.rect.move(-round(g.cam_x),-round(g.cam_y))) for room in sheltered))
            g.update(1/60)
            self.assertGreater(g.player.hp,0)
            g.player.rect.top=g.level["fall_limit"]+10
            g.player.pos_y=float(g.player.rect.y)
            g.update(1/60)
            self.assertEqual(g.state,"GAME_OVER")
        finally:
            pygame.quit()

    def test_platform_render_uses_world_y_without_mutating(self):
        pygame.init()
        surf=pygame.Surface((320,240),pygame.SRCALPHA)
        rect=pygame.Rect(50,850,140,80)
        draw_platform(surf,rect,"meadow",0,cam_y=750)
        self.assertEqual(rect.y,850)
        self.assertEqual(surf.get_bounding_rect().top,100)
        pygame.quit()
