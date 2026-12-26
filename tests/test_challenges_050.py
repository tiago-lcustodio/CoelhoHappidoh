import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import defaultdict
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import pygame
from constants import CHAR_ORDER,STAGE_INFO
from entities import Player
from exploration import position
from challenges import FieldEnemy,Terrain,TrialDeck,TimedDeck,damage,prepare,draw
from levels import build_level
from main import Game
from test_regressions import SilentSounds
from savegame import snapshot,restore

class ChallengesTests(unittest.TestCase):
    def test_progressive_generation_and_safe_pits(self):
        modes=set();kinds=set();pits=0
        for seed in (0,1,42,786):
            for sid in range(1,26):
                l=build_level(sid,seed)
                enemies=[e for e in l["enemies"] if isinstance(e,FieldEnemy)]
                if sid<=10 or sid in (22,23):
                    self.assertFalse(enemies or l["fatal_pits"] or l["terrain_challenges"] or l["trial_decks"])
                    continue
                # Só abismos reais recebem volumes fatais; alguns seeds
                # possuem plataformas posteriores que anulam o perigo.
                pits+=len(l["fatal_pits"])
                for pit in l["fatal_pits"]:
                    self.assertGreater(pit.h,0)
                    self.assertFalse(any(pit.colliderect(p) for p in l["platforms"]))
                    self.assertTrue(any(abs(v.x-pit.centerx)<2 for v in l["sky_vines"]))
                for m in l["trial_decks"]:modes.add(getattr(m,"mode","temporary"))
                kinds.update(t.kind for t in l["terrain_challenges"])
                for e in enemies:
                    self.assertFalse(any(e.rect.colliderect(p) for p in l["platforms"]))
                    self.assertTrue(e.xp_key.startswith("challenge:"))
                    if sid<14:self.assertEqual(e.kind,"cliff_bird")
                    if sid<17:self.assertNotEqual(e.kind,"camouflage_guard")
        self.assertGreater(pits,0)
        self.assertEqual(modes,{"slide","orbit","seesaw","temporary"})
        self.assertEqual(kinds,{"spikes","slippery","wind","fire","crusher","lava"})

    def test_all_heroes_damage_and_terrain(self):
        for hero in CHAR_ORDER:
            p=Player(hero,100,200);p.on_ground=True
            t=Terrain("spikes",p.rect.copy());level={"terrain_challenges":[t],"fatal_pits":[]}
            hp=p.hp
            self.assertTrue(damage(level,p,SilentSounds()))
            self.assertLess(p.hp,hp)
            p=Player(hero,100,200)
            level={"fatal_pits":[p.rect.copy()],"terrain_challenges":[]}
            self.assertTrue(damage(level,p,SilentSounds()));self.assertEqual(p.hp,0)
            p=Player(hero,100,200);t=Terrain("slippery",pygame.Rect(70,p.rect.bottom-7,190,7))
            prepare({"terrain_challenges":[t]},p,1/60)
            self.assertTrue(p.slippery)
            prepare({},p,1/60);self.assertFalse(p.slippery)

    def test_platform_cycles(self):
        m=TrialDeck(250,200,"orbit");home=m.rect.copy()
        for _ in range(60):m.update(1/60)
        self.assertNotEqual(m.rect,home)
        a,b=TrialDeck(100,200,"seesaw",1),TrialDeck(250,200,"seesaw",-1)
        p=Player("forty",0,0);p.riding_platform=a
        for _ in range(60):
            prepare({"trial_decks":[a,b]},p,1/60);a.update(1/60);b.update(1/60)
        self.assertGreater(a.rect.y,200);self.assertLess(b.rect.y,200)
        m=TimedDeck(100,200);m.update(2.8);self.assertEqual(m.state,"shake")
        m.update(.7);self.assertEqual(m.state,"gone");m.update(1.2);self.assertEqual(m.state,"idle")

    def test_enemies_telegraph_recover(self):
        p=Player("forty",230,0);position(p,230,550)
        for kind in ("cliff_bird","burrower","camouflage_guard"):
            e=FieldEnemy(kind,200,550,100,450,STAGE_INFO[18]["diff"])
            if kind!="cliff_bird":
                self.assertFalse(e.targetable);hp=e.hp;e.take_damage(25);self.assertEqual(e.hp,hp)
            for state in ("windup","attack","recover"):
                for _ in range(180):
                    e.update(1/60,p,[],SilentSounds())
                    if e.ai_state==state:break
                self.assertEqual(e.ai_state,state)
                self.assertEqual(e.deals_contact_damage,state=="attack")
                self.assertTrue(e.targetable)

    def test_game_draw_update_save(self):
        with TemporaryDirectory() as tmp,patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(save_path=Path(tmp)/"save.json")
            try:
                g.campaign.seed=786;g.stage_idx=18;g.start_stage()
                en=next(e for e in g.level["enemies"] if isinstance(e,FieldEnemy))
                position(g.player,en.rect.centerx,en.floor)
                g.cam_x=max(0,en.rect.centerx-400);g.cam_y=en.floor-550
                with patch("pygame.key.get_pressed",return_value=defaultdict(bool)):
                    for _ in range(12):g.update(1/60)
                g.draw_play()
                g.campaign.journal.observe(19,"defeat:cliff_bird")
                data=snapshot(g.campaign,"happidoh")
                self.assertIn("defeat:cliff_bird",restore(data)[0].journal.facts[19])
            finally:pygame.quit()
