"""Regressões do polimento de arco, silhueta e HUD."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
import unittest
import math
from types import SimpleNamespace
from assets import AssetManager
from bow_motion import pose, RELEASE, END
from entities import damage_flash
from party import PartySession, SUPPORT
from party_hud import support_cards, draw_support_hud

class PolishTests(unittest.TestCase):
    def test_bow_anchor_and_follow_through(self):
        a=AssetManager()
        for hero in ("happidoh","liana"):
            r=a.rigs[a.actors["hero:"+hero]]
            for state in ("idle","walk","jump"):
                w,g,n,_,_,loaded=pose(r,state,0,RELEASE-1)
                self.assertTrue(loaded)
                self.assertLess(math.dist(n,w["head"][:2]),6)
                self.assertLess(w["near_fore"][0],n[0])
                w,g,n,_,t,loaded=pose(r,state,0,RELEASE+1)
                self.assertFalse(loaded)
                self.assertEqual(t,0)
                self.assertGreater(math.dist(g,w["far_upper"][:2]),.96*(r.bones["far_fore"]["offset"][1]+r.bones["dagger"]["offset"][1]))
        self.assertEqual((RELEASE,END),(9,13))

    def test_flash_keeps_entire_alpha_mask(self):
        a=AssetManager()
        for face in range(4):
            sprite=a.enemy("nogard_guard",1,ai_state="idle",state_t=0,phenotype=face)
            flash=damage_flash(sprite)
            self.assertEqual(pygame.image.tobytes(sprite,"RGBA")[3::4],
                             pygame.image.tobytes(flash,"RGBA")[3::4])
            self.assertEqual(sprite.get_bounding_rect(),flash.get_bounding_rect())
            self.assertNotEqual(pygame.image.tobytes(sprite,"RGB"),pygame.image.tobytes(flash,"RGB"))

    def test_compact_hud_slots_and_status(self):
        pygame.font.init()
        slots=("happidoh","forty","form","neria")
        screen=pygame.Surface((1280,720))
        session=PartySession()
        session.cooldowns["forty"]=6.
        player=SimpleNamespace(stamina=16)
        cards=support_cards(slots,1280,720)
        self.assertEqual(tuple(h for h,_ in cards),slots)
        self.assertEqual(len(cards),4)
        self.assertTrue(all(r.h==50 and r.right<400 and screen.get_rect().contains(r) for _,r in cards))
        font=pygame.font.SysFont("georgia",16)
        portrait=lambda hero,size:pygame.Surface((size,size))
        for mouse in ((0,0),cards[1][1].center):
            draw_support_hud(screen,font,portrait,slots,session,player,mouse)
        draw_support_hud(screen,font,portrait,(),session,player,(0,0))
