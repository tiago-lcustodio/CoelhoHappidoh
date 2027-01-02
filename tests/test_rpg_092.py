"""Curva de progressão, preparação e incentivo de revisita com saves antigos."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from campaign import Campaign
from constants import HERO_ORDER,CHARACTERS
from progression import *
from savegame import snapshot,restore
from stage_catalog import recommended_level,readiness,difficulty
from main import Game
from test_regressions import SilentSounds
from balance_report import route_report

class RPG092(unittest.TestCase):
    def test_attributes_are_monotone_and_classes_preserved(self):
        for hero in HERO_ORDER:
            self.assertEqual(hero_stats(hero),CHARACTERS[hero])
            previous=attributes(hero)
            for lv in range(2,MAX_LEVEL+1):
                current=attributes(hero,lv)
                self.assertTrue(all(current[k]>=previous[k] for k in current))
                prev=hero_stats(hero,lv-1);now=hero_stats(hero,lv)
                self.assertTrue(all(now[k]>=prev[k] for k in ("hp","attack_dmg","stamina","defense","regen")))
                self.assertTrue(all(now[k]==prev[k] for k in ("speed","jump","max_jumps","attack_cd")))
                self.assertEqual(next_gains(hero,lv-1)["hp"],now["hp"]-prev["hp"])
                previous=current
        self.assertGreater(hero_stats("forty",20)["hp"],hero_stats("happidoh",20)["hp"])
        self.assertGreater(hero_stats("liana",20)["attack_dmg"],hero_stats("happidoh",20)["attack_dmg"])

    def test_old_save_migration_no_level_loss_and_no_double_conversion(self):
        c=Campaign();h="happidoh"
        for level in range(1,MAX_LEVEL+1):
            old=LEGACY_THRESHOLDS[level-1]
            if level<MAX_LEVEL:old+=(LEGACY_THRESHOLDS[level]-old)//2
            c.progress._xp[h]=old
            d=snapshot(c,h);d["progress"].pop("xp_curve")
            new=restore(d)[0]
            self.assertEqual(new.progress.level(h),level)
            again=restore(snapshot(new,h))[0]
            self.assertEqual(again.progress.xp(h),new.progress.xp(h))
        bad=snapshot(c,h);bad["progress"]["xp_curve"]=99
        with self.assertRaises(ValueError):restore(bad)
        self.assertEqual(legacy_xp_to_current(LEGACY_THRESHOLDS[-1]),THRESHOLDS[-1])

    def test_recommended_vs_route_estimate(self):
        rows=list(route_report((786,123,456)))
        self.assertEqual(len(rows),30)
        self.assertEqual(rows[0]["recommended"],1)
        self.assertLess(rows[10]["explore"],MAX_LEVEL)
        self.assertLess(rows[-1]["rush"],rows[-1]["recommended"])
        self.assertGreaterEqual(rows[-1]["standard"],rows[-1]["recommended"]-2)
        self.assertEqual(rows[-1]["explore"],MAX_LEVEL)
        for i,row in enumerate(rows):
            self.assertEqual(difficulty(i+1)["level"],row["recommended"])
            self.assertTrue(all(1<=n<=20 for n in row["hits"].values()))
        self.assertEqual(readiness(30,16),"Desafio elevado")

    def test_training_only_on_full_replay_one_award_and_save(self):
        with TemporaryDirectory() as td,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(td)/"save.json")
            try:
                h="happidoh";p=g.campaign.progress
                g.start_stage()
                self.assertFalse(g.training_full);self.assertEqual(g.award_training(),0)
                g.campaign.complete(g.campaign.start,100)
                p.award(h,1,"clear",100)
                g.revisit_middle=True;g.start_stage()
                self.assertFalse(g.training_full);self.assertEqual(g.award_training(),0)
                g.start_stage()
                self.assertTrue(g.training_full)
                self.assertEqual(g.award_training(),0)
                for i in range(training_target(1)):
                    en=SimpleNamespace(kind="wolf",xp_key=f"enemy:{i}")
                    g.record_training_kill(en);g.record_training_kill(en)
                self.assertEqual(len(g.training_kills[h]),training_target(1))
                oldxp=p.xp(h);ore=g.campaign.inventory.goods["ore"]
                self.assertGreater(g.award_training(),0)
                self.assertGreater(p.xp(h),oldxp)
                self.assertEqual(g.campaign.inventory.goods["ore"],ore+1)
                self.assertEqual(g.award_training(),0)
                loaded=restore(snapshot(g.campaign,h))[0]
                self.assertFalse(loaded.progress.training_available(h,1))
                g.campaign.focus=g.campaign.start
                g.map_view.draw(g.screen,g.campaign,None,h)
                g.open_loadout();g.draw_loadout()
            finally:pygame.quit()
