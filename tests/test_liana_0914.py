"""Regressões do conceito A: peças, escala, poses, arco e escada."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from assets import AssetManager
from liana_art import PARTS,part
from bow_motion import pose

class LianaArtTests(unittest.TestCase):
    def test_atlas_and_both_limbs(self):
        a=AssetManager();r=a.rigs[a.actors["hero:liana"]]
        self.assertTrue(r.liana_art)
        self.assertEqual(len(PARTS),9)
        self.assertTrue({"near_thigh","near_boot","far_thigh","far_boot","near_upper","near_fore","far_upper","far_fore","dagger"} <= set(r.order))
        self.assertNotIn("near_ear",r.order)
        for name in r.order:
            if name=="dagger":continue
            image,pivot=part(a.liana_atlas,name,r.bones[name]["region"])
            self.assertGreater(image.get_bounding_rect().height,0)
        self.assertGreater(a.hero("liana").get_bounding_rect().height,a.hero("happidoh").get_bounding_rect().height)
        self.assertEqual(a.hero_ground_y("liana"),135)
        self.assertNotEqual(pygame.image.tobytes(a.hero("liana"),"RGBA"),
                            pygame.image.tobytes(a.hero("liana",state="idle_front"),"RGBA"))

    def test_bow_poses_mirror_and_anchor(self):
        a=AssetManager();r=a.rigs[a.actors["hero:liana"]]
        for state in ("idle","walk","attack","jump","fall","crouch","crouch_walk"):
            for step in (0,4,6,12):
                world,*_=pose(r,state,0,step)
                self.assertIn("near_boot",world)
                right=a.armed_hero("liana",1,state,0,0,"bow",step)
                left=a.armed_hero("liana",-1,state,0,0,"bow",step)
                self.assertEqual(pygame.image.tobytes(pygame.transform.flip(right,1,0),"RGBA"),pygame.image.tobytes(left,"RGBA"))
                self.assertEqual(right.get_size(),(144,161))
                self.assertGreater(right.get_bounding_rect().height,60)
                x,y=a.bow_origin("liana",1,state,0,0,step)
                lx,ly=a.bow_origin("liana",-1,state,0,0,step)
                self.assertAlmostEqual(x,-lx)
                self.assertEqual(y,ly)
        for phase in (0,.25,.5,.75):
            image=a.climb_hero("liana",phase)
            self.assertEqual(image.get_size(),(144,161))
            self.assertGreater(image.get_bounding_rect().height,75)

if __name__=="__main__":unittest.main()
