"""Arsenal encontrado em superfícies reais e evolução persistente de classe."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from collections import Counter,defaultdict
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import unittest
import pygame
from constants import CHAR_ORDER
from hero_gear import GEAR,FIELD_GEAR,owned
from levels import build_level
from entities import Player
from exploration import position
from campaign import Campaign
from savegame import snapshot,restore
from main import Game
from assets import AssetManager
from test_regressions import SilentSounds
from bow_motion import RELEASE

class HeroGearTests(unittest.TestCase):
    def test_distribution_and_curve(self):
        self.assertEqual(Counter(g.hero for g in GEAR),dict.fromkeys(CHAR_ORDER,7))
        self.assertEqual(len({g.id for g in GEAR}),21)
        for seed in range(12):
            for sid in range(1,31):
                level=build_level(sid,seed)
                self.assertEqual([c.gear for c in level["gear_caches"]],[g for g in FIELD_GEAR if g.stage==sid])
                for cache in level["gear_caches"]:
                    body=pygame.Rect(cache.x-20,cache.feet-80,40,80)
                    self.assertFalse(any(body.colliderect(r) for r in level["platforms"]))
                    self.assertTrue(any(body.move(0,1).colliderect(r) for r in level["platforms"]))
                if sid<=2:
                    self.assertFalse(level["caverns"])
                    self.assertNotIn("altitude_routes",level)
                if sid==1:self.assertNotIn("sky_route",level)
                if sid<5:self.assertFalse(level["springs"])
                if sid==10:self.assertGreaterEqual(level["vertical_span"],level["width"]/3)

    def test_collect_bow_in_game_and_keep_dagger(self):
        with TemporaryDirectory() as tmp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(tmp)/"save.json")
            try:
                g.campaign.seed=786;g.stage_idx=3;g.start_stage()
                c=g.level["gear_caches"][0];p=g.player
                position(p,c.x,c.feet);p.on_ground=True
                self.assertTrue(g.interact_exploration())
                self.assertEqual(p.cfg["primary_style"],"bow")
                self.assertTrue(g.campaign.inventory.claimed(4,c.gear.event))
                xp=g.campaign.progress.xp("happidoh")
                self.assertTrue(g.interact_exploration())
                self.assertEqual(xp,g.campaign.progress.xp("happidoh"))
                shots=[];self.assertTrue(p.try_attack(shots,SilentSounds()))
                self.assertFalse(shots)
                for _ in range(RELEASE):p.update(1/60,defaultdict(bool),(False,)*3,g.level["platforms"],[],[],0,SilentSounds(),shots)
                self.assertEqual(shots[0].visual_style,"arrow")
                p.attack_timer=0;p.attack_active=0
                shots.clear();self.assertTrue(p.try_secondary(shots,SilentSounds()))
                self.assertFalse(shots);self.assertFalse(p.attack_ranged())
                p.update(1/60,defaultdict(bool),(False,)*3,g.level["platforms"],[],[],0,SilentSounds(),shots)
                self.assertIsNotNone(p.melee_hitbox)
                g.draw_play()
                c2=restore(snapshot(g.campaign,"happidoh"))[0]
                self.assertEqual(c2.inventory.loadout("happidoh")["primary_style"],"bow")
                g.start_stage()
                self.assertEqual(g.player.cfg["primary_style"],"bow")
            finally:pygame.quit()

    def test_class_effects_and_art(self):
        inv=Campaign().inventory
        for gear in GEAR:inv.mark(gear.stage,gear.event)
        asset=AssetManager()
        for hero in CHAR_ORDER:
            self.assertEqual(len(owned(inv,hero)),7)
            base=Player(hero,0,0)
            p=Player(hero,0,0,bonuses=inv.stat_bonuses(hero),loadout=inv.loadout(hero))
            self.assertGreater(p.cfg["attack_dmg"],base.cfg["attack_dmg"])
            p.apply_level(2)
            shots=[];self.assertTrue(p.try_attack(shots,SilentSounds()))
            if hero=="forty":
                self.assertFalse(shots);self.assertGreater(p.cfg["attack_range"],base.cfg["attack_range"])
                self.assertGreater(p.cfg["guard_bonus"],base.cfg["guard_bonus"])
            else:
                if hero=="happidoh":
                    for _ in range(RELEASE):p.update(1/60,defaultdict(bool),(False,)*3,[],[],[],0,SilentSounds(),shots)
                self.assertEqual(shots[0].visual_style,"arrow" if hero=="happidoh" else "orb")
            p.attack_timer=0;p.attack_active=0;shots.clear()
            self.assertTrue(p.try_secondary(shots,SilentSounds()))
            if hero=="form":
                self.assertEqual(shots[0].visual_style,"fireball")
                self.assertTrue(shots[0].piercing);self.assertEqual(shots[0].hits_left,2)
            else:self.assertFalse(shots)
            style=p.cfg["primary_style"]
            new=asset.armed_hero(hero,1,"idle",0,0,style)
            old=asset.hero(hero)
            self.assertEqual(new.get_size(),old.get_size())
            self.assertNotEqual(pygame.image.tobytes(new,"RGBA"),pygame.image.tobytes(old,"RGBA"))
