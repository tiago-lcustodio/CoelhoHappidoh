"""Atlas e integração gráfica com SDL headless."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import tempfile
import unittest
from unittest.mock import patch
import pygame

from assets import AssetManager, SurfaceCache, configure_assets
from constants import CHAR_ORDER, STAGE_INFO
from main import Game
from test_regressions import SilentSounds


class CacheTests(unittest.TestCase):
    def test_lru_does_not_grow_unbounded(self):
        c=SurfaceCache(2)
        self.assertEqual(c.get("a",lambda:1),1)
        c.get("b",lambda:2)
        self.assertEqual(c.get("a",lambda:0),1)
        c.get("c",lambda:3)
        self.assertEqual(list(c.items),["a","c"])
        self.assertEqual((c.hits,c.misses),(1,3))


class AssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((320,240))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_atlas_is_available_without_opt_in(self):
        a=AssetManager()
        self.assertFalse(a.errors)
        self.assertIsNotNone(a.atlas)
        self.assertEqual(a.region("torso").get_size(),(36,40))
        self.assertIs(a.region("torso"),a.region("torso"))
        self.assertEqual(a.actors,{"hero:happidoh":"happidoh_aurenval", "enemy:nogard_scout":"nogard_scout_aurenval"})
        self.assertEqual(a.hero("happidoh").get_size(),(112,98))
        self.assertIs(a.hero("happidoh",time_s=.001),a.hero("happidoh",time_s=.002))
        self.assertIs(a.enemy("wolf"),a.enemy("wolf"))

    def test_new_rigs_and_scenery(self):
        a=configure_assets(False)
        for state in a.rigs["happidoh_aurenval"].clips:
            sprite=a.hero("happidoh",1,state,.12)
            self.assertEqual(sprite.get_size(),(112,98))
            self.assertGreater(sprite.get_bounding_rect().height,30)
        for state in a.rigs["nogard_scout_aurenval"].clips:
            sprite=a.enemy("nogard_scout",1,0,state,.12)
            self.assertEqual(sprite.get_size(),(144,86))
            self.assertGreater(sprite.get_bounding_rect().height,30)
        import forest_art
        self.assertTrue(forest_art.available())
        surf=pygame.Surface((320,240),pygame.SRCALPHA)
        self.assertTrue(forest_art.draw_background(surf,100,2))
        surf.fill((0,0,0,0))
        rect=pygame.Rect(13,27,139,45)
        self.assertTrue(forest_art.draw_platform(surf,rect))
        self.assertTrue(rect.contains(surf.get_bounding_rect()))
        forest_art.draw_weather_fog(surf,.8,2)
        self.assertIs(a.scenery_region("oak",(90,140)),a.scenery_region("oak",(90,140)))

    def test_missing_asset_directory_falls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=AssetManager(tmp,preview=True)
            self.assertTrue(a.errors)
            self.assertIsNone(a.atlas)
            self.assertIsNone(a.scenery)
            self.assertIsNone(a.region("missing"))
            self.assertEqual(a.hero("form").get_size(),(112,98))
            self.assertGreater(a.enemy("wolf").get_width(),0)

    def test_all_demo_poses_render_and_flip(self):
        a=AssetManager(preview=True)
        self.assertIn("hero:happidoh",a.actors)
        for state in a.rigs["prototype_oleake"].clips:
            right=a.hero("happidoh",1,state,.06)
            left=a.hero("happidoh",-1,state,.06)
            self.assertEqual(right.get_size(),(112,98))
            self.assertGreater(right.get_bounding_rect().width,10)
            self.assertEqual(pygame.image.tostring(left,"RGBA"),
                             pygame.image.tostring(pygame.transform.flip(right,True,False),"RGBA"))
        self.assertNotEqual(pygame.image.tostring(a.hero("happidoh",1,"attack",0),"RGBA"),
                            pygame.image.tostring(a.hero("happidoh",1,"attack",.07),"RGBA"))
        self.assertEqual(a.portrait("happidoh").get_size(),(52,52))
        self.assertEqual(a.scaled_hero("happidoh",1,"idle",0,(140,122)).get_size(),(140,122))
        self.assertEqual(a.hero("forty").get_size(),(112,98))

    def test_preview_smoke_preserves_gameplay(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(art_preview=True)
        g.draw_title()
        g.draw_select()
        for idx in range(len(STAGE_INFO)):
            g.stage_idx=idx
            for hero in range(len(CHAR_ORDER)):
                g.selected_char_idx=hero
                g.start_stage()
                self.assertEqual(g.player.rect.width,40)
                for _ in range(3):
                    g.update(1/60)
                g.draw_play()
        configure_assets(False)
