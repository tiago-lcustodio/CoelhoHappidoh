"""Persistência ponta a ponta e recuperação de arquivos inválidos."""
import json
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pygame
from campaign import Campaign
from savegame import SaveStore,snapshot,restore,encode
from constants import CHAR_ORDER
from progression import THRESHOLDS
from stage_catalog import difficulty
from story import INTRO,ROUTES,forty_scene,FORM
from main import Game
from test_regressions import SilentSounds


def populated():
    c=Campaign(seed=2**64-1)
    c.story.finish(INTRO)
    c.complete("aurenval",800);c.story.finish(ROUTES)
    c.complete("clareiras",700);c.story.finish(forty_scene(2))
    c.complete("depositos",600);c.story.finish(FORM)
    c.focus="forte_aurenval"
    c.progress.award("happidoh",1,"enemy:1",480)
    c.progress.award("forty",2,"clear",100)
    c.inventory.collect(1,"pickup:9","coin",150)
    c.inventory.collect(1,"pickup:7","scroll")
    c.inventory.buy("armor","happidoh",c.story.party)
    c.inventory.collect(1,"pickup:3","tonic")
    c.journal.accept(1);c.journal.observe(1,"gallery");c.journal.observe(1,"record:0")
    c.journal.finish(1)
    return c


class SaveTests(unittest.TestCase):
    def test_roundtrip_and_no_duplicate_rewards(self):
        c=populated();data=snapshot(c,"forty",True,True)
        with tempfile.TemporaryDirectory() as tmp:
            store=SaveStore(Path(tmp)/"campaign.json")
            self.assertTrue(store.write(data))
            self.assertFalse(store.write(data))
            restored,msg=SaveStore(store.path).load()
            loaded,hero,low,muted=restored
            self.assertEqual(encode(data),encode(snapshot(loaded,hero,low,muted)))
            self.assertEqual(loaded.seed_for_stage(19),c.seed_for_stage(19))
            self.assertEqual(loaded.progress.award("happidoh",1,"enemy:1",500).amount,0)
            self.assertEqual(loaded.inventory.collect(1,"pickup:9","coin",150),0)
            self.assertFalse(loaded.journal.finish(1))
            self.assertEqual(loaded.total_score,2100)
            self.assertTrue(loaded.available("forte_aurenval"))
            self.assertFalse(loaded.available("forte_ponta"))

    def test_v3_layout_migration_keeps_claimed_stage_geometry(self):
        from levels import build_level
        c=populated()
        c.inventory.collect(5,"pickup:0","coin",1)
        data=snapshot(c,"forty")
        data["schema"]=3
        data["journal"]["facts"]={k:v for k,v in data["journal"]["facts"].items() if int(k)<=20}
        del data["legacy_stages"]
        loaded=restore(data)[0]
        self.assertEqual(loaded.legacy_stages,{1,2,4,5})
        self.assertEqual(build_level(1,c.seed_for_stage(1),legacy=True)["width"],10400)
        modern=build_level(6,c.seed_for_stage(6))
        self.assertLess(modern["width"],15600)
        self.assertEqual(modern["ground"][-1].width,1120)
        self.assertEqual(restore(snapshot(loaded,"forty"))[0].legacy_stages,loaded.legacy_stages)

    def test_complete_campaign_roundtrip_all_routes(self):
        c=Campaign(seed=786)
        c.story.finish(INTRO)
        for stage in range(1,31):
            c.complete(c.node_for_stage(stage),stage*100)
            scene=c.story.clear_scene(stage)
            if scene:c.story.finish(scene)
            if stage==4:c.story.finish(FORM)
        c.focus=c.goal
        result=restore(json.loads(encode(snapshot(c,"form"))))[0]
        self.assertTrue(result.finished)
        self.assertEqual(len(result.completed),30)
        self.assertEqual(result.total_score,46500)
        self.assertIn("ending",result.story.seen)
        self.assertEqual(result.focus,c.goal)

    def test_backup_corruption_and_explicit_reset(self):
        c=populated()
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"campaign.json";store=SaveStore(path)
            store.write(snapshot(c,"form"))
            old=c.inventory.coins
            c.inventory.coins+=30
            store.write(snapshot(c,"form"))
            path.write_text("{truncado",encoding="utf-8")
            recovered=SaveStore(path);result,msg=recovered.load()
            self.assertIn("segurança",msg)
            self.assertEqual(result[0].inventory.coins,old)
            recovered.write(snapshot(result[0],"form"))
            self.assertEqual(SaveStore(path).load()[0][0].inventory.coins,old)
            path.write_text('{"schema":999}',encoding="utf-8")
            recovered.backup.write_text("bad",encoding="utf-8")
            blocked=SaveStore(path);self.assertIsNone(blocked.load()[0]);self.assertTrue(blocked.blocked)
            with self.assertRaises(ValueError):blocked.write(snapshot(Campaign(),"happidoh"))
            self.assertEqual(path.read_text(),'{"schema":999}')
            blocked.write(snapshot(Campaign(seed=786),"happidoh"),replace=True)
            self.assertEqual(SaveStore(path).load()[0][0].seed,786)

    def test_failed_replace_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=SaveStore(Path(tmp)/"campaign.json")
            c=populated();store.write(snapshot(c,"happidoh"))
            old=store.path.read_bytes()
            c.inventory.coins+=1
            with patch("savegame.os.replace",side_effect=OSError("disco indisponível")):
                with self.assertRaises(OSError):store.write(snapshot(c,"happidoh"))
            self.assertEqual(store.path.read_bytes(),old)
            self.assertFalse(list(Path(tmp).glob("*.tmp")))

    def test_reject_inconsistent_records_party_and_claims(self):
        mutations=(lambda d:d["records"].update({"forte_ponta":900}),
                   lambda d:d["story"].update({"party":["happidoh"]}),
                   lambda d:d["inventory"].update({"coins":-1}),
                   lambda d:d["progress"]["claimed"]["happidoh"].append([1,"enemy:1"]),
                   lambda d:d["journal"]["facts"].update({"1":[]}))
        for change in mutations:
            d=json.loads(encode(snapshot(populated(),"form")));change(d)
            with self.assertRaises(ValueError):restore(d)

    def test_catchup_and_monotonic_difficulty(self):
        c=Campaign()
        c.progress.award("happidoh",1,"clear",THRESHOLDS[10])
        c.progress.catch_up(("happidoh","forty"))
        self.assertEqual(c.progress.level("forty"),8)
        self.assertEqual(c.progress.level("form"),1)
        self.assertEqual(c.progress.level("happidoh"),11)
        xp=c.progress.xp("forty")
        c.progress.catch_up(("happidoh","forty"))
        self.assertEqual(c.progress.xp("forty"),xp)
        previous=difficulty(1)
        for stage in range(2,31):
            current=difficulty(stage)
            for key in ("hp","spd","dmg"):self.assertGreater(current[key],previous[key])
            self.assertLessEqual(current["windup"],previous["windup"])
            previous=current
        self.assertGreater(difficulty(20)["hp"],2.0)
        self.assertLess(difficulty(20)["hp"],2.3)
        self.assertGreater(difficulty(30)["hp"],3.0)
        self.assertEqual(difficulty(5)["hp"],1.18)


class TestSounds(SilentSounds):
    def __init__(self):self.muted=False
    def toggle_mute(self):self.muted=not self.muted


class SaveGameIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"campaign.json"

    def tearDown(self):
        pygame.quit();self.tmp.cleanup()

    def make(self):
        with patch("main.SoundManager",return_value=TestSounds()):
            return Game(save_path=self.path)

    def key(self,g,key):
        pygame.event.clear()
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=key,mod=0))
        g.handle_events()

    def test_close_after_victory_before_recruitment_and_resume(self):
        g=self.make()
        g.campaign.story.finish(INTRO)
        g.campaign.complete("aurenval",500)
        g.campaign.story.finish(ROUTES)
        g.campaign.focus="clareiras";g.stage_idx=1;g.start_stage()
        g.begin_stage_clear()
        self.assertEqual(g.state,"CELEBRATE")
        self.assertTrue(self.path.exists())
        del g
        g=self.make();self.assertEqual(g.total_score,1000)
        self.key(g,pygame.K_RETURN)
        self.assertEqual(g.state,"DIALOGUE")
        self.assertEqual(g.dialogue.id,"forty")
        while g.state=="DIALOGUE":self.key(g,pygame.K_RETURN)
        self.assertIn("forty",g.campaign.story.party)
        self.key(g,pygame.K_F2);self.assertTrue(g.low_effects)
        self.key(g,pygame.K_m);self.key(g,pygame.K_F5)
        g=self.make()
        self.assertTrue(g.low_effects);self.assertTrue(g.sounds.muted)
        self.key(g,pygame.K_RETURN);self.assertEqual(g.state,"MAP")
        self.assertEqual(g.campaign.focus,"depositos")
        self.key(g,pygame.K_ESCAPE);self.key(g,pygame.K_n)
        self.assertEqual(g.state,"CONFIRM_NEW")
        self.key(g,pygame.K_ESCAPE);self.assertEqual(g.state,"TITLE")
        self.assertEqual(g.total_score,1000)
        self.key(g,pygame.K_n);self.key(g,pygame.K_RETURN)
        self.assertEqual(g.state,"MAP");self.assertEqual(g.total_score,0)
        self.assertEqual(self.make().total_score,0)

    def test_midstage_resume_from_map_and_preserve_rewards(self):
        g=self.make();g.campaign.story.finish(INTRO);g.start_stage()
        seed=g.level["seed"]
        item=next(pk for pk in g.level["pickups"] if pk.kind=="coin")
        g.campaign.inventory.collect(1,item.xp_key,"coin",12)
        g.campaign.progress.award("happidoh",1,"enemy:0",80)
        g.save_campaign()
        g=self.make();self.key(g,pygame.K_RETURN)
        self.assertEqual(g.state,"MAP")
        g.start_stage();self.assertEqual(g.level["seed"],seed)
        self.assertTrue(next(pk for pk in g.level["pickups"] if pk.xp_key==item.xp_key).collected)
        self.assertEqual(g.award_xp("enemy:0",80).amount,0)
        g.low_effects=True;g.fade_alpha=0;g.draw_play()
