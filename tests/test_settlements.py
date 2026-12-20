"""Pontos pacíficos, preços regionais, equipamentos e navegação sem alterar o grafo."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import unittest
from unittest.mock import patch
import pygame
from campaign import Campaign, project
from constants import CHAR_ORDER
from inventory import CATALOG
from journey import totals
from main import Game
from savegame import snapshot, restore, SaveStore
from settlements import SITES, SITE_BY_ID, nearest_market
from settlement_view import Street, ACTOR_X, STREET_WIDTH
from quests import NPC_NAMES
from npc_art import PALETTES
from test_regressions import SilentSounds


def complete_until(c,stage):
    for sid in (1,2,4,5,6,7,9,10,11,12,14,15,16,17,19,20):
        if sid>stage:break
        c.complete(c.node_for_stage(sid),100)


class SettlementTests(unittest.TestCase):
    def test_sites_are_optional_and_map_separated(self):
        c=Campaign(seed=786)
        self.assertEqual(len(SITES),8)
        self.assertEqual(sum(bool(s.market) for s in SITES),4)
        self.assertEqual([s.id for s in SITES if s.available(c)],["posto_bosque"])
        for site in SITES:
            for n in c.nodes.values():
                self.assertGreater(math.dist(project(site.position),n.position),32)
            for other in SITES:
                if other!=site:self.assertGreater(math.dist(project(site.position),project(other.position)),30)
            for npc in site.residents:
                self.assertIn(npc.key,NPC_NAMES)
                self.assertIn(npc.key,PALETTES)
        self.assertEqual(nearest_market(c,20).id,"posto_bosque")
        complete_until(c,5)
        self.assertTrue(SITE_BY_ID["posto_leste"].available(c))
        self.assertFalse(SITE_BY_ID["posto_sul"].available(c))
        complete_until(c,20)
        self.assertTrue(all(s.available(c) for s in SITES))
        self.assertEqual(len(c.completed),16)
        self.assertEqual(c.total_score,1600)
        self.assertTrue(c.finished)

    def test_upgrades_replace_and_do_not_stack(self):
        c=Campaign()
        i=c.inventory
        i.coins=1000
        self.assertTrue(i.buy("armor","happidoh",c.story.party)[0])
        market=SITE_BY_ID["posto_leste"].market
        before=i.coins
        self.assertTrue(i.buy("armor_coastal","happidoh",c.story.party,market.price("armor_coastal"))[0])
        self.assertEqual(i.coins,before-142)
        self.assertEqual(i.equipment["happidoh"],{"armor_coastal"})
        self.assertEqual(i.stat_bonuses("happidoh"),{"hp":24})
        self.assertFalse(i.buy("armor","happidoh",c.story.party)[0])
        self.assertFalse(i.buy("armor_coastal","happidoh",c.story.party)[0])
        data=snapshot(c,"happidoh")
        self.assertEqual(restore(data)[0].inventory.equipment,i.equipment)
        data["inventory"]["equipment"]["happidoh"].append("armor")
        with self.assertRaises(ValueError):restore(data)

    def test_walk_bounds_and_contextual_conversations(self):
        c=Campaign()
        s=SITE_BY_ID["tocas_bosque"];r=s.residents[0]
        first=s.scene(c,r,"happidoh").lines[0].text
        c.inventory.mark(s.anchor,s.talk_event(r))
        self.assertNotEqual(first,s.scene(c,r,"happidoh").lines[0].text)
        complete_until(c,5)
        self.assertEqual(s.scene(c,r,"happidoh").lines[0].text,r.after)
        street=Street(s)
        for _ in range(500):street.update(1/60,defaultdict(bool,{pygame.K_d:True}))
        self.assertEqual(street.x,STREET_WIDTH-42)
        for _ in range(500):street.update(1/60,defaultdict(bool,{pygame.K_a:True}))
        self.assertEqual(street.x,42)
        self.assertIsNone(street.nearby())
        street.x=ACTOR_X[0]
        self.assertIs(street.nearby(),r)

    def test_map_site_shop_dialogue_save_and_return(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"campaign.json"
            with patch("main.SoundManager",return_value=SilentSounds()):
                g=Game(save_path=path)
            try:
                def press(key):
                    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=key,mod=0))
                    g.handle_events()
                def click(xy):
                    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=xy))
                    g.handle_events()
                g.state="MAP"
                locked=SITE_BY_ID["posto_ponta"]
                click(g.map_view.point(project(locked.position)))
                press(pygame.K_RETURN)
                self.assertEqual(g.state,"MAP")
                first=SITE_BY_ID["posto_bosque"]
                click(g.map_view.point(project(first.position)))
                click(g.map_view.start_rect.center)
                self.assertEqual(g.state,"SETTLEMENT")
                self.assertTrue(first.visited(g.campaign))
                self.assertEqual(len(g.campaign.completed),0)
                self.assertEqual(g.campaign.journey.attempts,0)
                g.settlement_view.draw(g.screen,g.street,"happidoh",g.campaign,0)
                g.street.x=ACTOR_X[0]
                press(pygame.K_r)
                self.assertEqual(g.state,"SHOP")
                self.assertEqual(g.inventory_view.site.id,first.id)
                self.assertEqual(g.inventory_view.market.price("bandage"),18)
                press(pygame.K_RETURN)
                self.assertEqual(g.campaign.inventory.coins,2)
                press(pygame.K_ESCAPE)
                self.assertEqual(g.state,"SETTLEMENT")
                self.assertEqual(g.street.x,ACTOR_X[0])
                g.street.x=ACTOR_X[1]
                press(pygame.K_r)
                self.assertEqual(g.state,"SETTLEMENT_DIALOGUE")
                g.dialogue_view.draw(g.screen,g.dialogue,0,0)
                press(pygame.K_RETURN)
                press(pygame.K_RETURN)
                self.assertEqual(g.state,"SETTLEMENT")
                self.assertEqual(totals(g.campaign)["conversations"],2)
                self.assertFalse(g.campaign.story.seen)
                press(pygame.K_ESCAPE)
                self.assertEqual(g.state,"MAP")
                self.assertEqual(g.campaign.focus,"aurenval")
                complete_until(g.campaign,5)
                g.campaign.inventory.collect(6,"test:dispatch","dispatch")
                click(g.map_view.point(project(SITE_BY_ID["posto_leste"].position)))
                press(pygame.K_RETURN)
                g.street.x=ACTOR_X[0]
                press(pygame.K_r)
                self.assertEqual(g.inventory_view.site.id,"posto_leste")
                self.assertNotIn("sell:relic",g.inventory_view.rows)
                g.shop_focus=g.inventory_view.rows.index("sell:dispatch")
                press(pygame.K_RETURN)
                self.assertEqual(g.campaign.inventory.coins,38)
                self.assertEqual(g.campaign.inventory.goods["dispatch"],0)
                loaded=SaveStore(path).load()[0][0]
                self.assertEqual(totals(loaded)["settlements"],2)
                self.assertEqual(len(loaded.completed),4)
                self.assertEqual(loaded.inventory.coins,38)
                self.assertEqual(g.campaign.journey.attempts,0)
                press(pygame.K_ESCAPE)
                press(pygame.K_ESCAPE)
                click(g.map_view.point(g.campaign.nodes["trilhas"].position))
                press(pygame.K_RETURN)
                self.assertEqual(g.state,"SELECT")
                self.assertIsNone(g.site_focus)
            finally:pygame.quit()

    def test_draw_every_site_and_market(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game()
        try:
            complete_until(g.campaign,20)
            for s in SITES:
                self.assertTrue(g.enter_settlement(s.id))
                for x in (125,*ACTOR_X,STREET_WIDTH-42):
                    g.street.x=x
                    for hero in CHAR_ORDER:g.settlement_view.draw(g.screen,g.street,hero,g.campaign,2)
                if s.market:
                    self.assertTrue(g.open_shop(s))
                    g.inventory_view.draw(g.screen,g.campaign,"happidoh",0,"")
                    self.assertLessEqual(len(g.inventory_view.rows),9)
                g.leave_settlement()
        finally:pygame.quit()
