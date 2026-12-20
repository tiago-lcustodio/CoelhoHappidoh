import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pygame
from assets import AssetManager, SurfaceCache
from animation import resting_pose
from npc_art import npc_sprite, _npc
from campaign import Campaign
from savegame import snapshot, SaveStore
from performance import Performance
from constants import FPS, CHAR_ORDER


class IdlePerformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((320,240))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_hero_rest_sequence(self):
        a=AssetManager()
        for hero in CHAR_ORDER:
            for facing in (-1,1):
                frames=[]
                for t in (0,3.3,4.5,7.7,12):
                    direction,state,elapsed=resting_pose(hero,t,facing)
                    img=a.hero(hero,direction,state,elapsed)
                    frames.append(pygame.image.tostring(img,"RGBA"))
                    self.assertEqual(img.get_size(),(144,122))
                self.assertGreaterEqual(len(set(frames)),4)
                self.assertEqual(resting_pose(hero,4.5,facing)[0],-facing)
                self.assertEqual(resting_pose(hero,7.7,facing)[1],"idle_gear")

    def test_npc_variations_bounded(self):
        images=[pygame.image.tostring(npc_sprite("tima",(68,90),i/5),"RGBA") for i in range(60)]
        self.assertGreater(len(set(images)),5)
        for i in range(300):
            npc_sprite("tima",(40+i%5,60+i%7),i/5)
        self.assertLessEqual(_npc.cache_info().currsize,96)

    def test_cache_byte_budget(self):
        c=SurfaceCache(50,1600)
        for i in range(5):
            c.get(i,lambda:pygame.Surface((20,20),pygame.SRCALPHA))
        self.assertEqual(len(c.items),1)
        self.assertEqual(c.bytes,1600)
        c.get("oversize",lambda:pygame.Surface((21,20),pygame.SRCALPHA))
        self.assertNotIn("oversize",c.items)

    def test_clock_only_save_throttled(self):
        c=Campaign(seed=786)
        with tempfile.TemporaryDirectory() as tmp:
            store=SaveStore(Path(tmp)/"campaign.json")
            store.write(snapshot(c,"happidoh"))
            c.journey.ticks=2*FPS
            self.assertFalse(store.write(snapshot(c,"happidoh"),periodic=True))
            c.inventory.coins+=1
            self.assertTrue(store.write(snapshot(c,"happidoh"),periodic=True))
            c.journey.ticks+=30*FPS
            self.assertTrue(store.write(snapshot(c,"happidoh"),periodic=True))
            c.journey.ticks+=1
            self.assertTrue(store.write(snapshot(c,"happidoh")))

    def test_diagnostic_peak_and_toggle(self):
        p=Performance()
        with patch("performance.resident_mib",side_effect=[100,120,110]):
            p.toggle()
            p.record(15,0);p.record(90,1);p.record(17,12)
            self.assertIn("pico 10 s: 17",p.label())
            self.assertEqual(p.ram_peak,120)
            p.toggle()
            self.assertFalse(p.enabled)
