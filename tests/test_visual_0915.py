"""Regressões de identidade visual: novos atlases, estados e armas."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from assets import AssetManager
from character_art import HEROES,load,DIRECTORY,tile,CIV_CELL,hero_part
from constants import HERO_ORDER
from npc_art import npc_sprite,world_size
from enemy_design import BOSSES
from weapon_motion import pose
from math import dist

class VisualIdentityTests(unittest.TestCase):
    def setUp(self):
        self.a=AssetManager()

    def test_atlases_complete(self):
        for key,count,columns,cell in (
            *((h,9,3,(80,80)) for h in HEROES),
            ("nogard",12,4,(80,80)),("fauna",16,4,(80,80)),
            ("rear",8,4,(80,80)),("nogard_roles",4,4,CIV_CELL),
            ("nogard_civilians",16,4,CIV_CELL),("nogard_special",4,2,CIV_CELL),
            ("oleake_civilians",16,4,CIV_CELL),("oleake_variants",16,4,CIV_CELL)):
            atlas=load(DIRECTORY,key)
            self.assertIsNotNone(atlas,key)
            for i in range(count):self.assertIsNotNone(tile(atlas,i,columns,cell),(key,i))
        # Mesmas regiões e pivôs usados pelo motor, sem esticar colisões.
        for h in HEROES:
            r=self.a.rigs[self.a.actors["hero:"+h]]
            for n,bone in r.bones.items():
                if n in ("tail","dagger"):continue
                old=self.a.region(bone["region"])
                new=hero_part(self.a.paint_atlases[h],n,bone["region"],old,h)
                self.assertEqual(old.get_size(),new.get_size())
                self.assertNotEqual(pygame.image.tobytes(old,"RGBA"),pygame.image.tobytes(new,"RGBA"))

    def test_motion_and_weapons(self):
        styles={"happidoh":("bow",None),"forty":("sword",None),"form":("staff","fireball"),
                "neria":("staff_melee",None),"liana":("bow",None)}
        for h in HERO_ORDER:
            rig=self.a.rigs[self.a.actors["hero:"+h]]
            for style in styles[h]:
                for state in ("idle","walk","jump","fall","crouch","crouch_walk","attack","block","dash","hang","victory"):
                    frames=[]
                    for step in (0,4,6,12):
                        t=rig.clip(state)["duration"]*step/12
                        r=self.a.armed_hero(h,1,state,t,t,style,step) if style else self.a.hero(h,1,state,t)
                        l=self.a.armed_hero(h,-1,state,t,t,style,step) if style else self.a.hero(h,-1,state,t)
                        self.assertEqual(pygame.image.tobytes(pygame.transform.flip(r,True,False),"RGBA"),pygame.image.tobytes(l,"RGBA"))
                        b=r.get_bounding_rect();self.assertGreater(b.h,30);self.assertTrue(r.get_rect().contains(b))
                        frames.append(pygame.image.tobytes(r,"RGBA"))
                    if state in ("walk","attack","jump"):self.assertGreater(len(set(frames)),1,(h,style,state))
            for phase in (0,.25,.5,.75):
                r=self.a.climb_hero(h,phase)
                self.assertGreater(r.get_bounding_rect().height,65)
            if h=="forty":
                world,grip,_=pose(rig,"attack",.08,"sword")
                self.assertAlmostEqual(dist(world["far_fore"][:2],grip),14.0)

    def test_nogard_enemy_art_and_civilians(self):
        for actor in ("nogard_scout","nogard_guard","nogard_archer","nogard_lancer",
                      "nogard_heavy","nogard_boss","nogard_cavalry","wolf","scorpion"):
            r=self.a.rigs[self.a.actors["enemy:"+actor]]
            for state in ("idle","patrol","attack"):
                for phenotype in range(4):
                    im=self.a.enemy(actor,1,0,state,.1,phenotype=phenotype)
                    left=self.a.enemy(actor,-1,0,state,.1,phenotype=phenotype)
                    self.assertEqual(im.get_size(),r.size)
                    self.assertEqual(pygame.image.tobytes(pygame.transform.flip(im,True,False),"RGBA"),pygame.image.tobytes(left,"RGBA"))
        officers=[pygame.image.tobytes(self.a.boss(stage,1,"idle",0,0),"RGBA") for stage in BOSSES]
        self.assertEqual(len(set(officers)),len(BOSSES))
        keys=("npc_h06_0","npc_h11_2","npc_c27","npc_c29","npc_c13","npc_c21","npc_c22","npc_c26")
        sprites=[pygame.image.tobytes(npc_sprite(key,(100,130),attentive=True),"RGBA") for key in keys]
        self.assertEqual(len(set(sprites)),len(keys))
        self.assertGreater(world_size("npc_c29")[1],world_size("merchant_forest")[1])
        self.assertLessEqual(self.a.hero_cache.bytes,self.a.hero_cache.max_bytes)

if __name__=="__main__":unittest.main()
