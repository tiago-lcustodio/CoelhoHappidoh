"""Crônica, migração e desfecho retomável."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame
from campaign import Campaign
from journey import totals
from savegame import snapshot, restore, encode, SaveStore
from main import Game
from story import INTRO, FORM
from test_savegame import populated, TestSounds


def finished_campaign():
    c = Campaign(seed=786)
    c.story.finish(INTRO)
    for stage in (1,2,4,5,6,7,9,10,11,12,14,15,16,17,19,20,21,22,23,24,25,26,27,28,29,30):
        c.complete(c.node_for_stage(stage),stage*100)
        scene=c.story.clear_scene(stage)
        if scene and stage!=30:c.story.finish(scene)
        if stage==4:c.story.finish(FORM)
    return c


class JourneyTests(unittest.TestCase):
    def test_legacy_and_roundtrip(self):
        c=populated()
        c.progress.award("forty",1,"enemy:1",20)
        c.inventory.collect(1,"tunnel:0","coin",8)
        data=snapshot(c,"form",True,True)
        data.pop("journey");data["schema"]=1
        data["journal"]["facts"]={k:v for k,v in data["journal"]["facts"].items() if int(k)<=20}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"campaign.json"
            path.write_bytes(encode(data))
            store=SaveStore(path)
            (loaded,hero,low,muted),_=store.load()
            self.assertEqual(totals(loaded),totals(c))
            self.assertEqual(totals(loaded)["enemies"],1)
            self.assertEqual(totals(loaded)["galleries"],1)
            self.assertTrue(loaded.journey.legacy)
            self.assertEqual(loaded.journey.elapsed,"00:00:00")
            loaded.journey.ticks=3601;loaded.journey.attempts=3;loaded.journey.defeats=1
            self.assertEqual(loaded.journey.elapsed,"00:01:00")
            new=snapshot(loaded,hero,low,muted)
            store.write(new)
            self.assertEqual(store.backup.read_bytes(),encode(data))
            self.assertEqual(snapshot(*restore(new)),new)

    def test_invalid_journey(self):
        for key,value in (("ticks",-1),("attempts",True),("defeats",1),("legacy",1),("acknowledged",True)):
            data=snapshot(Campaign(),"happidoh")
            data["journey"][key]=value
            with self.assertRaises(ValueError):restore(data)

    def test_optional_routes(self):
        c=finished_campaign()
        self.assertTrue(c.finished)
        self.assertEqual(totals(c)["stages"],26)
        self.assertEqual(totals(c)["fortresses"],6)
        for stage in (3,8,13,18):
            c.complete(c.node_for_stage(stage),100)
        self.assertEqual(totals(c)["stages"],30)


class JourneyIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"campaign.json"

    def tearDown(self):
        pygame.quit()
        self.tmp.cleanup()

    def game(self):
        with patch("main.SoundManager",return_value=TestSounds()):
            g=Game(save_path=self.path)
        pygame.event.clear()
        return g

    def key(self,g,key):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=key,mod=0))
        g.handle_events()

    def test_pending_ending_and_summary_survive_reload(self):
        c=finished_campaign()
        SaveStore(self.path).write(snapshot(c,"form"))
        g=self.game();g.continue_campaign()
        self.assertEqual(g.dialogue.id,"finale")
        while g.state=="DIALOGUE":g.advance_dialogue()
        self.assertEqual(g.state,"SUMMARY")
        self.assertFalse(g.campaign.journey.acknowledged)
        g=self.game();g.continue_campaign()
        self.assertEqual(g.state,"SUMMARY")
        g.journey_view.draw(g.screen,g.campaign)
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=g.journey_view.back.center))
        g.handle_events()
        self.assertTrue(g.campaign.journey.acknowledged)
        self.assertEqual(g.state,"MAP")
        g=self.game();g.continue_campaign()
        self.assertEqual(g.state,"MAP")
        self.key(g,pygame.K_c)
        self.assertEqual(g.state,"SUMMARY")
        self.key(g,pygame.K_ESCAPE)
        g.campaign.focus=g.campaign.node_for_stage(3)
        self.assertTrue(g.enter_map_node())
        self.assertEqual(g.state,"SELECT")
        g.start_stage()
        self.assertEqual(g.state,"PLAY")

    def test_active_time_and_defeat(self):
        g=self.game();g.start_stage()
        self.assertEqual(g.campaign.journey.attempts,1)
        g.update(1/60)
        self.assertEqual(g.campaign.journey.ticks,1)
        g.state="PAUSE";g.update(1/60)
        self.assertEqual(g.campaign.journey.ticks,1)
        g.state="PLAY";g.player.hp=0;g.update(1/60)
        self.assertEqual(g.state,"GAME_OVER")
        self.assertEqual(g.campaign.journey.defeats,1)
        g.update(1/60)
        self.assertEqual(g.campaign.journey.defeats,1)
        self.assertEqual(g.campaign.journey.ticks,2)
        self.assertEqual(self.game().campaign.journey.defeats,1)
