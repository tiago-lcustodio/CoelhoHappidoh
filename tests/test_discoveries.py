"""Pistas cruzadas, trilhas exclusivas, recompensas e compatibilidade de saves."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch
import pygame
from campaign import Campaign
from constants import CHAR_ORDER, STAGE_INFO
from discoveries import SECRETS, BY_ID, learn, mastery_awards, clear_count
from exploration import position, room_pattern
from entities import Player
from levels import build_level
from main import Game
from savegame import snapshot, restore
from settlements import SITE_BY_ID
from settlement_view import ACTOR_X
from test_regressions import SilentSounds, unlock_test_party
from test_settlements import complete_until


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            self.g=Game()
        unlock_test_party(self.g)

    def tearDown(self):pygame.quit()

    def stage(self,sid,hero):
        g=self.g
        g.stage_idx=next(i for i,s in enumerate(STAGE_INFO) if s["id"]==sid)
        g.selected_char_idx=CHAR_ORDER.index(hero)
        g.start_stage()
        return g

    def test_cross_region_clues_and_save(self):
        g=self.g;c=g.campaign
        complete_until(c,20)
        for s in (s for s in SECRETS if s.site):
            self.assertFalse(s.known(c))
            self.assertTrue(g.enter_settlement(s.site))
            g.street.x=ACTOR_X[0]
            self.assertTrue(g.interact_settlement())
            self.assertIn(s.clue,[line.text for line in g.dialogue.lines])
            self.assertFalse(s.known(c))
            while g.state=="SETTLEMENT_DIALOGUE":g.advance_dialogue()
            self.assertTrue(s.known(c))
            if s.source:
                self.assertFalse(s.ready(c,"happidoh"))
                if s.record:c.journal.observe(s.source,"record:1")
                else:
                    self.stage(s.source,"happidoh")
                    key=next(p for p in g.level["pickups"] if p.xp_key==s.key_event)
                    position(g.player,key.rect.centerx,key.base_y+35)
                    g.update(1/60)
                    self.assertTrue(c.inventory.claimed(s.source,s.key_event))
            self.stage(s.stage,"happidoh")
            door=next(d for d in g.level["secret_doors"] if d.id==s.id)
            position(g.player,door.x,door.feet)
            self.assertTrue(g.interact_exploration())
            self.assertEqual(g.level["room_id"],s.id)
            chest=g.level["chests"][0]
            position(g.player,chest.x,chest.feet)
            self.assertTrue(g.open_treasure(chest))
            self.assertFalse(g.open_treasure(chest))
            self.assertTrue(g.exit_room())
            self.assertTrue(s.explored(c))
        loaded=restore(snapshot(c,"happidoh"))[0]
        self.assertTrue(all(s.explored(loaded) for s in SECRETS if s.site))
        g.journal_view.draw(g.screen,c,1,True)

    def test_actual_hero_abilities(self):
        for s in (s for s in SECRETS if s.hero):
            g=self.stage(s.stage,s.hero);p=g.player
            d=g.level["secret_doors"][0]
            g.level["enemies"].clear()
            other=next(h for h in CHAR_ORDER if h!=s.hero)
            if s.hero!="happidoh":self.assertFalse(s.ready(g.campaign,other))
            if s.hero=="happidoh":
                base=next(r for r in g.level["ground"] if r.left<d.x<r.right)
                position(p,d.x-100,base.top)
                p.on_ground=True;p.jumps_left=2
                self.assertTrue(p.try_jump(g.sounds,g.level["platforms"]))
                keys=defaultdict(bool)
                for _ in range(18):p.update(1/60,keys,(False,)*3,g.level["platforms"],[],[],0,g.sounds,[])
                self.assertTrue(p.try_jump(g.sounds,g.level["platforms"]))
                for _ in range(50):
                    keys[pygame.K_d]=p.rect.bottom<d.feet and p.rect.centerx<d.x
                    p.update(1/60,keys,(False,)*3,g.level["platforms"],[],[],0,g.sounds,[])
                    if d.nearby(p) and p.on_ground and p.rect.bottom==d.feet:break
                self.assertEqual(p.rect.bottom,d.feet)
                for _ in range(24):
                    if d.nearby(p):break
                    p.update(1/60,defaultdict(bool,{pygame.K_d:p.rect.centerx<d.x,
                                                  pygame.K_a:p.rect.centerx>d.x}), (False,)*3,g.level["platforms"],[],[],0,g.sounds,[])
                self.assertTrue(d.nearby(p))
                # Outros heróis não chegam à soleira com um salto normal.
                for char in ("form","forty"):
                    q=Player(char,0,0);position(q,d.x-100,base.top);q.on_ground=True
                    self.assertTrue(q.try_jump(g.sounds,g.level["platforms"]))
                    for _ in range(60):
                        q.update(1/60,defaultdict(bool,{pygame.K_d:q.rect.centerx<d.x}), (False,)*3,g.level["platforms"],[],[],0,g.sounds,[])
                        self.assertFalse(d.nearby(q) and q.on_ground and q.rect.bottom==d.feet)
            else:
                position(p,d.x-62 if s.hero=="forty" else d.x-115,d.feet)
                p.facing=1;p.on_ground=True
                self.assertFalse(s.ready(g.campaign,s.hero))
                self.assertTrue(p.try_attack(g.projectiles,g.sounds))
                for _ in range(35):
                    g.update(1/60)
                    while g.state=="DOCUMENT":g.close_document()
                self.assertFalse(s.ready(g.campaign,s.hero))
                self.assertTrue(p.try_secondary(g.projectiles,g.sounds))
                for _ in range(30):
                    g.update(1/60)
                    while g.state=="DOCUMENT":g.close_document()
                self.assertTrue(s.ready(g.campaign,s.hero),s.id)
                position(p,d.x,d.feet)
            self.assertTrue(g.interact_exploration(),(s.id,g.campaign.seed,p.hp,p.attachment,p.rect,d))
            self.assertEqual(g.level["room_id"],s.id)

    def test_mastery_unique_and_party(self):
        c=self.g.campaign
        for h in CHAR_ORDER:
            for sid in (1,2,3):
                c.progress.award(h,sid,"clear",100)
                c.progress.award(h,sid,"clear",100)
            self.assertEqual(clear_count(c,h),3)
        self.assertEqual(sum(n for _,n in mastery_awards(c)),225)
        self.assertFalse(mastery_awards(c))
        restored=restore(snapshot(c,"happidoh"))[0]
        self.assertFalse(mastery_awards(restored))

    def test_geometry_and_cache(self):
        for s in SECRETS:
            for seed in range(10):
                l=build_level(s.stage,seed)
                d=next(d for d in l["secret_doors"] if d.id==s.id)
                self.assertTrue(any(r.left<d.x<r.right and r.top==d.feet for r in l["platforms"]))
                self.assertFalse(any(d.target.colliderect(r) for r in l["platforms"]))
        self.assertIs(room_pattern("meadow",1280,720),room_pattern("meadow",1280,720))
        room_pattern("ships",1280,720)
        self.assertEqual(room_pattern.cache_info().currsize,1)
