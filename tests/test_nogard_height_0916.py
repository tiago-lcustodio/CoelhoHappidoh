"""Padrão autoral: a estatura não depende da fisionomia ou da função."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from assets import AssetManager
from entities import Enemy,scaled_enemy_sprite
from enemy_design import (NOGARD_MIN_HEIGHT,NOGARD_MAX_HEIGHT,NOGARD_RIG_HEIGHT,
                          PROFILES,BOSSES,fit_nogard_hitbox)
from npc_art import npc_sprite,world_size
import npc_cast

class NogardHeight(unittest.TestCase):
    def test_all_civilian_appearances(self):
        a=AssetManager()
        reference=a.hero("liana",state="idle").get_bounding_rect().height
        ids={p.key for p in npc_cast.PEOPLE.values() if p.role.startswith("nogard_")}
        ids.update(("nogard_fisher","nogard_carpenter","nogard_keeper","nogard_sailor"))
        for identity in ids:
            size=world_size(identity)
            image=npc_sprite(identity,size,0,True)
            height=image.get_bounding_rect().height
            self.assertGreaterEqual(height,reference,(identity,height))
            self.assertLessEqual(height,reference+8,(identity,height))
            self.assertEqual(size,world_size(identity))
        self.assertGreater(reference,npc_sprite("rima",world_size("rima")).get_bounding_rect().h)

    def test_foot_soldiers_and_bosses(self):
        a=AssetManager()
        ref=a.hero("liana",state="idle").get_bounding_rect().height
        for kind in NOGARD_RIG_HEIGHT:
            visual={"nogard_boarder":"nogard_lancer","nogard_mariner":"nogard_archer",
                    "camouflage_guard":"nogard_scout"}.get(kind,kind)
            e=Enemy(kind,150,500-PROFILES[kind].height,0,1000)
            for face in range(4):
                e.phenotype=face
                # As armas e aljavas não fazem parte da medida anatômica.
                rig_name=a.actors["enemy:"+visual]
                rig=a.rigs[rig_name]
                old_order=rig.order
                try:
                    rig.order=[n for n in old_order if n not in ("spear","quiver")]
                    image=a._rig_sprite(rig_name,1,"idle",0,phenotype=face)
                finally:
                    rig.order=old_order
                b=scaled_enemy_sprite(image,e.stature,e.visual_vertical_scale()).get_bounding_rect()
                self.assertGreaterEqual(b.h,ref-3,(kind,face))
                self.assertLessEqual(b.h,ref+10,(kind,face))
            self.assertTrue(NOGARD_MIN_HEIGHT<=e.visual_height<=NOGARD_MAX_HEIGHT)
            self.assertEqual(e.rect.bottom,500)
        for stage,spec in BOSSES.items():
            e=Enemy("nogard_boss",150,410,0,1000,boss_spec=spec)
            image=a.boss(stage,1,"idle",0)
            self.assertIn(scaled_enemy_sprite(image,e.stature,e.visual_vertical_scale(stage)).get_bounding_rect().h,range(ref,ref+10))
        # Montaria e fauna não são sujeitas à escala de um adulto em pé.
        for kind in ("nogard_cavalry","wolf","scorpion"):
            e=Enemy(kind,150,400,0,1000)
            self.assertEqual(e.stature,1)
            self.assertIsNone(e.visual_height)

    def test_humanoid_head_is_proportional(self):
        from character_art import humanoid_nogard_face,NOGARD_HUMANOID_HEAD_SCALE,NOGARD_REPTILIAN_HEAD_SCALE
        a=AssetManager()
        self.assertFalse(humanoid_nogard_face(0))
        self.assertFalse(humanoid_nogard_face(1))
        self.assertTrue(humanoid_nogard_face(2))
        self.assertTrue(humanoid_nogard_face(3))
        self.assertTrue(humanoid_nogard_face(0,10))
        self.assertLess(NOGARD_HUMANOID_HEAD_SCALE,.60)
        self.assertLess(NOGARD_REPTILIAN_HEAD_SCALE,.60)
        for kind in ("nogard_scout","nogard_archer","nogard_guard","nogard_lancer","nogard_heavy","nogard_boss","nogard_cavalry"):
            rig_name=a.actors["enemy:"+kind]
            rig=a.rigs[rig_name]
            old_order=rig.order
            try:
                rig.order=["rider_head" if kind=="nogard_cavalry" else "head"]
                reptile=a._rig_sprite(rig_name,1,"idle",0,phenotype=1).get_bounding_rect()
                human=a._rig_sprite(rig_name,1,"idle",0,phenotype=3).get_bounding_rect()
                self.assertGreaterEqual(human.h,reptile.h*.75,(kind,human,reptile))
                self.assertLessEqual(human.h,reptile.h+1,(kind,human,reptile))
                self.assertLessEqual(human.w,reptile.w,(kind,human,reptile))
                if kind!="nogard_cavalry":
                    rig.order=[n for n in old_order if n not in ("spear","quiver")]
                    body=a._rig_sprite(rig_name,1,"idle",0,phenotype=1).get_bounding_rect()
                    self.assertLessEqual(reptile.h/body.h,.23,(kind,reptile,body))
                    self.assertGreater(rig.part_scales["near_thigh"][1],1.5)
                self.assertLessEqual(abs(human.bottom-reptile.bottom),3)
            finally:
                rig.order=old_order

    def test_clearance_and_feet(self):
        for ceiling in (None,420):
            e=Enemy("nogard_scout",150,436,0,1000)
            feet=e.rect.midbottom
            platforms=[pygame.Rect(0,500,1000,80)]
            if ceiling is not None:platforms.append(pygame.Rect(0,380,1000,ceiling-380))
            fit_nogard_hitbox(e,platforms)
            self.assertEqual(e.rect.midbottom,feet)
            self.assertFalse(any(e.rect.colliderect(x) for x in platforms))
            self.assertEqual(e.rect.width,PROFILES[e.kind].width)
            self.assertEqual(e.rect.height,e.visual_height-6 if ceiling is None else 80)

if __name__=="__main__":unittest.main()
