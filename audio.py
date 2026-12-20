# -*- coding: utf-8 -*-
"""Síntese procedural de efeitos sonoros e chuva ambiente dinâmica (v7)."""

import math
import array
import random
import pygame
from music import pcm, TRACKS


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.rain_channel = None
        self.rain_sound = None
        self.music_channel = None
        self.ambient_channel = None
        self.ambient_sounds = {}
        self.ambient_key = None
        self.music_tracks = {}
        self.music_key = None
        self.music_volume = .45
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.rate,self.format,self.channels=pygame.mixer.get_init()
            if self.format != -16:
                return
            self.enabled = True
            # Reservar três canais para que golpes não roubem chuva ou música.
            pygame.mixer.set_num_channels(max(12,pygame.mixer.get_num_channels()))
            pygame.mixer.set_reserved(3)
            self.music_channel = pygame.mixer.Channel(0)
            self.rain_channel = pygame.mixer.Channel(1)
            self.ambient_channel = pygame.mixer.Channel(2)
            self._build_all()
        except Exception:
            self.enabled = False

    def _sound(self,data):
        # PCM mono interno, adaptar caso o mixer já esteja em estéreo.
        if self.channels != 1:
            mono=array.array("h");mono.frombytes(data)
            interleaved=array.array("h",(v for v in mono for _ in range(self.channels)))
            data=interleaved.tobytes()
        return pygame.mixer.Sound(buffer=data)

    def _make_wave(self, freq_start, freq_end, duration, vol=0.28, wave="square", noise=0.0):
        sr = self.rate
        n = int(sr * duration)
        buf = array.array("h")
        phase = 0.0
        for i in range(n):
            t = i / max(1, n - 1)
            freq = freq_start + (freq_end - freq_start) * t
            phase += 2.0 * math.pi * freq / sr
            if wave == "sine":
                s = math.sin(phase)
            elif wave == "triangle":
                s = 2.0 / math.pi * math.asin(math.sin(phase))
            else:
                s = 1.0 if math.sin(phase) >= 0 else -1.0
            if noise > 0:
                s = s * (1.0 - noise) + (random.uniform(-1, 1) * noise)
            env = (1.0 - t) ** 1.4
            sample = int(max(-32767, min(32767, s * env * vol * 32767)))
            buf.append(sample)
        return self._sound(buf.tobytes())

    def _make_rain_loop(self, duration=1.5):
        sr = self.rate
        n = int(sr * duration)
        buf = array.array("h")
        prev = 0.0
        for _ in range(n):
            white = random.uniform(-1.0, 1.0)
            prev = prev * 0.82 + white * 0.18
            sample = int(max(-32767, min(32767, prev * 0.24 * 32767)))
            buf.append(sample)
        return self._sound(buf.tobytes())

    def _build_all(self):
        self.sounds["jump"] = self._make_wave(260, 520, 0.13, 0.22, "triangle")
        self.sounds["attack"] = self._make_wave(480, 180, 0.09, 0.20, "square", 0.25)
        self.sounds["dart"] = self._make_wave(740, 320, 0.10, 0.18, "triangle", 0.10)
        self.sounds["heavy"] = self._make_wave(190, 72, 0.18, 0.30, "square", 0.35)
        self.sounds["hit"] = self._make_wave(220, 90, 0.12, 0.25, "square", 0.40)
        self.sounds["hurt"] = self._make_wave(180, 70, 0.22, 0.30, "square", 0.25)
        self.sounds["pickup"] = self._make_wave(520, 980, 0.16, 0.22, "sine")
        self.sounds["kill"] = self._make_wave(360, 110, 0.20, 0.26, "square", 0.30)
        self.sounds["dash"] = self._make_wave(300, 620, 0.12, 0.16, "triangle", 0.35)
        self.sounds["stage_clear"] = self._make_wave(440, 880, 0.45, 0.25, "triangle")
        self.sounds["level_up"] = self._make_wave(440, 1320, 0.55, 0.24, "sine")
        self.sounds["select"] = self._make_wave(420, 640, 0.08, 0.18, "sine")
        self.sounds["boss_roar"] = self._make_wave(150, 58, 0.42, 0.32, "square", 0.45)
        self.sounds["thunder"] = self._make_wave(110, 38, 0.72, 0.34, "square", 0.78)
        self.sounds["checkpoint"] = self._make_wave(523, 1046, 0.28, 0.24, "sine")
        self.sounds["crumble"] = self._make_wave(140, 55, 0.24, 0.22, "square", 0.65)
        self.rain_sound = self._make_rain_loop()
        self.ambient_sounds={key:self._ambient_loop(key) for key in ("surf","wind")}

    def _ambient_loop(self,key):
        n=self.rate*3;buf=array.array("h");rng=random.Random(786)
        value=0.0
        for i in range(n):
            t=i/n;value=value*.93+rng.uniform(-1,1)*.07
            pulse=math.sin(math.pi*t)**2
            sample=value*pulse*(.50 if key=="surf" else .34)
            if key=="wind":sample+=math.sin(math.tau*95*i/self.rate)*.01*pulse
            buf.append(int(sample*32767))
        return self._sound(buf.tobytes())

    def set_ambient(self,key):
        if not self.enabled or self.ambient_channel is None:return
        if self.muted or key not in self.ambient_sounds:
            if self.ambient_channel.get_busy():self.ambient_channel.stop()
            self.ambient_key=None
            return
        if self.ambient_key!=key or not self.ambient_channel.get_busy():
            self.ambient_channel.play(self.ambient_sounds[key],loops=-1,fade_ms=250)
            self.ambient_channel.set_volume(.38 if key=="surf" else .30)
            self.ambient_key=key

    def play(self, name):
        if self.enabled and not self.muted and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass

    def set_rain_volume(self, intensity):
        if not self.enabled or self.rain_sound is None:
            return
        try:
            vol = 0.0 if self.muted else max(0.0, min(0.55, intensity * 0.50))
            if vol > 0.02:
                if self.rain_channel is None or not self.rain_channel.get_busy():
                    self.rain_channel.play(self.rain_sound,loops=-1)
                if self.rain_channel:
                    self.rain_channel.set_volume(vol)
            else:
                if self.rain_channel and self.rain_channel.get_busy():
                    self.rain_channel.stop()
        except Exception:
            pass

    def prepare_music(self,key):
        """Sintetiza antes da etapa jogável, nunca pela primeira vez no combate."""
        if self.enabled and key in TRACKS and key not in self.music_tracks:
            try:
                self.music_tracks[key]=self._sound(pcm(key,self.rate))
            except (pygame.error,ValueError):
                return
            finally:
                # Sound já tem sua própria cópia PCM.
                pcm.cache_clear()

    def set_music(self,key,quiet=False):
        if not self.enabled or self.music_channel is None or key not in TRACKS:
            return
        try:
            if key != self.music_key or not self.music_channel.get_busy():
                self.prepare_music(key)
                if key not in self.music_tracks:return
                self.music_channel.play(self.music_tracks[key],loops=-1,fade_ms=220)
                self.music_key=key
            volume=0 if self.muted else (.16 if quiet else self.music_volume)
            self.music_channel.set_volume(volume)
        except (pygame.error,ValueError):
            pass

    def toggle_mute(self):
        self.muted = not self.muted
        if self.music_channel:
            self.music_channel.set_volume(0 if self.muted else self.music_volume)
        if self.muted:self.set_ambient(None)
        if self.muted and self.rain_channel:
            try:
                self.rain_channel.stop()
            except Exception:
                pass
        return self.muted
