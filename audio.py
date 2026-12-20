# -*- coding: utf-8 -*-
"""Síntese procedural de efeitos sonoros e chuva ambiente dinâmica (v7)."""

import math
import array
import random
import pygame


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.rain_channel = None
        self.rain_sound = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            self._build_all()
        except Exception:
            self.enabled = False

    def _make_wave(self, freq_start, freq_end, duration, vol=0.28, wave="square", noise=0.0):
        sr = 22050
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
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_rain_loop(self, duration=1.5):
        sr = 22050
        n = int(sr * duration)
        buf = array.array("h")
        prev = 0.0
        for _ in range(n):
            white = random.uniform(-1.0, 1.0)
            prev = prev * 0.82 + white * 0.18
            sample = int(max(-32767, min(32767, prev * 0.24 * 32767)))
            buf.append(sample)
        return pygame.mixer.Sound(buffer=buf.tobytes())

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
                    self.rain_channel = self.rain_sound.play(loops=-1)
                if self.rain_channel:
                    self.rain_channel.set_volume(vol)
            else:
                if self.rain_channel and self.rain_channel.get_busy():
                    self.rain_channel.stop()
        except Exception:
            pass

    def toggle_mute(self):
        self.muted = not self.muted
        if self.muted and self.rain_channel:
            try:
                self.rain_channel.stop()
            except Exception:
                pass
        return self.muted
