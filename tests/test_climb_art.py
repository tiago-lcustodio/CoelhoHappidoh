"""Contato da vista traseira com o desenho real da escada."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from assets import AssetManager
from constants import CHAR_ORDER
from climb_art import phase_at,contact,RUNG_SPACING
from entities import Player
from exploration import Ladder,attach,position

class ClimbArtTests(unittest.TestCase):
    def test_planted_hand_and_foot_match_rungs_in_either_direction(self):
        top=37
        for feet in range(top+90,top+245):
            phase=phase_at(top,feet)
            for hand in (False,True):
                for side in (-1,1):
                    dy,planted=contact(phase,side,hand)
                    if planted:
                        rung=(feet+dy-top)/RUNG_SPACING
                        self.assertAlmostEqual(rung,round(rung),places=6)
    def test_all_heroes_back_view_cache_and_bounds(self):
        a=AssetManager()
        for hero in CHAR_ORDER:
            for f in range(36):
                for cap in (None,0,18,36):
                    img=a.climb_hero(hero,f/36,top_clearance=cap)
                    r=img.get_bounding_rect()
                    self.assertGreater(r.top,0)
                    self.assertLess(r.bottom,img.get_height())
                    self.assertEqual(img.get_size(),(144,122))
                    self.assertIs(img,a.climb_hero(hero,f/36,top_clearance=cap))
            self.assertNotEqual(pygame.image.tobytes(a.climb_hero(hero,0),"RGBA"),pygame.image.tobytes(a.climb_hero(hero,.5),"RGBA"))
    def test_previous_facing_does_not_turn_hero_around_on_ladder(self):
        for hero in CHAR_ORDER:
            p=Player(hero,0,0)
            l=Ladder(160,50,400,215)
            position(p,160,250);self.assertTrue(attach(p,l,[]))
            a=pygame.Surface((320,320),pygame.SRCALPHA);b=a.copy()
            p.facing=1;p.draw(a,0)
            p.facing=-1;p.draw(b,0)
            self.assertEqual(pygame.image.tobytes(a,"RGBA"),pygame.image.tobytes(b,"RGBA"))
