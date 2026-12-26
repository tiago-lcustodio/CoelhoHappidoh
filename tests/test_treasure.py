"""Tesouros opcionais, pistas, comércio e migração de campanhas."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pygame
from campaign import Campaign
from exploration import position, build_room
from inventory import Inventory, TRADE_GOODS
from journey import totals
from levels import build_level
from main import Game
from savegame import snapshot, restore, SaveStore
from test_regressions import SilentSounds
from treasure import Chest, KEY_EVENT, LOCKED_CHEST


class TreasureTests(unittest.TestCase):
    def test_generated_content_stable_and_reachable(self):
        for stage in range(1,21):
            for seed in (0,1,786,2026):
                level=build_level(stage,seed)
                self.assertEqual(level["chests"],build_level(stage,seed)["chests"])
                chest=level["chests"][0]
                self.assertTrue(any(r.left+20<=chest.x<=r.right-20 and r.top==chest.feet
                                    for r in level["platforms"]))
                body=pygame.Rect(chest.x-20,chest.feet-72,40,72)
                self.assertFalse(any(body.colliderect(r) for r in level["platforms"]))
                keys=[pk for pk in level["pickups"] if pk.kind=="key" and pk.xp_key==KEY_EVENT]
                self.assertEqual(len(keys),int(stage>=4))
                if keys:
                    key=keys[0]
                    self.assertEqual(key.xp_key,KEY_EVENT)
                    floor=level["tunnels"][0]["floor"]
                    self.assertEqual(key.base_y+35,floor.top)
                    self.assertTrue(floor.left<key.rect.centerx<floor.right)
                for portal in level["portals"]:
                    room=build_room(stage,portal,seed,"meadow")
                    c=room["chests"][0]
                    self.assertEqual(c.locked,portal.id=="surface" and stage>=4)
                    self.assertFalse(any(pygame.Rect(c.x-20,c.feet-72,40,72).colliderect(r)
                                         for r in room["platforms"]))

    def test_unique_chest_region_key_and_sales(self):
        inv=Inventory()
        chest=Chest(LOCKED_CHEST,100,550,(("amber",1),("dispatch",1),("coin",10)),True)
        self.assertFalse(inv.open_chest(4,chest)[0])
        self.assertFalse(inv.sell_good("amber")[0])
        inv.collect(5,KEY_EVENT,"key")
        self.assertFalse(inv.open_chest(4,chest)[0])
        inv.collect(4,KEY_EVENT,"key")
        self.assertTrue(inv.open_chest(4,chest)[0])
        self.assertFalse(inv.has_key(4))
        self.assertTrue(inv.has_key(5))
        self.assertTrue(inv.has_dispatch(4))
        self.assertFalse(inv.open_chest(4,chest)[0])
        self.assertEqual(inv.coins,30)
        self.assertTrue(inv.sell_good("amber")[0])
        self.assertTrue(inv.sell_good("dispatch")[0])
        self.assertTrue(inv.has_dispatch(4))
        self.assertEqual(inv.coins,30+TRADE_GOODS["amber"].price+TRADE_GOODS["dispatch"].price)
        self.assertFalse(inv.sell_good("dispatch")[0])

    def test_schema2_migration_and_roundtrip(self):
        c=Campaign(seed=42)
        c.inventory.collect(1,"legacy","scroll",5)
        c.inventory.collect(1,"legacy:coin","coin",13)
        old=snapshot(c,"happidoh")
        old["schema"]=2
        old["journal"]["facts"]={k:v for k,v in old["journal"]["facts"].items() if int(k)<=20}
        old["inventory"].pop("goods")
        migrated=restore(old)[0]
        self.assertEqual(migrated.inventory.scrolls,5)
        self.assertEqual(migrated.inventory.coins,33)
        self.assertEqual(migrated.inventory.goods,dict.fromkeys(TRADE_GOODS,0))
        inv=migrated.inventory
        inv.collect(4,KEY_EVENT,"key")
        inv.open_chest(4,Chest("chest:upper",0,0,(("chart",1),("dispatch",1))))
        current=snapshot(migrated,"happidoh")
        loaded=restore(current)[0]
        self.assertTrue(loaded.inventory.has_key(4))
        self.assertTrue(loaded.inventory.has_chart(4))
        self.assertTrue(loaded.inventory.has_dispatch(4))
        self.assertEqual(loaded.inventory.goods["dispatch"],1)
        self.assertEqual(totals(loaded)["chests"],1)
        bad=snapshot(migrated,"happidoh")
        bad["inventory"]["goods"]["amber"]=-1
        with self.assertRaises(ValueError):restore(bad)

    def test_play_pickup_checkpoint_revisit_and_shop(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("main.SoundManager",return_value=SilentSounds()):
                g=Game(save_path=Path(tmp)/"campaign.json")
            try:
                g.stage_idx=3
                g.start_stage()
                inv=g.campaign.inventory
                g.capture_checkpoint()
                chest=g.level["chests"][0]
                position(g.player,chest.x,chest.feet)
                def press_r():
                    while g.state=="DOCUMENT":g.close_document()
                    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_r,mod=0))
                    g.handle_events()
                press_r()
                self.assertTrue(inv.has_chart(4))
                self.assertTrue(inv.claimed(4,chest.id))
                g.draw_play()
                portal=g.level["portals"][0]
                position(g.player,portal.x,portal.feet)
                press_r()
                locked=g.level["chests"][0]
                position(g.player,locked.x,locked.feet)
                press_r()
                self.assertFalse(inv.claimed(4,locked.id))
                position(g.player,90,550)
                press_r()
                key=next(pk for pk in g.level["pickups"] if pk.kind=="key")
                position(g.player,key.rect.centerx,key.base_y+35)
                g.update(1/60)
                self.assertTrue(inv.has_key(4))
                # Retomar checkpoint não apaga a chave ou restaura o baú.
                g.start_stage(True)
                self.assertTrue(next(pk for pk in g.level["pickups"] if pk.kind=="key").collected)
                portal=g.level["portals"][0]
                position(g.player,portal.x,portal.feet)
                press_r()
                locked=g.level["chests"][0]
                position(g.player,locked.x,locked.feet)
                press_r()
                self.assertTrue(inv.claimed(4,locked.id))
                self.assertFalse(inv.has_key(4))
                g.draw_play()
                coins=inv.coins
                goods=dict(inv.goods)
                press_r()
                self.assertEqual(inv.coins,coins)
                self.assertEqual(inv.goods,goods)
                position(g.player,90,550)
                press_r()
                g.return_to_map()
                g.state="MAP"
                g.campaign.complete(g.campaign.start,100)
                self.assertTrue(g.open_shop())
                kind=next(k for k,v in inv.goods.items() if v)
                g.shop_focus=g.inventory_view.rows.index("sell:"+kind)
                g.inventory_view.draw(g.screen,g.campaign,g.player.char_id,g.shop_focus,"")
                g.shop_action()
                self.assertEqual(inv.coins,coins+TRADE_GOODS[kind].price)
                self.assertEqual(inv.goods[kind],goods[kind]-1)
                loaded=SaveStore(g.save_store.path).load()[0][0]
                self.assertTrue(loaded.inventory.claimed(4,LOCKED_CHEST))
                self.assertEqual(loaded.inventory.goods,inv.goods)
                self.assertEqual(totals(loaded)["chests"],2)
                g.start_stage()
                key=next(pk for pk in g.level["pickups"] if pk.kind=="key")
                self.assertTrue(key.collected)
                g.journal_view.draw(g.screen,g.campaign,4)
            finally:
                pygame.quit()
