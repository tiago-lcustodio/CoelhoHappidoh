"""Missões pessoais, upgrade de arma/técnica e saves anteriores."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from campaign import Campaign
from constants import CHAR_ORDER
from inventory import article_for, CATALOG, Inventory
from discoveries import BY_ID
from personal_quests import QUESTS_PERSONAL, contact, dialogue, finish_dialogue, install_token
from settlements import SITE_BY_ID
from savegame import snapshot,restore
from test_regressions import unlock_test_party,SilentSounds
from test_settlements import complete_until
from main import Game
from exploration import position
from journey import totals
from entities import Player

class PersonalTests(unittest.TestCase):
    def test_no_unearned_grant_and_equipment_progression(self):
        i=Inventory();party=tuple(CHAR_ORDER);i.coins=1000
        self.assertFalse(i.buy("weapon_personal","happidoh",party)[0])
        self.assertFalse(i.buy("technique","happidoh",party,1)[0])
        self.assertTrue(i.buy("weapon","happidoh",party)[0])
        self.assertTrue(i.grant_equipment("weapon_personal","happidoh",party))
        self.assertTrue(i.buy("weapon_fine","happidoh",party)[0])
        self.assertFalse(i.grant_equipment("weapon_personal","happidoh",party))
        self.assertTrue(i.buy("weapon_master","happidoh",party)[0])
        self.assertEqual(i.stat_bonuses("happidoh")["attack_dmg"],9)
        self.assertTrue(i.grant_equipment("technique","happidoh",party))
        p=Player("happidoh",0,0,1,i.stat_bonuses("happidoh"))
        self.assertAlmostEqual(p.cfg["secondary_mult"],1.95)
        self.assertNotEqual(article_for("forty","weapon").name,article_for("form","weapon").name)

    def test_six_quests_live_flow_and_no_duplicate_rewards(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game()
        try:
            c=g.campaign;unlock_test_party(g);complete_until(c,20)
            for q in QUESTS_PERSONAL:
                site=SITE_BY_ID[q.site];npc=next(n for n in site.residents if n.key==q.npc)
                self.assertEqual(BY_ID[q.secret].stage,q.stage)
                self.assertEqual(BY_ID[q.secret].hero,q.hero)
                other=next(h for h in CHAR_ORDER if h!=q.hero)
                self.assertIsNone(contact(c,site,npc,other))
                g.selected_char_idx=CHAR_ORDER.index(q.hero)
                self.assertTrue(g.enter_settlement(q.site))
                from settlement_view import ACTOR_X
                g.street.x=ACTOR_X[site.residents.index(npc)]
                self.assertTrue(g.interact_settlement())
                self.assertEqual(q.status(c),"open")
                while g.state=="SETTLEMENT_DIALOGUE":g.advance_dialogue()
                self.assertEqual(q.status(c),"active")
                old=c.inventory.coins
                g.stage_idx=q.stage-1;g.start_stage()
                door=next(d for d in g.level["secret_doors"] if d.id==q.secret)
                c.inventory.mark(q.stage,door.secret.mechanism)
                position(g.player,door.x,door.feet)
                self.assertTrue(g.enter_room(door))
                token=next(p for p in g.level["pickups"] if p.kind=="keepsake")
                position(g.player,token.rect.centerx,token.base_y+20)
                g.update(1/60)
                self.assertTrue(token.collected)
                self.assertEqual(q.status(c),"ready")
                # No duplicate token on re-entry.
                g.exit_room()
                position(g.player,door.x,door.feet)
                self.assertTrue(g.enter_room(door))
                self.assertFalse(any(p.kind=="keepsake" for p in g.level["pickups"]))
                g.exit_room()
                g.return_to_map()
                g.selected_char_idx=CHAR_ORDER.index(q.hero);g.enter_settlement(q.site)
                g.street.x=ACTOR_X[site.residents.index(npc)]
                self.assertTrue(g.interact_settlement())
                before=c.inventory.coins
                while g.state=="SETTLEMENT_DIALOGUE":g.advance_dialogue()
                self.assertEqual(q.status(c),"complete")
                self.assertEqual(c.inventory.coins,before+q.coins)
                self.assertIn(q.gear,c.inventory.equipment[q.hero])
                self.assertIsNone(contact(c,site,npc,q.hero))
                g.interact_settlement()
                while g.state=="SETTLEMENT_DIALOGUE":g.advance_dialogue()
                self.assertEqual(c.inventory.coins,before+q.coins)
            loaded=restore(snapshot(c,"form"))[0]
            self.assertTrue(all(q.status(loaded)=="complete" for q in QUESTS_PERSONAL))
            self.assertEqual(totals(loaded)["personal_quests"],6)
            for hero in CHAR_ORDER:
                self.assertIn("technique",loaded.inventory.equipment[hero])
            g.journal_view.draw(g.screen,c,1,2)
            g.draw_select(party_only=True)
        finally:pygame.quit()

    def test_locked_and_unaccepted_chamber(self):
        c=Campaign()
        for q in QUESTS_PERSONAL:
            self.assertEqual(q.status(c),"locked")
            room={"pickups":[]}
            self.assertFalse(install_token(room,c,q.secret,q.hero))
            self.assertEqual(room["pickups"],[])
