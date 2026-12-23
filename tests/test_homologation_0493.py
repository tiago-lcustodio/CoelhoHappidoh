import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import pygame
from campaign import Campaign
from constants import CHAR_ORDER
from entities import Player
from exploration import Ladder,attach,follow,position
from hero_gear import BY_ID,choices,select
from journal_view import JournalView
from levels import build_level
from quests import main_objective,QUESTS
from savegame import snapshot,restore
from settlements import SECRET_SITES,visible_sites
from main import Game
from test_regressions import SilentSounds

class HomologationTests(unittest.TestCase):
    def test_loadout_and_migration(self):
        c=Campaign();inv=c.inventory
        g=BY_ID["h_bow"];inv.mark(g.stage,g.event)
        self.assertFalse(select(inv,"happidoh","primary","h_longbow"))
        self.assertTrue(select(inv,"happidoh","primary","base"))
        self.assertNotIn("primary_style",inv.loadout("happidoh"))
        self.assertTrue(select(inv,"happidoh","primary","h_bow"))
        self.assertEqual(inv.loadout("happidoh")["primary_style"],"bow")
        c.journal.accept(4);c.tracked_stage=4
        data=snapshot(c,"happidoh");loaded=restore(data)[0]
        self.assertEqual(loaded.inventory.active,inv.active)
        self.assertEqual(loaded.tracked_stage,4)
        data["inventory"].pop("active")
        self.assertEqual(restore(data)[0].inventory.loadout("happidoh")["primary_style"],"bow")

    def test_secret_keys_multiple_seeds(self):
        for seed in (1,42,786):
            for site in SECRET_SITES:
                level=build_level(site.anchor,seed)
                keys=[p for p in level["pickups"] if p.xp_key=="cavern:exit:key"]
                self.assertEqual(len(keys),1)
                for exit in level.get("cavern_exits",[]):
                    self.assertGreater(abs(exit.x-keys[0].rect.centerx),level["width"]*.25)
                    self.assertEqual(exit.id,"site:"+site.id)
                self.assertNotIn(site,visible_sites(Campaign()))

    def test_ladder_top_two_sides(self):
        for hero in CHAR_ORDER:
            for key,sign in ((pygame.K_a,-1),(pygame.K_d,1),(pygame.K_LEFT,-1),(pygame.K_RIGHT,1)):
                p=Player(hero,0,0);l=Ladder(200,100,500,270)
                platforms=[pygame.Rect(0,100,155,22),pygame.Rect(245,100,200,22)]
                position(p,200,103);attach(p,l,platforms)
                # W sozinho mantém o topo; A/D sozinho desembarca.
                for keys in ({pygame.K_w:True},{pygame.K_w:True,pygame.K_a:True,pygame.K_d:True},{}):
                    follow(p,1/60,defaultdict(bool,keys),platforms)
                    self.assertIs(p.attachment,l)
                    self.assertEqual(p.rect.midbottom,(200,100))
                    self.assertFalse(p.on_ground)
                follow(p,1/60,defaultdict(bool,{key:True}),platforms)
                self.assertIsNone(p.attachment)
                self.assertGreater(sign*(p.rect.centerx-200),0)
                self.assertEqual(p.facing,sign)
                self.assertTrue(p.on_ground)
                self.assertTrue(any(r.top==p.rect.bottom and r.left<=p.rect.left and r.right>=p.rect.right for r in platforms))

    def test_ladder_blocked_top(self):
        for hero in CHAR_ORDER:
            p=Player(hero,0,0);l=Ladder(200,100,500,270)
            right=pygame.Rect(245,100,200,22)
            wall=pygame.Rect(225,0,20,100)
            position(p,200,100);self.assertTrue(attach(p,l,[right,wall]))
            follow(p,1/60,defaultdict(bool,{pygame.K_w:True,pygame.K_d:True}),[right,wall])
            self.assertIs(p.attachment,l)
            self.assertEqual(p.rect.midbottom,(200,100))
            follow(p,1/60,defaultdict(bool,{pygame.K_UP:True,pygame.K_RIGHT:True}),[right])
            self.assertIsNone(p.attachment)
            self.assertFalse(p.on_ground)
            self.assertEqual(p.vy,p.cfg["jump"])

    def test_ladder_jump_across_gap_all_heroes(self):
        for hero in CHAR_ORDER:
            for key,sign in ((pygame.K_a,-1),(pygame.K_d,1)):
                p=Player(hero,0,0);l=Ladder(500,300,600,570)
                target=pygame.Rect(240 if sign<0 else 610,300,150,22)
                platforms=[target]
                position(p,500,303);self.assertTrue(attach(p,l,platforms))
                keys=defaultdict(bool,{pygame.K_w:True,key:True})
                sounds=SilentSounds()
                p.update(1/60,keys,(False,)*3,platforms,[],[],0,sounds,[])
                self.assertIsNone(p.attachment)
                self.assertFalse(p.on_ground)
                self.assertEqual(p.vy,p.cfg["jump"])
                self.assertEqual(p.facing,sign)
                self.assertEqual(p.jumps_left,p.cfg["max_jumps"]-1)
                self.assertGreater(p.traversal_cd,0)
                for _ in range(100):
                    p.update(1/60,defaultdict(bool,{key:True}),(False,)*3,platforms,[],[],0,sounds,[])
                    if p.on_ground:break
                self.assertTrue(p.on_ground,(hero,sign,p.rect))
                self.assertEqual(p.rect.bottom,target.top)

    def test_space_directional_jump_any_height(self):
        for hero in CHAR_ORDER:
            for y in (100,300):
                for direction in (-1,1):
                    p=Player(hero,0,0);l=Ladder(250,100,500,320)
                    position(p,250,y);self.assertTrue(attach(p,l,[]))
                    self.assertTrue(p.try_jump(SilentSounds(),[],direction=direction))
                    self.assertIsNone(p.attachment)
                    self.assertEqual(p.facing,direction)
                    self.assertEqual(p.vx,direction*p.cfg["speed"])
                    self.assertEqual(p.vy,p.cfg["jump"])

    def test_quest_interactions_and_journal(self):
        with TemporaryDirectory() as tmp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(tmp)/"save.json")
            try:
                g.stage_idx=3;g.start_stage()
                j=g.campaign.journal
                self.assertEqual(g.journal_view.known_stages(g.campaign),[])
                j.accept(4)
                self.assertEqual(g.journal_view.known_stages(g.campaign),[4])
                a,b=g.level["quest_actions"]
                position(g.player,b.x,b.feet);g.interact_exploration()
                self.assertNotIn(b.event,j.facts[4])
                position(g.player,a.x,a.feet);self.assertTrue(g.interact_exploration())
                self.assertIn(a.event,j.facts[4])
                position(g.player,b.x,b.feet);self.assertTrue(g.interact_exploration())
                self.assertIn(4,j.completed)
                g.journal_view.draw(g.screen,g.campaign,4,0)
                g.draw_play()
                self.assertNotIn("bandeira",main_objective(4))
            finally:pygame.quit()
