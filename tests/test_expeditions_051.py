import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import pygame
from campaign import Campaign
from constants import CHAR_ORDER
from entities import Player
from exploration import position
from expeditions import EXPEDITIONS,build,prepare,aftermath,reveal,complete,choose,price
from hero_gear import BY_ID,owned
from main import Game
from settlements import SITE_BY_ID,visible_sites
from savegame import snapshot,restore
from test_regressions import SilentSounds

class ExpeditionTests(unittest.TestCase):
    def test_discovery_rewards_decisions_and_save(self):
        c=Campaign(seed=786);inv=c.inventory
        for i,e in enumerate(EXPEDITIONS):
            site=SITE_BY_ID[e.id]
            self.assertNotIn(site,visible_sites(c))
            self.assertFalse(complete(c,e,"happidoh"))
            self.assertTrue(reveal(c,e));self.assertFalse(reveal(c,e))
            self.assertIn(site,visible_sites(c))
            self.assertTrue(complete(c,e,"happidoh"))
            coins=inv.coins
            self.assertFalse(complete(c,e,"happidoh"));self.assertEqual(coins,inv.coins)
            gear=BY_ID[e.gear];self.assertIn(gear,owned(inv,gear.hero))
            choice="community" if i%2==0 else "personal"
            self.assertTrue(choose(c,e,choice));self.assertFalse(choose(c,e,"personal" if i%2==0 else "community"))
            market=SITE_BY_ID[e.market]
            self.assertEqual(price(c,market,"bandage",100),85 if i%2==0 else 100)
        loaded=restore(snapshot(c,"happidoh"))[0]
        self.assertEqual(loaded.completed,c.completed)
        self.assertEqual(loaded.inventory._claimed,inv._claimed)
        self.assertEqual(len(loaded.nodes),25)
        for e in EXPEDITIONS:self.assertTrue(e.completed(loaded));self.assertIsNotNone(e.decision(loaded))

    def test_cart_can_carry_every_hero(self):
        e=next(e for e in EXPEDITIONS if e.mode=="cart")
        for hero in CHAR_ORDER:
            l=build(e,786);m=l["moving_plats"][0]
            p=Player(hero,0,0);position(p,m.rect.centerx,m.rect.top)
            p.on_ground=True;p.riding_platform=m
            for _ in range(300):
                m.update(1/60)
                p.update(1/60,defaultdict(bool),(False,)*3,l["platforms"],[m],[],0,SilentSounds(),[])
            self.assertGreater(p.rect.centerx,l["ground"][1].left-90)
            self.assertEqual(p.rect.bottom,m.rect.top)
            for _ in range(30):
                m.update(1/60)
                p.update(1/60,defaultdict(bool,{pygame.K_d:True}),(False,)*3,l["platforms"],[m],[],0,SilentSounds(),[])
            self.assertGreater(p.rect.centerx,l["ground"][1].left)
            self.assertEqual(p.rect.bottom,l["ground"][1].top)

    def test_glide_crosses_wide_gaps_for_every_hero(self):
        e=next(e for e in EXPEDITIONS if e.mode=="glide")
        for hero in CHAR_ORDER:
            l=build(e,786);a,b=l["ground"][:2]
            p=Player(hero,0,0);position(p,a.right-19,a.top);p.on_ground=True
            prepare(l,p,1/60);p.glide_meter=8.
            self.assertTrue(p.try_jump(SilentSounds(),l["platforms"]))
            keys=defaultdict(bool,{pygame.K_d:True,pygame.K_SPACE:True})
            for _ in range(260):
                p.update(1/60,keys,(False,)*3,l["platforms"],[],[],0,SilentSounds(),[])
                if p.on_ground and p.rect.centerx>b.left:break
            self.assertGreater(p.rect.centerx,b.left)
            self.assertEqual(p.rect.bottom,b.top)

    def test_flood_and_storm(self):
        e=next(e for e in EXPEDITIONS if e.mode=="flood");l=build(e,1);p=Player("forty",600,500)
        prepare(l,p,2);self.assertLess(l["flood_y"],900)
        l["flood_y"]=50;l["breath"]=.1;hp=p.hp
        aftermath(l,p,SilentSounds(),1);self.assertLess(p.hp,hp)
        e=next(e for e in EXPEDITIONS if e.mode=="storm");l=build(e,1)
        position(p,800,550);prepare(l,p,3);self.assertGreater(l["scroll_front"],0)
        self.assertTrue(any(en.kind=="nogard_boss" for en in l["enemies"]))

    def test_game_entry_clear_return_and_map(self):
        with TemporaryDirectory() as tmp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(tmp)/"save.json")
            try:
                for e in EXPEDITIONS:
                    source=SITE_BY_ID[e.source]
                    g.campaign.inventory.mark(source.anchor,"site:"+source.id+":discover")
                    self.assertTrue(g.enter_settlement(source.id))
                    resident=next(r for r in source.residents if r.key==e.npc)
                    with patch.object(g.street,"nearby",return_value=resident):
                        self.assertTrue(g.interact_expedition())
                        g.advance_dialogue();g.advance_dialogue()
                    self.assertIn(e.id,g.map_targets())
                    before=g.campaign.completed
                    self.assertTrue(g.enter_settlement(e.id))
                    self.assertEqual(g.state,"PLAY")
                    with patch("pygame.key.get_pressed",return_value=defaultdict(bool)):
                        g.update(1/60)
                    g.draw_play()
                    if e.mode=="storm":
                        g.begin_stage_clear();self.assertEqual(g.state,"PLAY")
                        g.level["enemies"].clear()
                    g.begin_stage_clear();self.assertEqual(g.state,"BONUS_CLEAR")
                    self.assertEqual(g.campaign.completed,before)
                    g.return_to_map();self.assertEqual(g.site_focus,e.id)
                    g.map_view.draw(g.screen,g.campaign,e.id)
                g.journal_view.draw(g.screen,g.campaign,8,6)
            finally:pygame.quit()
