"""Escavações transitáveis, interação e persistência das galerias."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch
import pygame
from levels import build_level
from constants import STAGE_INFO,CHAR_ORDER
from entities import Player
from exploration import attach,position
from campaign import Campaign
from savegame import snapshot,restore
from main import Game
from test_regressions import SilentSounds
from caverns import ALT_ENDS,active

class CavernTests(unittest.TestCase):
    def tick(self,p,l,key):
        p.update(1/60,defaultdict(bool,{key:True}),(False,)*3,l["platforms"],[],[],0,SilentSounds(),[])

    def test_real_openings_and_floors(self):
        for meta in STAGE_INFO:
            for seed in range(12):
                l=build_level(meta["id"],seed)
                if l.get("maritime") or meta["id"]<3:
                    self.assertFalse(l["caverns"]);continue
                self.assertGreaterEqual(len(l["caverns"]),1 if meta["id"]<5 else 2)
                if meta["id"]>=6:self.assertTrue(l["cavern_contacts"])
                if meta["id"] in ALT_ENDS:self.assertTrue(l["cavern_exits"])
                for g in l["caverns"]:
                    self.assertFalse(any(h.colliderect(r) for h in g["holes"] for r in l["platforms"]))
                    for y,lo,hi in g["floors"]:
                        for d in range(lo+24,hi-23,30):
                            p=pygame.Rect(g["face"]+g["sign"]*d-20,y-90,40,90)
                            self.assertFalse(any(p.colliderect(r) for r in l["platforms"]))
                            self.assertTrue(any(p.move(0,1).colliderect(r) for r in l["platforms"]))
                for obj in (*l["cavern_exits"],*(c for c in l["chests"] if c.id.startswith("chest:rock:"))):
                    self.assertFalse(any(pygame.Rect(obj.x-20,obj.feet-90,40,90).colliderect(r) for r in l["platforms"]))

    def test_walk_in_and_climb_both_ways(self):
        for hero in CHAR_ORDER:
            l=build_level(7,786)
            g=next(g for g in l["caverns"] if g["ladder"])
            p=Player(hero,0,0)
            position(p,g["face"]-g["sign"]*27,g["entry"]);p.on_ground=True
            key=pygame.K_d if g["sign"]==1 else pygame.K_a
            for i in range(60):
                self.tick(p,l,key)
                if abs(p.rect.centerx-g["face"])>75 and active(l,p.rect):break
            self.assertIs(active(l,p.rect),g)
            self.assertEqual(p.rect.bottom,g["entry"])
            ladder=g["ladder"]
            position(p,ladder.landing_x,ladder.top);p.on_ground=True
            self.assertTrue(attach(p,ladder,l["platforms"]))
            for _ in range(120):self.tick(p,l,pygame.K_s)
            self.assertEqual(p.rect.bottom,ladder.bottom)
            self.assertTrue(attach(p,ladder,l["platforms"]))
            for _ in range(120):self.tick(p,l,pygame.K_w)
            self.assertEqual(p.rect.bottom,ladder.top)

    def test_keys_and_quests_persist(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.campaign.seed=786;g.stage_idx=6;g.start_stage()
            l=g.level;inv=g.campaign.inventory
            chest=next(c for c in l["chests"] if c.key_event)
            position(g.player,chest.x,chest.feet)
            inv.mark(7,"treasure:key")
            self.assertFalse(g.open_treasure(chest))
            inv.mark(7,chest.key_event)
            self.assertTrue(g.open_treasure(chest));self.assertFalse(g.open_treasure(chest))
            q=l["cavern_contacts"][0]
            position(g.player,q.rect.centerx,q.rect.bottom)
            inv.supplies["bandage"]=2
            self.assertTrue(g.interact_exploration())
            self.assertEqual(q.status(g.campaign,7),"active")
            self.assertTrue(g.interact_exploration())
            self.assertEqual(q.status(g.campaign,7),"complete")
            coins=inv.coins
            self.assertTrue(g.interact_exploration());self.assertEqual(inv.coins,coins)
            self.assertEqual(inv.supplies["bandage"],1)
            c=restore(snapshot(g.campaign,"happidoh"))[0]
            self.assertEqual(q.status(c,7),"complete")
            self.assertTrue(c.inventory.claimed(7,chest.id))
            g.journal_view.draw(g.screen,g.campaign,7,5)
            g.draw_play()
        finally:pygame.quit()

    def test_alternate_finish_requires_own_key(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.campaign.seed=786
            for sid in (1,2):g.campaign.complete(g.campaign.node_for_stage(sid),100)
            g.stage_idx=2;g.start_stage()
            obj=g.level["cavern_exits"][0]
            position(g.player,obj.x,obj.feet)
            self.assertTrue(g.interact_exploration())
            self.assertEqual(g.state,"PLAY")
            g.campaign.inventory.mark(3,obj.key_event)
            self.assertTrue(g.interact_exploration())
            self.assertEqual(g.state,"EXIT_CONFIRM")
            before=g.campaign.completed.copy()
            g.state="PLAY"
            self.assertTrue(g.discover_exit(obj,confirmed=True))
            self.assertEqual(g.state,"MAP")
            self.assertEqual(before,g.campaign.completed)
            self.assertIn(g.site_focus,g.map_targets())
            self.assertIsNone(g.street)
            self.assertTrue(g.campaign.inventory.claimed(3,"cavern:alternate"))
            self.assertEqual(g.player.rect.bottom,obj.feet)
        finally:pygame.quit()
