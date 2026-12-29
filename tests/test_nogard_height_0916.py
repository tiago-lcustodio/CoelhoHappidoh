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

    def test_both_faces_have_balanced_anatomy(self):
        from character_art import humanoid_nogard_face
        from nogard_motion import FOOT_SOLDIERS
        a=AssetManager()
        self.assertEqual([humanoid_nogard_face(i) for i in range(4)],
                         [False,False,True,True])
        self.assertTrue(humanoid_nogard_face(0,10))
        for kind in FOOT_SOLDIERS:
            rig_name=a.actors["enemy:"+kind]
            rig=a.rigs[rig_name]
            old_order=rig.order
            try:
                for face in range(4):
                    def bounds(parts):
                        rig.order=parts
                        return a._rig_sprite(rig_name,1,"idle",0,phenotype=face).get_bounding_rect()
                    head=bounds(["head"])
                    trunk=bounds(["body"])
                    shoulders=bounds(["near_upper","far_upper"])
                    body=bounds([n for n in old_order if n not in ("spear","quiver","cape")])
                    # A silhueta inclui crista/focinho, mas não pode ter
                    # cabeça minúscula ou ombreiras dominando o corpo.
                    self.assertGreaterEqual(head.h/body.h,.20,(kind,face,head,body))
                    self.assertLessEqual(head.h/body.h,.29,(kind,face,head,body))
                    self.assertLessEqual(shoulders.w/body.h,.38,(kind,face))
                    self.assertGreaterEqual(head.bottom,trunk.top,(kind,face))
                    self.assertLessEqual(head.bottom-trunk.top,body.h*.13,(kind,face))
            finally:
                rig.order=old_order
        # O cavaleiro não sofre a correção destinada aos soldados em pé.
        n=a.actors["enemy:nogard_cavalry"];r=a.rigs[n];old=r.order
        try:
            r.order=["rider_head"]
            reptile=a._rig_sprite(n,1,"idle",0,phenotype=1).get_bounding_rect()
            human=a._rig_sprite(n,1,"idle",0,phenotype=3).get_bounding_rect()
            self.assertGreaterEqual(human.h,reptile.h*.75)
            self.assertLessEqual(human.h,reptile.h+1)
        finally:r.order=old

    def test_grounded_soles_and_upright_recovery(self):
        from nogard_motion import FOOT_SOLDIERS
        a=AssetManager()
        for kind in FOOT_SOLDIERS:
            name=a.actors["enemy:"+kind];rig=a.rigs[name]
            old_order=rig.order
            try:
                rig.order=["near_boot","far_boot"]
                for state in ("idle","patrol","chase","retreat","guard","recover","attack"):
                    if state not in rig.clips:continue
                    duration=rig.clip(state)["duration"]
                    for i in range(16):
                        b=a._rig_sprite(name,1,state,duration*i/16,phenotype=1).get_bounding_rect()
                        self.assertLessEqual(b.bottom,rig.ground_y,(kind,state,i))
                if "recover" in rig.clips:
                    frames=rig.clip("recover")["frames"]
                    self.assertLessEqual(abs(frames[0]["pose"]["body"][2]),7)
                    self.assertEqual(frames[-1]["pose"]["body"],[0,0,0])
            finally:rig.order=old_order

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
