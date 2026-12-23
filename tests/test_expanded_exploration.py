"""Rotas aditivas, missões comunitárias e acervo persistente."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from unittest.mock import patch
import math
import pygame
from constants import CHAR_ORDER,STAGE_INFO
from main import Game
from levels import build_level
from exploration import attach,position,build_room
from entities import Player
from campaign import Campaign
from field_quests import QUESTS_FIELD,BY_ID,dialogue,finish,resolve,install_actor,discover_note
from settlements import SITE_BY_ID
from settlement_view import ACTOR_X
from savegame import snapshot,restore
from test_regressions import SilentSounds
from test_settlements import complete_until


class NetworkTests(unittest.TestCase):
    def step(self,p,level,key=None,lateral=None):
        p.update(1/60,defaultdict(bool,{k:True for k in (key,lateral) if k is not None}),
                 (False,)*3,level["platforms"],[],[],0,SilentSounds(),[])

    def test_deep_hatches_and_terrain_preserved(self):
        for s in STAGE_INFO:
            for seed in (0,1,786,2026):
                l=build_level(s["id"],seed)
                self.assertEqual(len(l["hatches"]),1)
                hatch=l["hatches"][0]
                self.assertFalse(any(pygame.Rect(hatch.x-20,hatch.feet-72,40,72).colliderect(r) for r in l["platforms"]))
                room=build_room(s["id"],hatch,seed,s["theme"])
                self.assertGreaterEqual(room["ladders"][0].bottom-room["ladders"][0].top,500)
                self.assertEqual("sky_route" in l,s["id"] not in (1,22,23))
                if "sky_route" in l:
                    a,b=l["sky_route"]
                    self.assertGreaterEqual(b.left-a.right,200)
                    self.assertTrue(any(c.feet==b.top and b.left<c.x<b.right for c in l["chests"]))
        for h in CHAR_ORDER:
            l=build_level(1,786);room=build_room(1,l["hatches"][0],786,"deep_forest")
            ladder=room["ladders"][0];p=Player(h,0,0)
            position(p,ladder.landing_x,ladder.top);p.on_ground=True
            self.assertTrue(attach(p,ladder,room["platforms"]))
            for _ in range(160):self.step(p,room,pygame.K_s)
            self.assertEqual(p.rect.bottom,ladder.bottom)
            self.assertTrue(p.on_ground)
            self.assertTrue(attach(p,ladder,room["platforms"]))
            for _ in range(160):
                self.step(p,room,pygame.K_w if p.rect.bottom>ladder.top else (pygame.K_d if ladder.landing_x>ladder.x else pygame.K_a))
                if p.attachment is None:break
            self.assertEqual(p.rect.bottom,ladder.top)
            self.assertTrue(p.on_ground)

    def test_sky_rope_crosses_gap_all_heroes(self):
        for sid in (2,3,4,12,25):
            level=build_level(sid,786);a,b=level["sky_route"];v=level["sky_vines"][0]
            for hero in CHAR_ORDER:
                v.phase=-math.pi/2
                p=Player(hero,0,0);x,y=v.tip()
                position(p,x,y+p.STAND_H-12);p.on_ground=False
                self.assertTrue(attach(p,v,level["platforms"]))
                for _ in range(110):
                    v.update(1/60);self.step(p,level)
                    if 1.2<v.phase<1.5:break
                    self.assertIs(p.attachment,v)
                self.assertTrue(p.try_jump(SilentSounds(),level["platforms"]))
                for _ in range(120):
                    self.step(p,level,pygame.K_d if p.rect.centerx<b.centerx else pygame.K_a if p.rect.centerx>b.centerx+5 else None)
                    if p.on_ground:break
                self.assertEqual(p.rect.bottom,b.top,(sid,hero,p.rect))
                self.assertTrue(b.left<p.rect.centerx<b.right)

    def test_hatch_reveal_and_room_round_trip(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game()
        try:
            g.campaign.seed=786;g.stage_idx=1;g.start_stage()
            h=g.level["hatches"][0]
            position(g.player,h.x,h.feet);g.player.on_ground=True
            self.assertFalse(h.revealed(g.campaign,2))
            with patch("pygame.key.get_pressed",return_value=defaultdict(bool,{pygame.K_s:True})):
                g.update(1/60)
            self.assertTrue(h.revealed(g.campaign,2))
            self.assertTrue(g.interact_exploration())
            self.assertEqual(g.level["room_id"],"depth")
            chest=g.level["chests"][0]
            position(g.player,chest.x,chest.feet)
            self.assertTrue(g.open_treasure(chest))
            self.assertFalse(g.open_treasure(chest))
            self.assertEqual(BY_ID["hidden_roots"].status(g.campaign),"active")
            g.journal_view.draw(g.screen,g.campaign,2,4)
            g.draw_play()
            position(g.player,90,430)
            self.assertTrue(g.interact_exploration())
            self.assertEqual(g.player.rect.midbottom,(h.x,h.feet))
            restored=restore(snapshot(g.campaign,"happidoh"))[0]
            self.assertTrue(h.revealed(restored,2))
            self.assertEqual(BY_ID["hidden_roots"].status(restored),"active")
        finally:pygame.quit()


class CommunityTests(unittest.TestCase):
    def setup_contact(self,c,q,dest=False):
        site=SITE_BY_ID[q.destination if dest else q.site]
        npc=next(r for r in site.residents if r.key==(q.dest_npc if dest else q.npc))
        complete_until(c,site.anchor)
        return site,npc

    def test_all_objective_types_and_rewards(self):
        for q in QUESTS_FIELD:
            c=Campaign(seed=786)
            site,npc=self.setup_contact(c,q)
            if q.note_stage:
                self.assertEqual(q.status(c),"hidden");self.assertIs(discover_note(c,q.note_stage),q)
            else:
                scene=dialogue(c,site,npc,"happidoh")
                self.assertTrue(finish(c,site,npc,"happidoh",scene))
            self.assertEqual(q.status(c),"active")
            if q.kind=="deliver":
                dst,n=self.setup_contact(c,q,True)
                scene=dialogue(c,dst,n,"happidoh")
                self.assertTrue(finish(c,dst,n,"happidoh",scene))
            else:
                l=build_level(q.stage,786);room=build_room(q.stage,l["hatches"][0],786,STAGE_INFO[q.stage-1]["theme"])
                install_actor(room,c)
                _,r=room["field_actors"][0];p=Player("happidoh",0,0)
                position(p,r.centerx,r.bottom)
                if q.kind=="rescue":
                    self.assertTrue(room["enemies"]);self.assertIn("guardas",resolve(c,room,p))
                    self.assertEqual(q.status(c),"active")
                    room["enemies"].clear()
                if q.kind=="aid":
                    c.inventory.supplies["bandage"]=0
                    self.assertIn("kit",resolve(c,room,p));self.assertEqual(q.status(c),"active")
                    c.inventory.supplies["bandage"]=1
                self.assertIn("cumprido",resolve(c,room,p))
                if q.kind=="aid":self.assertEqual(c.inventory.supplies["bandage"],0)
                self.assertIsNone(resolve(c,room,p))
            self.assertEqual(q.status(c),"ready")
            coins=c.inventory.coins
            scene=dialogue(c,site,npc,"happidoh")
            self.assertTrue(finish(c,site,npc,"happidoh",scene))
            self.assertEqual(c.inventory.coins,coins+q.coins)
            self.assertIsNone(finish(c,site,npc,"happidoh",scene))
            self.assertEqual(q.status(restore(snapshot(c,"happidoh"))[0]),"complete")

    def test_old_goods_migrate_and_new_goods_sell(self):
        c=Campaign(seed=786);data=snapshot(c,"happidoh")
        for k in ("herbs","ore"):del data["inventory"]["goods"][k]
        c=restore(data)[0]
        self.assertEqual(c.inventory.goods["herbs"],0)
        self.assertTrue(c.inventory.collect(1,"test:ore","ore"))
        self.assertTrue(c.inventory.sell_good("ore")[0])
