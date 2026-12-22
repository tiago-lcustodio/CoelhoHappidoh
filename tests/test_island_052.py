"""Expansão: migração real do esquema 5, travessias, arena e HUD."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import pygame
from campaign import Campaign
from constants import CHAR_ORDER
from entities import Enemy, Player
from enemy_design import BOSSES
from exploration import position
from levels import build_level
from main import Game
from savegame import restore,snapshot
from story import INTRO,FORM
from test_regressions import SilentSounds
import island

class IslandTests(unittest.TestCase):
    def old_save(self,seen=True):
        c=Campaign(seed=786)
        c.story.finish(INTRO)
        for s in range(1,26):
            c.complete(c.node_for_stage(s),100)
            scene=c.story.clear_scene(s)
            if scene and s!=25:c.story.finish(scene)
            if s==4:c.story.finish(FORM)
        c.focus="forte_nogard"
        c.inventory.collect(25,"clear","coin",88)
        c.progress.award("form",25,"clear",100)
        c.inventory.mark(21,"bonus:bonus_farol:complete")
        d=snapshot(c,"form");d["schema"]=5
        d["journal"]["facts"]={k:v for k,v in d["journal"]["facts"].items() if int(k)<=25}
        if seen:d["story"]["seen"].append("finale")
        d["journey"]["acknowledged"]=seen
        return d

    def test_migrate_25_completed_and_pending_coastal_scene(self):
        for seen in (True,False):
            d=self.old_save(seen)
            c,h,*_=restore(d)
            self.assertEqual(h,"form")
            self.assertEqual(c.records,d["records"])
            self.assertFalse(c.finished)
            self.assertFalse(c.journey.acknowledged)
            self.assertEqual(c.focus,"ravinas_nogard")
            self.assertTrue(c.available(c.focus))
            self.assertFalse(c.available("nascentes_nogard"))
            self.assertNotIn("finale",c.story.seen)
            self.assertEqual("coastal_victory" in c.story.seen,seen)
            self.assertEqual(c.story.clear_scene(25) is None,seen)
            self.assertTrue(c.inventory.claimed(21,"bonus:bonus_farol:complete"))
            self.assertEqual(c.inventory.coins,d["inventory"]["coins"])
            for s in range(26,31):
                c.complete(c.node_for_stage(s),100)
                self.assertEqual(c.finished,s==30)
            self.assertEqual(c.story.clear_scene(30).id,"finale")
            c.story.finish(c.story.clear_scene(30))
            c.journey.acknowledged=True
            self.assertEqual(snapshot(*restore(snapshot(c,h))),snapshot(c,h))

    def test_generated_island_locations_and_rewards(self):
        for s in range(26,31):
            for seed in range(16):
                l=build_level(s,seed);g=l["ground"]
                self.assertGreaterEqual(l["vertical_span"],l["width"]/3)
                self.assertGreaterEqual(len(l["caverns"]),3)
                self.assertGreater(len(l["terrain_challenges"]),2)
                self.assertEqual(l["goal"].bottom,g[-1].top)
                self.assertEqual(len({e.xp_key for e in l["enemies"]}),len(l["enemies"]))
                self.assertEqual(len({p.xp_key for p in l["pickups"]}),len(l["pickups"]))
                for cache in l["gear_caches"]:
                    body=pygame.Rect(cache.x-20,cache.feet-80,40,80)
                    self.assertFalse(any(body.colliderect(r) for r in l["platforms"]))
                    self.assertTrue(any(body.move(0,1).colliderect(r) for r in l["platforms"]))
                self.assertEqual(s in (28,30),any(e.kind=="nogard_boss" for e in l["enemies"]))
                if s==27:self.assertIn("island_water",l)
                if s==29:self.assertEqual(len(l["island_glide"]),2)

    def test_local_traversals_all_heroes(self):
        water=build_level(27,786);r=water["island_water"]
        wind=build_level(29,786);zone=wind["island_glide"][0]
        for hero in CHAR_ORDER:
            p=Player(hero,0,0)
            position(p,r.centerx,r.bottom)
            water["island_breath"]=5.
            island.aftermath(water,p,SilentSounds(),1.)
            self.assertEqual(water["island_breath"],4.)
            position(p,r.left-50,r.bottom)
            island.aftermath(water,p,SilentSounds(),1.)
            self.assertEqual(water["island_breath"],5.)
            position(p,zone.centerx,zone.centery)
            p.glide_allowed=False;island.prepare(wind,p)
            self.assertTrue(p.glide_allowed)
            position(p,90,550)
            p.glide_allowed=False;island.prepare(wind,p)
            self.assertFalse(p.glide_allowed)

    def test_final_boss_third_phase_telegraph_and_recovery(self):
        b=Enemy("nogard_boss",500,460,0,1800,boss_spec=BOSSES[30])
        p=Player("forty",600,478);shots=[]
        b.hp=b.max_hp//4
        self.assertEqual(b.boss_phase,3)
        for i in range(180):
            b.update(1/60,p,shots,SilentSounds())
            if b.ai_state=="recover":break
        self.assertEqual(b.attack_pattern,"crossfire")
        self.assertEqual(b.ai_state,"recover")
        self.assertEqual(len(shots),4)
        self.assertEqual({q.pos_y for q in shots},{b.rect.bottom-13,b.rect.bottom-53})
        self.assertFalse(b.deals_contact_damage)
        self.assertGreaterEqual(b.ai_timer,.7)

    def test_render_stage_and_map_and_final_boss_gate(self):
        with TemporaryDirectory() as temp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(temp)/"save.json")
            try:
                g.campaign=restore(self.old_save())[0]
                g.map_view.draw(g.screen,g.campaign)
                for s in range(26,31):
                    g.campaign.focus=g.campaign.node_for_stage(s)
                    self.assertEqual(g.map_view.hit_node(g.campaign,g.map_view.point(g.campaign.nodes[g.campaign.focus].position)),g.campaign.focus)
                    g.stage_idx=s-1;g.start_stage();g.draw_play()
                    boss=next((e for e in g.level["enemies"] if e.kind=="nogard_boss"),None)
                    if boss:
                        position(g.player,boss.rect.centerx-120,boss.rect.bottom)
                        g.cam_x=max(0,boss.rect.centerx-660);g.cam_y=boss.rect.bottom-550
                        g.draw_play()
                        if s==30:
                            boss.hp=boss.max_hp//4
                            g.draw_play()
                            position(g.player,g.level["goal"].centerx,g.level["goal"].bottom)
                            g.update(1/60)
                            self.assertEqual(g.state,"PLAY")
                    if s<30:g.campaign.complete(g.campaign.node_for_stage(s),100)
            finally:pygame.quit()
