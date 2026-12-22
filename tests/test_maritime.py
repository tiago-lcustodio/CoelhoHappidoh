"""Regressões da expansão marítima e migração da campanha da v0.40."""
import unittest
import pygame
from campaign import Campaign
from stage_catalog import MARITIME_STAGES
from main import Game
from levels import build_level
from quests import QUESTS
from savegame import snapshot,restore
from story import INTRO,FORM
from music_context import STAGE_TRACKS,BOSS_TRACKS
from music import TRACKS

class MaritimeTests(unittest.TestCase):
    def test_original_save_after_first_arc(self):
        c=Campaign(seed=786)
        c.story.finish(INTRO)
        for stage in (1,2,4,5,6,7,9,10,11,12,14,15,16,17,19,20):
            c.complete(c.node_for_stage(stage),stage*100)
            scene=c.story.clear_scene(stage)
            if scene:c.story.finish(scene)
            if stage==4:c.story.finish(FORM)
        c.focus="forte_ponta"
        c.inventory.collect(20,"clear","coin",20)
        d=snapshot(c,"forty")
        d["schema"]=4
        d["journey"]["acknowledged"]=True
        for stage in range(21,31):del d["journal"]["facts"][str(stage)]
        n,hero,*_=restore(d)
        self.assertEqual(hero,"forty")
        self.assertEqual(n.records,c.records)
        self.assertEqual(n.inventory.coins,c.inventory.coins)
        self.assertEqual(n.focus,"partida")
        self.assertFalse(n.finished)
        self.assertFalse(n.journey.acknowledged)
        self.assertTrue(n.available("partida"))
        self.assertFalse(n.available("estreito"))
        self.assertEqual(n.story.seen,c.story.seen)
        self.assertTrue(all(not n.journal.facts[s] for s in range(21,26)))
        self.assertEqual(snapshot(*restore(snapshot(n,hero))),snapshot(n,hero))

    def test_maritime_geometry_and_units_deterministic(self):
        for stage in MARITIME_STAGES:
            for seed in range(12):
                level=build_level(stage,seed)
                self.assertTrue(level["maritime"])
                self.assertFalse(level["transition_steps"])
                self.assertEqual(level["segments"],build_level(stage,seed)["segments"])
                self.assertTrue(all(510<=r.top<=590 for r in level["ground"]))
                self.assertTrue(all(abs(b.top-a.top)<=76 for a,b in zip(level["ground"],level["ground"][1:])))
                self.assertTrue(any(e.kind=="nogard_boarder" for e in level["enemies"]))
                self.assertTrue(any(e.kind=="nogard_mariner" for e in level["enemies"]))
                self.assertFalse(any(e.kind=="nogard_cavalry" for e in level["enemies"]))
                self.assertEqual(len([p for p in level["pickups"] if p.kind=="record"]),2)

    def test_campaign_content(self):
        self.assertEqual(len(QUESTS),30)
        self.assertTrue(all(key in TRACKS for key in (*STAGE_TRACKS.values(),*BOSS_TRACKS.values())))
        self.assertTrue(all(len(QUESTS[s].records)==2 for s in range(21,26)))

if __name__=="__main__":unittest.main()
