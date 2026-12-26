import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import pygame
from campaign import Campaign
from main import Game
from story import ROUTES
from narrative import group_scene
from inventory_view import PAGE
from savegame import snapshot,restore
from settlements import SITE_BY_ID
from test_regressions import SilentSounds,unlock_test_party
from hero_gear import owned,select
from equipment_view import options,row_state,equip

class Fix0901(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        with patch("main.SoundManager",return_value=SilentSounds()):self.g=Game(save_path=Path(self.tmp.name)/"campaign.json")
    def tearDown(self):
        pygame.quit();self.tmp.cleanup()

    def last(self):
        g=self.g
        while g.dialogue_index<len(g.dialogue.lines)-1:g.advance_dialogue()

    def test_multiple_topics_and_revisit_memory(self):
        g=self.g;c=g.campaign
        c.complete(c.start,100);c.complete(c.node_for_stage(2),100)
        self.assertTrue(g.enter_settlement("tocas_bosque"))
        site=g.street.site;resident=site.residents[0]
        g.settlement_resident=resident
        scene=site.scene(c,resident,"happidoh")
        g.init_dialogue(scene,"SETTLEMENT","SETTLEMENT_DIALOGUE",2)
        self.last()
        npc,opts=g.dialogue_choice();self.assertEqual(npc,"rima")
        first=opts[0].label
        self.assertTrue(g.select_dialogue_choice(0))
        self.last()
        npc,opts=g.dialogue_choice()
        self.assertNotIn(first,[o.label for o in opts])
        seen={first}
        for _ in range(12):
            choice=g.dialogue_choice()
            if not choice:break
            self.assertNotIn(choice[1][0].label,seen)
            seen.add(choice[1][0].label)
            self.assertTrue(g.select_dialogue_choice(0));self.last()
        self.assertIsNone(g.dialogue_choice())
        g.advance_dialogue();self.assertEqual(g.state,"SETTLEMENT")
        c=restore(snapshot(c,"happidoh"))[0];g.campaign=c
        scene=site.scene(c,resident,"happidoh")
        g.settlement_resident=resident
        g.init_dialogue(scene,"SETTLEMENT","SETTLEMENT_DIALOGUE",2)
        self.last()
        self.assertIsNone(g.dialogue_choice())
        g.advance_dialogue()
        scene=site.scene(c,resident,"happidoh")
        g.init_dialogue(scene,"SETTLEMENT","SETTLEMENT_DIALOGUE",2)
        self.assertEqual(g.state,"SETTLEMENT")

    def test_no_self_and_explicit_end(self):
        g=self.g;c=g.campaign
        self.assertIsNone(group_scene(c,"happidoh",1))
        g.open_dialogue(ROUTES,"MAP");self.last()
        self.assertIsNone(g.dialogue_choice())
        g.advance_dialogue();self.assertIn("routes",c.story.seen)
        unlock_test_party(g)
        scene=group_scene(c,"happidoh",1)
        g.open_dialogue(scene,"MAP");self.last()
        npc,opts=g.dialogue_choice()
        self.assertNotEqual(npc,"happidoh")
        self.assertEqual(opts[-1].action,"close")
        g.select_dialogue_choice(len(opts)-1);self.assertEqual(g.state,"MAP")

    def test_field_choice_decline_and_accept(self):
        g=self.g;g.start_stage()
        # Construir a mesma cena que o contato usa, sem depender das coordenadas.
        from story import Scene,Line
        from quests import QUESTS
        q=QUESTS[1];scene=Scene("field:1",q.title,"Bosque",(Line(q.npc,q.briefing),))
        g.init_dialogue(scene,"PLAY","FIELD_DIALOGUE",1)
        self.assertEqual(g.dialogue_choice()[1][-1].action,"decline")
        g.dialogue_view.draw(g.screen,g.dialogue,0,0,g.dialogue_choice())
        self.assertLessEqual(g.dialogue_view.choice_rects[-1].bottom,701)
        g.select_dialogue_choice(len(g.dialogue_choice()[1])-1)
        self.assertNotIn(1,g.campaign.journal.accepted)
        g.init_dialogue(scene,"PLAY","FIELD_DIALOGUE",1)
        opts=g.dialogue_choice()[1]
        g.select_dialogue_choice(next(i for i,o in enumerate(opts) if o.action=="close"))
        self.assertIn(1,g.campaign.journal.accepted)

    def test_equipment_sale_and_buyback_with_save(self):
        c=self.g.campaign;inv=c.inventory;hero="happidoh";party=c.story.party
        inv.coins=1000
        self.assertTrue(inv.buy("armor",hero,party)[0])
        self.assertFalse(inv.sell_equipment(hero,"armor",party)[0])
        inv.buy("armor_coastal",hero,party)
        row=next(r for r in options(inv,hero) if r[1]=="armor")
        self.assertIn("vendável",row_state(inv,hero,row))
        before=inv.coins
        self.assertTrue(inv.sell_equipment(hero,"armor",party)[0])
        self.assertEqual(inv.coins-before,33)
        self.assertNotIn("armor",inv.owned_catalog(hero))
        inv.mark(4,"gear:h_bow");inv.mark(21,"gear:h_longbow")
        self.assertTrue(select(inv,hero,"primary","h_longbow"))
        inv.upgrades[hero]["h_bow"]=2
        self.assertTrue(inv.sell_equipment(hero,"h_bow",party)[0])
        self.assertTrue(inv.claimed(4,"gear:h_bow"))
        self.assertNotIn("h_bow",[g.id for g in owned(inv,hero)])
        self.assertFalse(inv.sell_equipment(hero,"h_bow",party)[0])
        c=restore(snapshot(c,hero))[0];inv=c.inventory
        self.assertEqual(inv.sold_gear[hero]["h_bow"],2)
        self.assertTrue(inv.buyback(hero,"h_bow",party)[0])
        self.assertEqual(inv.upgrades[hero]["h_bow"],2)
        self.assertEqual(inv.loadout(hero)["primary_name"],"Arco dos estreitos")
        self.assertIn("h_bow",[g.id for g in owned(inv,hero)])
        self.assertFalse(inv.buyback(hero,"h_bow",party)[0])
        self.assertTrue(restore(snapshot(c,hero)))
        inv.grant_equipment("weapon_personal",hero,party)
        inv.equip_catalog(hero,"attack_dmg",None)
        self.assertTrue(inv.sell_equipment(hero,"weapon_personal",party)[0])
        inv=restore(snapshot(c,hero))[0].inventory
        self.assertTrue(inv.buyback(hero,"weapon_personal",party)[0])
        self.assertIn("weapon_personal",inv.owned_catalog(hero))

    def test_shop_two_columns_confirmation_and_paging(self):
        g=self.g;c=g.campaign;inv=c.inventory;h="happidoh";inv.coins=2000;c.complete(c.start,10)
        inv.buy("armor",h,c.story.party);inv.buy("armor_coastal",h,c.story.party)
        for stage,key in [(4,"h_bow"),(7,"h_boots"),(10,"h_quiver"),(13,"h_cloak"),(17,"h_ring"),(21,"h_longbow")]:inv.mark(stage,"gear:"+key)
        self.assertTrue(g.open_shop(SITE_BY_ID["posto_bosque"]))
        v=g.inventory_view;g.shop_focus=v.rows.index("gear:armor");v.draw(g.screen,c,h,g.shop_focus,"")
        self.assertLess(v.row_rects[0].x,640);self.assertGreater(v.row_rects[g.shop_focus].x,640)
        before=inv.coins;g.shop_action();self.assertEqual(inv.coins,before)
        self.assertIn("armor",inv.owned_catalog(h))
        g.shop_action();self.assertNotIn("armor",inv.owned_catalog(h))
        self.assertGreater(inv.coins,before)
        self.assertGreater(len(v.sell_rows),PAGE)
        g.shop_focus=len(v.rows)-1;v.draw(g.screen,c,h,g.shop_focus,"")
        self.assertGreater(v.row_rects[-1].w,0)
        self.assertLessEqual(v.row_rects[-1].bottom,570)

if __name__=="__main__":unittest.main()
