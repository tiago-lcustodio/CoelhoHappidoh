"""Escadas, balanço, salas opcionais e recompensas persistentes."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from collections import defaultdict
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pygame
from constants import CHAR_ORDER
from entities import Player
from exploration import attach, position, contextual_attach
from levels import build_level
from main import Game
from journey import totals
from test_regressions import SilentSounds


class ExplorationTests(unittest.TestCase):
    def tick(self, p, level, key=None, lateral=None):
        keys = defaultdict(bool, {k: True for k in (key,lateral) if k is not None})
        p.update(1/60, keys, (False,)*3, level["platforms"], [], [], 0, SilentSounds(), [])

    def test_ladders_all_heroes_and_seeds(self):
        for stage in range(1,21):
            for seed in (0,1,786,13579):
                level = build_level(stage, seed)
                self.assertTrue(level["ladders"])
                for ladder in level["ladders"]:
                    for hero in CHAR_ORDER:
                        p = Player(hero,0,0)
                        position(p,ladder.x,ladder.bottom)
                        self.assertTrue(attach(p, ladder, level["platforms"]))
                        for _ in range(max(60,round((ladder.bottom-ladder.top)*60/220)+12)):
                            self.tick(p,level,pygame.K_w if p.rect.bottom>ladder.top else (pygame.K_d if ladder.landing_x>ladder.x else pygame.K_a))
                            if p.attachment is None:break
                        self.assertTrue(p.on_ground)
                        self.assertEqual(p.rect.bottom,ladder.top)
                        self.assertTrue(attach(p,ladder,level["platforms"]))
                        for _ in range(max(60,round((ladder.bottom-ladder.top)*60/220)+12)):
                            self.tick(p,level,pygame.K_s)
                            if p.attachment is None:break
                        self.assertTrue(p.on_ground)
                        self.assertEqual(p.rect.bottom,ladder.bottom)

    def test_swing_reaches_high_platform_for_every_hero(self):
        for stage in range(2,21):
            for seed in (0,786):
                level=build_level(stage,seed)
                for vine,ledge in zip(level["vines"],level["lookouts"]):
                    for hero in CHAR_ORDER:
                        vine.phase=0
                        p=Player(hero,0,0)
                        position(p,vine.x,vine.base_y)
                        self.assertTrue(attach(p,vine,level["platforms"]))
                        while vine.phase<1.4:
                            vine.update(1/60)
                            self.tick(p,level)
                            self.assertIs(p.attachment,vine)
                        self.assertFalse(p.try_attack([],SilentSounds()))
                        self.assertTrue(p.try_jump(SilentSounds(),level["platforms"]))
                        self.assertIsNone(p.attachment)
                        for _ in range(90):
                            key=pygame.K_d if p.rect.bottom<=ledge.top+2 or p.rect.centerx<ledge.left-25 else None
                            self.tick(p,level,key)
                            if p.on_ground:break
                        self.assertEqual(p.rect.bottom,ledge.top,(stage,seed,hero))
                        self.assertTrue(ledge.left<=p.rect.centerx<=ledge.right)

    def test_contextual_controls_all_heroes(self):
        level=build_level(7,786)
        for hero in CHAR_ORDER:
            ladder=level["ladders"][0]
            p=Player(hero,0,0)
            position(p,ladder.x,ladder.bottom)
            p.on_ground=True
            self.assertTrue(contextual_attach(p,level,up=True))
            for _ in range(60):
                self.tick(p,level,pygame.K_w if p.rect.bottom>ladder.top else (pygame.K_d if ladder.landing_x>ladder.x else pygame.K_a))
                if p.attachment is None:break
            self.assertEqual(p.rect.bottom,ladder.top)
            self.assertFalse(contextual_attach(p,level,up=True))
            vine=level["vines"][0]
            vine.phase=0
            p=Player(hero,0,0)
            position(p,vine.x,vine.base_y)
            p.on_ground=True
            self.assertFalse(contextual_attach(p,level))
            p.on_ground=False
            self.assertTrue(contextual_attach(p,level))
            self.assertTrue(p.try_jump(SilentSounds(),level["platforms"]))
            self.assertFalse(contextual_attach(p,level))
            self.assertGreater(p.traversal_cd,0)

    def test_portals_have_clear_landing(self):
        for stage in range(1,21):
            for seed in (0,1,786,13579):
                level=build_level(stage,seed)
                self.assertGreaterEqual(len(level["portals"]),1 if stage<3 else 2)
                self.assertTrue(all(p.x>level["ground"][0].right for p in level["portals"]))
                for portal in level["portals"]:
                    rect=pygame.Rect(portal.x-20,portal.feet-72,40,72)
                    self.assertFalse(any(rect.colliderect(r) for r in level["platforms"]))

    def test_room_round_trip_save_and_no_duplicate_loot(self):
        with tempfile.TemporaryDirectory() as tmp:
            save=Path(tmp)/"campaign.json"
            with patch("main.SoundManager",return_value=SilentSounds()):
                g=Game(save_path=save)
            try:
                g.stage_idx=10
                g.start_stage()
                level=g.level
                p=g.player
                p.hp-=20
                hp=p.hp
                for portal in level["portals"]:
                    position(p,portal.x,portal.feet)
                    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_r,mod=0))
                    g.handle_events()
                    self.assertIsNotNone(g.room_return)
                    self.assertEqual(g.level["room_id"],portal.id)
                    self.assertGreaterEqual(p.hp,hp)
                    g.draw_play()
                    for item in g.level["pickups"]:
                        position(p,item.rect.centerx,item.base_y+35)
                        g.update(1/60)
                        self.assertTrue(item.collected)
                    g.begin_stage_clear()
                    self.assertEqual(g.state,"PLAY")
                    position(p,90,550)
                    self.assertTrue(g.interact_exploration())
                    self.assertIs(g.level,level)
                    self.assertEqual(p.rect.midbottom,(portal.x,portal.feet))
                    coins=g.campaign.inventory.coins
                    self.assertTrue(g.interact_exploration())
                    self.assertTrue(all(item.collected for item in g.level["pickups"]))
                    self.assertEqual(g.campaign.inventory.coins,coins)
                    position(p,90,550)
                    self.assertTrue(g.interact_exploration())
                g.save_campaign()
                loaded,_=g.save_store.load()
                for portal in level["portals"]:
                    self.assertTrue(loaded[0].inventory.claimed(11,f"secret:{portal.id}:discovery"))
                    self.assertTrue(loaded[0].inventory.claimed(11,f"secret:{portal.id}:item:0"))
                self.assertEqual(totals(loaded[0])["secrets"],len(level["portals"]))
                g.start_stage()
                self.assertIsNone(g.room_return)
                g.draw_play()
            finally:
                pygame.quit()
