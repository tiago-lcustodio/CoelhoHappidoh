"""Partituras, transições adaptativas, memória e integração de estados."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import array
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import pygame
from audio import SoundManager
from music import TRACKS, MOTIFS, stems, motif, clear_render_cache
from music_context import context, BOSS_TRACKS
from constants import STAGE_INFO


class MusicTests(unittest.TestCase):
    def test_stems_equal_duration_deterministic_and_safe(self):
        for key in ("deep_forest","ships","secret","battle_tip"):
            channels=stems(key,8000)
            self.assertEqual(len(channels),3)
            self.assertEqual(len(set(map(len,channels))),1)
            self.assertEqual(channels,stems(key,8000))
            for data in channels:
                samples=array.array("h",data)
                self.assertEqual(samples[0],0)
                self.assertEqual(samples[-1],0)
                self.assertGreater(max(map(abs,samples)),500)
                self.assertLess(max(map(abs,samples)),32767)
        self.assertEqual(set(BOSS_TRACKS.values()) & set(TRACKS),set(BOSS_TRACKS.values()))
        self.assertEqual(len(set(motif(k,8000) for k in MOTIFS)),len(MOTIFS))
        clear_render_cache()

    def test_mixer_crossfade_no_render_in_updates(self):
        pygame.mixer.quit()
        pygame.mixer.init(frequency=8000,size=-16,channels=1,buffer=256)
        try:
            m=SoundManager()
            m.prepare_common_music()
            m.prepare_music("battle")
            m.update_music("hub",False,0.,.8)
            bank=m.active_bank; sounds=[ch.get_sound() for ch in m.music_banks[bank]]
            low=m.music_banks[bank][2].get_volume()
            with patch("audio.stems",side_effect=AssertionError("render during update")):
                for _ in range(180):m.update_music("hub",False,1.,1/60)
                self.assertEqual(sounds,[ch.get_sound() for ch in m.music_banks[bank]])
                self.assertGreater(m.music_banks[bank][2].get_volume(),low+.1)
                m.update_music("battle",False,1.,.2)
                self.assertEqual(m.music_key,"battle")
                self.assertTrue(all(ch.get_busy() for ch in m.music_banks[bank]))
                m.update_music("battle",False,1.,.8)
                self.assertTrue(all(not ch.get_busy() for ch in m.music_banks[bank]))
                m.update_music("deep_forest",False,0.,.1)
                self.assertEqual(m.music_key,"battle")
                m.play_motif("forty")
                self.assertTrue(m.cue_channel.get_busy())
                m.toggle_mute()
                self.assertFalse(m.cue_channel.get_busy())
                self.assertTrue(all(ch.get_volume()==0 for b in m.music_banks for ch in b))
            for k in ("ending","deep_forest","meadow","ships"):m.prepare_music(k)
            self.assertLessEqual(len(m.music_tracks),m.music_cache_limit)
            self.assertTrue(m.pinned_music<=set(m.music_tracks))
        finally:pygame.mixer.quit()

    def test_context_normal_boss_and_special_states(self):
        idx=next(i for i,s in enumerate(STAGE_INFO) if s["id"]==10)
        enemy=SimpleNamespace(kind="nogard_boss",hp=100,rect=pygame.Rect(0,0,50,70),ai_state="windup")
        player=SimpleNamespace(rect=pygame.Rect(0,0,40,70))
        g=SimpleNamespace(state="PLAY",stage_idx=idx,level={"enemies":[enemy]},
            room_return=None,music_boss=False,player=player,dialogue=None)
        self.assertEqual(context(g,1/60),("battle_coast",False,1.))
        enemy.rect.centerx=player.rect.centerx+900
        self.assertEqual(context(g,1/60)[0],"battle_coast")
        enemy.rect.centerx=player.rect.centerx+1200
        self.assertEqual(context(g,1/60)[0],STAGE_INFO[idx]["theme"])
        enemy.kind="nogard_lancer";enemy.rect.centerx=player.rect.centerx+100
        self.assertGreater(context(g,1/60)[2],.25)
        g.room_return=object()
        self.assertEqual(context(g,1/60)[0],"secret")
        g.state="SETTLEMENT"
        self.assertEqual(context(g,1/60)[0],"village")
        g.state="DIALOGUE";g.dialogue=SimpleNamespace(id="ending")
        self.assertEqual(context(g,1/60)[0],"ending")
