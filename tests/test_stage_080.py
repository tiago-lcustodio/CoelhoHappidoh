"""Identidades regionais, artilharia, estaturas e migração 0.70 → 0.80."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
import pygame
from stage_identity import IDENTITIES
from stage_catalog import STAGES,difficulty
from stage_layout import make_layout
from levels import build_level
from campaign import Campaign
from savegame import snapshot,restore
from entities import Player
from exploration import position
from journal_entries import entries
from siege import Battery
from music_context import STAGE_TRACKS
from music import TRACKS
from main import Game
from test_regressions import SilentSounds,unlock_test_party

class Stage080(unittest.TestCase):
    def test_3000_plants_and_classic_save(self):
        self.assertEqual(len({x.widths for x in IDENTITIES}),30)
        for stage in STAGES:
            for seed in range(100):
                a=make_layout(stage.id,stage.theme,seed)
                self.assertGreater(a[-1].width,920)
                self.assertEqual(a,make_layout(stage.id,stage.theme,seed))
                self.assertTrue(all(0<b.x-a0.right<=116 for a0,b in zip(a,a[1:])))
            self.assertNotEqual(make_layout(stage.id,stage.theme,786),make_layout(stage.id,stage.theme,786,classic=True))
        c=Campaign(seed=786);c.inventory.mark(1,"pickup:0");c.journal.accepted.add(2)
        old=snapshot(c,"happidoh");old.pop("classic_stages")
        n=restore(old)[0]
        self.assertEqual(n.classic_stages,{1,2})
        self.assertEqual(snapshot(n,"happidoh")["classic_stages"],[1,2])
        self.assertFalse(Campaign().classic_stages)
        self.assertGreater(difficulty(30)["hp"],3)
    def test_distribution_and_clearances(self):
        for seed in (0,42,786,12345):
            for sid in range(1,31):
                l=build_level(sid,seed)
                for e in l["enemies"]:
                    if e.visual_height is not None:
                        from enemy_design import NOGARD_MIN_HEIGHT,NOGARD_MAX_HEIGHT,PROFILES
                        self.assertTrue(NOGARD_MIN_HEIGHT<=e.visual_height<=NOGARD_MAX_HEIGHT)
                        # A expansão da hitbox não cria interseção que não
                        # existia na caixa original de combate.
                        original=e.rect.copy()
                        original.height=PROFILES[e.kind].height
                        original.bottom=e.rect.bottom
                        self.assertFalse(any(e.rect.colliderect(r) and not original.colliderect(r)
                                             for r in l["platforms"]),(sid,seed,e.kind))
                self.assertTrue(any(p.xp_key.startswith("document:") for p in l["pickups"]),(sid,seed))
                for p in l["pickups"]:
                    if p.xp_key.startswith("document:"):
                        self.assertFalse(any(p.rect.colliderect(r) for r in l["platforms"]))
                if sid in (22,23,25,28,30):
                    self.assertTrue(l["batteries"],(sid,seed))
                if sid>=26:
                    self.assertTrue(any(e.veteran for e in l["enemies"]),(sid,seed))
                if sid in (5,10,15,20,25,28,30):
                    self.assertTrue(l["interior_zones"],(sid,seed))
        self.assertTrue(all(x in TRACKS for x in STAGE_TRACKS.values()))
    def test_battery_warning_and_nonhoming(self):
        p=Player("happidoh",200,400);position(p,250,550)
        for naval in (False,True):
            b=Battery(250,550,naval,24);shots=[]
            b.update(p,1.3,shots,SilentSounds())
            self.assertEqual(b.phase,"warning");self.assertFalse(shots)
            target=b.target;position(p,390,550)
            b.update(p,1.2,shots,SilentSounds())
            self.assertEqual(len(shots),1)
            self.assertEqual(shots[0].pos_x,b.x-(90 if naval else 130))
            self.assertLess(abs(shots[0].vy),8.1)
            self.assertFalse(shots[0].from_player)
            p.safe_camp=True;b.update(p,4.,shots,SilentSounds())
            self.assertEqual(b.phase,"idle");self.assertEqual(len(shots),1);p.safe_camp=False
    def test_document_and_render(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            unlock_test_party(g);g.campaign.seed=786;g.stage_idx=29;g.start_stage()
            p=next(p for p in g.level["pickups"] if p.xp_key.startswith("document:"))
            self.assertFalse(any(e.title.startswith(("Livro •","Carta •","Pergaminho •")) for e in entries(g.campaign)))
            g.collect_resource(p.xp_key,p.kind,1,p.rect.x,p.rect.y)
            self.assertTrue(any(e.title.startswith(("Livro •","Carta •","Pergaminho •")) for e in entries(g.campaign)))
            self.assertFalse(g.collect_resource(p.xp_key,p.kind,1,p.rect.x,p.rect.y))
            e=next(e for e in g.level["enemies"] if e.stature>1)
            position(g.player,e.rect.centerx,e.rect.bottom);g.cam_x=e.rect.centerx-450;g.cam_y=e.rect.bottom-550
            g.draw_play()
            b=g.level["batteries"][0];position(g.player,b.x,b.y);g.cam_x=b.x-450;g.cam_y=b.y-550
            b.update(g.player,1.3,[],SilentSounds());g.draw_play()
        finally:pygame.quit()
