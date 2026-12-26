import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from main import Game
from campaign import Campaign
from narrative import ARCS,RECRUITS,check
from constants import HERO_ORDER,CHAR_ORDER
from field_documents import documents
from journal_entries import entries
from savegame import snapshot,restore
from test_regressions import SilentSounds,unlock_test_party
from test_settlements import complete_until
from assets import get_assets
from entities import Player
from settlements import SITE_BY_ID

class Narrative090(unittest.TestCase):
    def test_documents_distinct_and_save_migration(self):
        self.assertEqual(len({documents(s)["document:book"].title for s in range(1,31)}),30)
        for s in range(1,31):
            self.assertGreaterEqual(len(documents(s)["document:book"].text.split("\n\n")),3)
        c=Campaign();data=snapshot(c,"happidoh");data["schema"]=6
        for d in (data["progress"]["xp"],data["progress"]["claimed"],data["inventory"]["equipment"],data["inventory"]["acquired"],data["inventory"]["disabled_gear"],data["inventory"]["upgrades"]):
            for h in ("neria","liana"):d.pop(h)
        restored=restore(data)[0]
        self.assertEqual(restored.story.party,("happidoh",))
        self.assertEqual(restored.progress.xp("liana"),0)
        self.assertFalse(any(r.hero in ("liana","neria") for r in entries(restored)))
        restored.complete(restored.start,100)
        self.assertTrue(any(r.kind=="stage" and r.stage==1 and r.status=="complete" for r in entries(restored)))

    def test_secret_houses_recruitment_and_combat(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            c=g.campaign;unlock_test_party(g);complete_until(c,24)
            for h,(site,a,st,event,*_) in RECRUITS.items():
                self.assertNotIn(h,c.story.party)
                c.inventory.mark(a,"site:"+site+":discover")
                self.assertTrue(g.enter_settlement(site));g.street.x=334;self.assertTrue(g.street.toggle_house())
                g.street.x=795;self.assertTrue(g.interact_settlement())
                self.assertFalse(g.dialogue.recruit)
                while g.state=="SETTLEMENT_DIALOGUE":g.advance_dialogue()
                title=RECRUITS[h][4]
                r=next(r for r in entries(c) if r.title==title)
                self.assertEqual((r.category,r.status),("Secundárias","active"))
                self.assertTrue(r.pinnable)
                c.inventory.mark(st,event)
                self.assertEqual(next(r for r in entries(c) if r.title==title).status,"ready")
                self.assertTrue(g.interact_settlement())
                self.assertEqual(g.dialogue.recruit,h)
                while g.dialogue_index<len(g.dialogue.lines)-1:g.advance_dialogue()
                self.assertTrue(g.select_dialogue_choice(1))
                while g.state=="SETTLEMENT_DIALOGUE":g.advance_dialogue()
                self.assertIn(h,c.story.party)
                self.assertEqual(next(r for r in entries(c) if r.title==title).status,"complete")
                g.settlement_view.draw(g.screen,g.street,h,c,0)
                g.selected_char_idx=HERO_ORDER.index(h);g.stage_idx=23;g.start_stage()
                g.draw_play()
                p=g.player;p.safe_camp=False
                self.assertTrue(p.try_attack(g.projectiles,g.sounds))
                for _ in range(18):p._update_bow(1/60,g.projectiles,g.sounds)
                p.attack_timer=0;self.assertTrue(p.try_secondary(g.projectiles,g.sounds))
                if h=="liana":self.assertGreaterEqual(len(g.projectiles),4)
                get_assets().climb_hero(h,.4)
                g.draw_play()
                arc=next(a for a in ARCS if a.hero==h)
                c.inventory.mark(arc.anchor(),arc.event+":accept")
                for stage,event,_ in arc.objectives:
                    if event!="clear":c.inventory.mark(stage,event)
                from narrative import finish
                from story import Scene
                self.assertEqual(arc.status(c),"ready")
                self.assertTrue(finish(c,SITE_BY_ID[site],Scene(arc.event+":complete","","",())))
                self.assertTrue(c.inventory.loadout(h)["ultimate_unlocked"])
                self.assertEqual(arc.status(c),"complete")
            self.assertEqual(restore(snapshot(c,"liana"))[0].story.party,c.story.party)
            g.draw_select();g.journey_view.draw(g.screen,c,0)
        finally:pygame.quit()

    def test_reading_and_pinning(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.start_stage();p=next(p for p in g.level["pickups"] if p.xp_key.startswith("document:"))
            self.assertTrue(g.collect_resource(p.xp_key,p.kind,1,p.rect.x,p.rect.y))
            self.assertEqual(g.state,"DOCUMENT")
            from document_view import draw
            draw(g.screen,g.document_queue[0]);g.close_document()
            self.assertEqual(g.state,"PLAY")
            self.assertFalse(g.collect_resource(p.xp_key,p.kind,1,p.rect.x,p.rect.y))
            self.assertEqual(g.state,"PLAY")
            g.campaign.journal.accept(1)
            r=next(r for r in entries(g.campaign) if r.kind=="local")
            g.campaign.tracked_entry=r.identity;g.campaign.tracked_stage=1
            self.assertEqual(restore(snapshot(g.campaign,"happidoh"))[0].tracked_entry,r.identity)
            g.draw_play()
        finally:pygame.quit()
