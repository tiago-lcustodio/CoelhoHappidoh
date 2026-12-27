"""Regressões da arte de 0.18, áudio e limites de renderização."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import array
import pygame
from assets import AssetManager
from boss_art import part, PALETTES
from audio import SoundManager
from music import TRACKS, pcm
import world_art
from entities import WeatherSystem

class AtmosphereTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.mixer.pre_init(22050,-16,1,512)
        pygame.init()
        pygame.display.set_mode((640,360))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_boss_variants_and_articulated_flips(self):
        a=AssetManager()
        sprites=[]
        for stage in PALETTES:
            self.assertIsNotNone(part(stage,"b_n_head",(80,66)))
            for state in ("idle","patrol","windup_charge","attack_sweep","windup_volley","recover"):
                r=a.boss(stage,1,state,.15);l=a.boss(stage,-1,state,.15)
                self.assertEqual(r.get_size(),a.rigs[a.actors["enemy:nogard_boss"]].size)
                self.assertEqual(pygame.image.tobytes(l,"RGBA"),pygame.image.tobytes(pygame.transform.flip(r,True,False),"RGBA"))
                self.assertGreater(r.get_bounding_rect().height,60)
            sprites.append(pygame.image.tobytes(a.boss(stage,1,"idle",0),"RGBA"))
        self.assertEqual(len(set(sprites)),len(PALETTES))

    def test_biome_parallax_and_clipped_geometry(self):
        s=pygame.Surface((1280,720),pygame.SRCALPHA)
        for theme in world_art.COLORS:
            s.fill((0,0,0,0));self.assertTrue(world_art.draw_background(s,theme,0,0,5))
            a=pygame.image.tobytes(s,"RGBA")
            world_art.draw_background(s,theme,320,1,5)
            self.assertNotEqual(a,pygame.image.tobytes(s,"RGBA"))
            s.fill((0,0,0,0))
            rect=pygame.Rect(12,32,400,240)
            world_art.draw_platform(s,rect,theme)
            self.assertEqual(s.get_bounding_rect(),rect)
        self.assertLessEqual(world_art.layer.cache_info().currsize,18)
        self.assertLessEqual(world_art.terrain.cache_info().currsize,24)

    def test_fog_respects_shelters(self):
        s=pygame.Surface((640,360));s.fill((50,75,90))
        weather=WeatherSystem(640,360,"wetland")
        weather.intensity=1;weather.mode="fog"
        shelter=pygame.Rect(30,180,170,180)
        before=s.subsurface(shelter).copy()
        weather.draw(s,[shelter])
        self.assertEqual(pygame.image.tobytes(before,"RGB"),pygame.image.tobytes(s.subsurface(shelter),"RGB"))
        self.assertNotEqual(s.get_at((300,240))[:3],(50,75,90))

    def test_music_pcm_and_reserved_channels(self):
        for name in TRACKS:
            data=pcm(name,8000);samples=array.array("h");samples.frombytes(data)
            self.assertGreater(len(samples),8000*5)
            self.assertGreater(max(samples),1000)
            self.assertLess(max(map(abs,samples)),32767)
            self.assertEqual(samples[0],0)
            self.assertLess(abs(samples[-1]),50)
        m=SoundManager()
        self.assertTrue(m.enabled)
        m.set_music("hub");self.assertTrue(m.music_channel.get_busy())
        track=m.music_tracks["hub"]
        m.set_music("hub");self.assertIs(m.music_tracks["hub"],track)
        m.set_rain_volume(.8);self.assertTrue(m.rain_channel.get_busy())
        m.set_ambient("surf");self.assertTrue(m.ambient_channel.get_busy())
        m.play("hit")
        self.assertTrue(m.music_channel.get_busy())
        self.assertTrue(m.toggle_mute())
        self.assertEqual(m.music_channel.get_volume(),0)
        self.assertFalse(m.rain_channel.get_busy())
        self.assertFalse(m.ambient_channel.get_busy())
        m.toggle_mute();m.set_music("battle",quiet=True)
        self.assertEqual(m.music_key,"battle")
        self.assertLess(m.music_channel.get_volume(),.2)
