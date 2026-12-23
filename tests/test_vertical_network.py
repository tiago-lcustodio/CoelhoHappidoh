"""Escarpas, rotas em vários patamares e saídas alternativas."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import math
import unittest
import pygame
from constants import CHAR_ORDER,STAGE_INFO
from entities import Player
from exploration import attach,position,build_room,contextual_attach
from levels import build_level
from main import Game
from settlements import SECRET_SITES,visible_sites
from savegame import snapshot,restore
from test_regressions import SilentSounds

class VerticalNetworkTests(unittest.TestCase):
    def step(self,p,level,key=None,lateral=None):
        p.update(1/60,defaultdict(bool,{k:True for k in (key,lateral) if k is not None}),
                 (False,)*3,level["platforms"],[],[],0,SilentSounds(),[])

    def test_cliffs_have_safe_bottom_and_reversible_climb(self):
        for sid in (4,8,14,18,24,25):
            for seed in (0,1,786,2026):
                level=build_level(sid,seed)
                self.assertGreaterEqual(len(level["cliffs"]),2)
                for l in level["cliffs"]:
                    self.assertGreater(l.bottom-l.top,144)
                    self.assertTrue(any(r.left<=l.x<=r.right and r.top==l.bottom for r in level["platforms"]))
                    for hero in CHAR_ORDER:
                        p=Player(hero,0,0);position(p,l.x,l.top+12)
                        # Simulate falling into the open shaft.
                        p.on_ground=False;p.vy=1
                        for _ in range(120):
                            self.step(p,level)
                            if p.on_ground:break
                        self.assertEqual(p.rect.bottom,l.bottom)
                        self.assertTrue(contextual_attach(p,level,up=True))
                        for _ in range(round((l.bottom-l.top)*60/220)+15):
                            self.step(p,level,pygame.K_w if p.rect.bottom>l.top else (pygame.K_d if l.landing_x>l.x else pygame.K_a))
                            if p.on_ground:break
                        self.assertEqual(p.rect.bottom,l.top)
                        self.assertTrue(p.on_ground)

    def test_tier_rope_and_recovery_platform(self):
        for sid in (4,5,8,14,24):
            level=build_level(sid,786)
            for a,b,c,lower,v in level["vertical_routes"]:
                self.assertGreaterEqual(b.left,a.left)
                for hero in CHAR_ORDER:
                    p=Player(hero,0,0)
                    v.phase=-math.pi/2
                    x,y=v.tip()
                    position(p,x,y+p.STAND_H-12);p.on_ground=False
                    self.assertTrue(attach(p,v,level["platforms"]))
                    for _ in range(120):
                        v.update(1/60);self.step(p,level)
                        if 1.2<v.phase<1.5:break
                        self.assertIs(p.attachment,v)
                    self.assertTrue(p.try_jump(SilentSounds(),level["platforms"]))
                    for _ in range(120):
                        key=pygame.K_d if p.rect.centerx<c.centerx else pygame.K_a if p.rect.centerx>c.centerx+5 else None
                        self.step(p,level,key)
                        if p.on_ground:break
                    self.assertEqual(p.rect.bottom,c.top)
                    # Drop just left of the far platform into its recovery shelf.
                    position(p,c.left-32,c.top+12);p.on_ground=False;p.vy=1
                    for _ in range(120):
                        self.step(p,level)
                        if p.on_ground:break
                    self.assertEqual(p.rect.bottom,lower.top)

    def test_nested_rooms_and_secret_destinations(self):
        with TemporaryDirectory() as tmp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(tmp)/"save.json")
            try:
                for site in SECRET_SITES:
                    sid=site.anchor;g.stage_idx=sid-1;g.start_stage()
                    self.assertNotIn(site,visible_sites(g.campaign))
                    self.assertNotIn(site.id,g.map_targets())
                    self.assertIsNone(g.map_view.hit_site(g.campaign,g.map_view.point(site.position)))
                    original=g.level;h=original["hatches"][0]
                    position(g.player,h.x,h.feet)
                    self.assertTrue(g.enter_room(h))
                    depth=g.level
                    inner=next(p for p in depth["portals"] if p.id=="inner")
                    position(g.player,inner.x,inner.feet)
                    self.assertTrue(g.interact_exploration());self.assertEqual(g.level["room_id"],"inner")
                    position(g.player,90,370)
                    self.assertTrue(g.interact_exploration());self.assertIs(g.level,depth)
                    self.assertIsNotNone(g.room_return)
                    position(g.player,90,430)
                    self.assertTrue(g.interact_exploration());self.assertIs(g.level,original)
                    self.assertIsNone(g.room_return)
                    position(g.player,h.x,h.feet);self.assertTrue(g.enter_room(h))
                    position(g.player,inner.x,inner.feet);self.assertTrue(g.interact_exploration())
                    completed=g.campaign.completed.copy()
                    out=next(p for p in g.level["portals"] if p.id.startswith("site:"))
                    position(g.player,out.x,out.feet)
                    self.assertTrue(g.interact_exploration())
                    self.assertEqual(g.state,"PLAY")
                    g.campaign.inventory.mark(sid,"cavern:exit:key")
                    self.assertTrue(g.interact_exploration())
                    self.assertEqual(g.state,"EXIT_CONFIRM")
                    g.state="PLAY";self.assertTrue(g.discover_exit(out,confirmed=True))
                    self.assertEqual(g.state,"MAP")
                    self.assertEqual(g.site_focus,site.id)
                    self.assertTrue(g.enter_map_node())
                    self.assertEqual(g.street.site.id,site.id)
                    self.assertEqual(g.campaign.completed,completed)
                    g.settlement_view.draw(g.screen,g.street,"happidoh",g.campaign,0)
                    g.leave_settlement();g.map_view.draw(g.screen,g.campaign,site.id)
                    self.assertIn(site.id,g.map_targets())
                    self.assertEqual(g.map_view.hit_site(g.campaign,g.map_view.point(site.position)),site.id)
                    self.assertTrue(site.available(restore(snapshot(g.campaign,"happidoh"))[0]))
            finally:pygame.quit()
