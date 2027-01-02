# -*- coding: utf-8 -*-
"""Entidades v7: clima variado por bioma, plataformas móveis/que caem,
rochas que despencam, checkpoint, knockback e IA com dificuldade escalonada."""

import math
from functools import lru_cache
import random
import pygame
from constants import GRAVITY, MAX_FALL, CHARACTERS, WHITE, RED, GOLD
from assets import make_oleake_sprite, make_enemy_sprite, get_assets
from enemy_design import BOSSES, PROFILES, ADVANCED, NOGARD_RIG_HEIGHT, NOGARD_HUMANOID_RIG_HEIGHT, standing_height, archetype, VARIANTS
from progression import hero_stats
from item_art import item_symbol
import forest_art
from animation import resting_pose
from hero_motion import LANDING_TIME
from organic_motion import STOP_TIME
from locomotion import advance_phase, GAIT_STATES
from exploration import follow, release


@lru_cache(maxsize=192)
def _particle_sprite(size,color,alpha,glow=False):
    radius=size*2 if glow else size
    s=pygame.Surface((radius*2,radius*2),pygame.SRCALPHA)
    if glow:pygame.draw.circle(s,(*color,alpha//3),(radius,radius),radius)
    pygame.draw.circle(s,(*color,alpha),(radius,radius),size)
    return s


@lru_cache(maxsize=2)
def _pickup_glow(kind):
    s=pygame.Surface((38,38),pygame.SRCALPHA)
    color=(242,206,102,52) if kind=="scroll" else (228,86,92,52)
    pygame.draw.circle(s,color,(19,19),16)
    return s


def damage_flash(sprite):
    """Ilumina só RGB, preservando a máscara alfa inclusive nas bordas."""
    flash=sprite.copy()
    flash.fill((150,150,150),special_flags=pygame.BLEND_RGB_ADD)
    return flash


class FloatingText:
    def __init__(self, x, y, text, color, life=0.85):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.y -= 34.0 * dt
        self.life -= dt

    def draw(self, surf, font, cam_x, cam_y=0):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        txt = font.render(self.text, True, self.color)
        txt.set_alpha(alpha)
        shadow = font.render(self.text, True, (18, 16, 14))
        shadow.set_alpha(alpha)
        sx = int(round(self.x - cam_x)) - txt.get_width() // 2
        sy = int(round(self.y-cam_y))
        surf.blit(shadow, (sx + 1, sy + 1))
        surf.blit(txt, (sx, sy))


class Particle:
    def __init__(self, x, y, vx, vy, color, life=0.45, size=4, gravity=0.18):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        self.gravity = gravity

    def update(self, dt):
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        self.vy += self.gravity * dt * 60
        self.life -= dt

    def draw(self, surf, cam_x, cam_y=0):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        s = _particle_sprite(self.size,self.color,min(255,round(alpha/16)*16))
        surf.blit(s, (self.x - int(round(cam_x)) - self.size, self.y - self.size-round(cam_y)))


class AmbientMote:
    def __init__(self, width, height, theme):
        self.w = width
        self.h = height
        self.x = random.uniform(0, width)
        self.y = random.uniform(40, height - 110)
        self.phase = random.uniform(0, 6.28)
        self.speed_y = random.uniform(-14, -4) if theme in ("deep_forest", "dark_castle") else random.uniform(6, 18)
        self.speed_x = random.uniform(-18, -6) if theme == "desert" else random.uniform(-8, 12)
        self.radius = random.choice([2, 2, 3])
        if theme == "deep_forest":
            self.color = random.choice([(218, 240, 152), (188, 224, 146), (242, 228, 158)])
        elif theme == "meadow":
            self.color = random.choice([(246, 242, 206), (218, 236, 168)])
        elif theme == "desert":
            self.color = (242, 206, 144)
        elif theme == "ships":
            self.color = (212, 234, 246)
        else:
            self.color = random.choice([(248, 146, 62), (218, 198, 178)])

    def update(self, dt):
        self.phase += dt * 2.4
        self.x += (self.speed_x + math.sin(self.phase) * 8) * dt
        self.y += self.speed_y * dt
        if self.x < -10:
            self.x = self.w + 10
        elif self.x > self.w + 10:
            self.x = -10
        if self.y < 20:
            self.y = self.h - 120
        elif self.y > self.h - 90:
            self.y = 30

    def draw(self, surf):
        pulse = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(self.phase * 1.4))
        alpha = int(170 * pulse)
        s = _particle_sprite(self.radius,self.color,round(alpha/16)*16,True)
        surf.blit(s, (int(self.x) - self.radius * 2, int(self.y) - self.radius * 2))


class WeatherSystem:
    """Alterna fenômenos atmosféricos coerentes com cada bioma."""
    MODES = {
        "deep_forest": ["clear", "rain", "fog"],
        "meadow": ["clear", "leaves", "rain"],
        "wetland": ["fog", "rain", "clear"],
        "desert": ["clear", "sandstorm", "wind"],
        "ships": ["clear", "storm", "spray", "fog"],
        "dark_castle": ["storm", "embers", "fog"],
    }

    def __init__(self, width, height, theme):
        self.w = width
        self.h = height
        self.theme = theme
        self.modes = self.MODES.get(theme, ["clear", "rain"])
        self.mode = self.modes[0]
        self.intensity = 0.0
        self.target = .72 if self.mode != "clear" else 0.0
        self.timer = random.uniform(7.0, 11.0)
        self.thunder_cd = random.uniform(6.0, 12.0)
        self.flash_alpha = 0.0
        self.visual_t = 0.0
        self.drops = [
            [random.uniform(0, width + 180), random.uniform(-height, height), random.uniform(11, 18)]
            for _ in range(135)
        ]
        self.leaves = [
            [random.uniform(0, width), random.uniform(0, height), random.uniform(0, 6.28),
             random.choice([(198, 126, 52), (222, 168, 66), (112, 168, 72), (232, 146, 152)])]
            for _ in range(36)
        ]
        self.embers = [
            [random.uniform(0, width), random.uniform(height * 0.4, height), random.uniform(22, 56)]
            for _ in range(42)
        ]

    @property
    def wind_push(self):
        if self.mode == "sandstorm":
            return -1.35 * self.intensity
        return 0.0

    @property
    def rain_intensity(self):
        if self.mode in ("rain", "storm"):
            return self.intensity
        return 0.0

    def update(self, dt, sounds):
        self.visual_t += dt
        self.timer -= dt
        if self.timer <= 0:
            next_mode = random.choice(self.modes)
            self.mode = next_mode
            self.target = 0.0 if next_mode == "clear" else random.uniform(0.7, 1.0)
            self.timer = random.uniform(9.0, 15.0)

        self.intensity += (self.target - self.intensity) * min(1.0, dt * 0.5)

        if self.flash_alpha > 0:
            self.flash_alpha = max(0.0, self.flash_alpha - 260.0 * dt)

        if self.mode in ("rain", "storm") and self.intensity > 0.02:
            spd_y = 660 if self.mode == "storm" else 520
            spd_x = -260 if self.mode == "storm" else -160
            for d in self.drops:
                d[0] += spd_x * dt
                d[1] += (spd_y + d[2] * 16) * dt
                if d[1] > self.h or d[0] < -20:
                    d[0] = random.uniform(0, self.w + 220)
                    d[1] = random.uniform(-120, -10)
            if self.mode == "storm":
                self.thunder_cd -= dt
                if self.thunder_cd <= 0:
                    self.flash_alpha = 155.0
                    self.thunder_cd = random.uniform(5.5, 11.0)
                    sounds.play("thunder")

        elif self.mode == "sandstorm" and self.intensity > 0.02:
            for d in self.drops:
                d[0] -= (420 + d[2] * 18) * dt
                d[1] += random.uniform(-25, 35) * dt
                if d[0] < -30 or d[1] > self.h or d[1] < 0:
                    d[0] = self.w + random.uniform(10, 140)
                    d[1] = random.uniform(0, self.h)

        elif self.mode == "leaves" and self.intensity > 0.02:
            for lf in self.leaves:
                lf[2] += dt * 3.0
                lf[0] += (-55 + math.sin(lf[2]) * 38) * dt
                lf[1] += (48 + math.cos(lf[2]) * 12) * dt
                if lf[1] > self.h + 20 or lf[0] < -20:
                    lf[0] = random.uniform(0, self.w + 80)
                    lf[1] = random.uniform(-40, -10)

        elif self.mode == "embers" and self.intensity > 0.02:
            for em in self.embers:
                em[0] += random.uniform(-20, 20) * dt
                em[1] -= em[2] * dt
                if em[1] < -10:
                    em[0] = random.uniform(0, self.w)
                    em[1] = self.h + random.uniform(0, 40)

        sounds.set_rain_volume(self.rain_intensity)

    def draw(self, surf, sheltered=(), low_effects=False):
        if self.intensity <= 0.02 and self.flash_alpha <= 0:
            return
        if not hasattr(self,"_overlay"):
            self._overlay=pygame.Surface((self.w,self.h),pygame.SRCALPHA)
        ov=self._overlay
        ov.fill((0,0,0,0))

        if self.mode in ("rain", "storm"):
            ov.fill((18, 28, 42, int((78 if self.mode == "storm" else 48) * self.intensity)))
            active = int(len(self.drops) * self.intensity * (.45 if low_effects else 1))
            col = (196, 218, 238, int(145 * self.intensity))
            for i in range(active):
                x, y, ln = self.drops[i]
                pygame.draw.line(ov, col, (int(x), int(y)), (int(x - ln * 0.35), int(y + ln)), 1)
        elif self.mode == "fog":
            forest_art.draw_weather_fog(ov,self.intensity,self.visual_t)
        elif self.mode == "sandstorm":
            ov.fill((214, 152, 74, int(74 * self.intensity)))
            active = int(len(self.drops) * 0.7 * self.intensity * (.45 if low_effects else 1))
            col = (238, 192, 118, int(125 * self.intensity))
            for i in range(active):
                x, y, ln = self.drops[i]
                pygame.draw.line(ov, col, (int(x), int(y)), (int(x - ln * 2.2), int(y + 2)), 2)
        elif self.mode == "wind":
            ov.fill((236, 196, 134, int(24 * self.intensity)))
        elif self.mode == "leaves":
            for lf in self.leaves[::2] if low_effects else self.leaves:
                pygame.draw.ellipse(ov, (*lf[3], int(210 * self.intensity)), (int(lf[0]), int(lf[1]), 9, 5))
        elif self.mode == "spray":
            pygame.draw.rect(ov, (196, 224, 242, int(52 * self.intensity)), (0, self.h - 140, self.w, 140))
        elif self.mode == "embers":
            ov.fill((38, 18, 16, int(36 * self.intensity)))
            for em in self.embers[::2] if low_effects else self.embers:
                pygame.draw.circle(ov, (255, 148, 52, int(205 * self.intensity)), (int(em[0]), int(em[1])), 2)

        if self.flash_alpha > 0:
            ov.fill((245, 248, 255, int(min(180, self.flash_alpha))))

        for area in sheltered:
            ov.fill((0,0,0,0),area)
        surf.blit(ov, (0, 0))


class MovingPlatform:
    def __init__(self, x, y, w, h, dx=0, dy=0, speed=1.4):
        self.rect = pygame.Rect(x, y, w, h)
        self.start_x = float(x)
        self.start_y = float(y)
        self.dx = dx
        self.dy = dy
        self.speed = speed
        self.phase = random.uniform(0, 6.28)
        # Iniciar na posição da fase escolhida, sem teleporte no primeiro quadro.
        self.rect.x = round(self.start_x + math.sin(self.phase) * self.dx)
        self.rect.y = round(self.start_y + math.sin(self.phase) * self.dy)
        self.move_x = 0.0
        self.move_y = 0.0

    def update(self, dt):
        old_x, old_y = self.rect.x, self.rect.y
        self.phase += dt * self.speed
        self.rect.x = round(self.start_x + math.sin(self.phase) * self.dx)
        self.rect.y = round(self.start_y + math.sin(self.phase) * self.dy)
        self.move_x = float(self.rect.x - old_x)
        self.move_y = float(self.rect.y - old_y)


class CrumblePlatform:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.home_y = y
        self.state = "idle"  # idle, shake, fall, gone
        self.timer = 0.0
        self.vy = 0.0
        self.shake_x = 0

    def trigger(self, sounds):
        if self.state == "idle":
            self.state = "shake"
            self.timer = 0.52
            sounds.play("crumble")

    def update(self, dt):
        self.shake_x = 0
        if self.state == "shake":
            self.timer -= dt
            self.shake_x = random.choice([-3, -2, 2, 3])
            if self.timer <= 0:
                self.state = "fall"
                self.vy = 1.5
        elif self.state == "fall":
            self.vy = min(14.0, self.vy + 0.55 * dt * 60)
            self.rect.y += int(self.vy * dt * 60)
            if self.rect.y > self.home_y+450:
                self.state = "gone"
                self.timer = 3.2
        elif self.state == "gone":
            self.timer -= dt
            if self.timer <= 0:
                self.rect.y = self.home_y
                self.state = "idle"
                self.vy = 0.0


class FallingHazard:
    """Rocha/carga que cai quando o jogador passa por baixo."""
    def __init__(self, x, y, dmg=18):
        self.rect = pygame.Rect(x, y, 28, 28)
        self.home_y = y
        self.dmg = dmg
        self.state = "idle"  # idle, warn, fall, gone
        self.timer = 0.0
        self.vy = 0.0

    def update(self, dt, player):
        if self.state == "idle":
            if abs(player.rect.centerx - self.rect.centerx) < 110 and player.rect.y > self.rect.y:
                self.state = "warn"
                self.timer = 0.42
        elif self.state == "warn":
            self.timer -= dt
            if self.timer <= 0:
                self.state = "fall"
                self.vy = 2.0
        elif self.state == "fall":
            self.vy = min(14.0, self.vy + 0.65 * dt * 60)
            self.rect.y += int(self.vy * dt * 60)
            if self.rect.y > self.home_y+450:
                self.state = "gone"
                self.timer = 4.0
        elif self.state == "gone":
            self.timer -= dt
            if self.timer <= 0:
                self.rect.y = self.home_y
                self.vy = 0.0
                self.state = "idle"

    def draw(self, surf, cam_x, cam_y=0):
        if self.state == "gone":
            return
        dx = random.choice([-2, 2]) if self.state == "warn" else 0
        cx = self.rect.centerx - int(round(cam_x)) + dx
        cy = self.rect.centery-round(cam_y)
        if getattr(self,"context",None) == "carga":
            box=pygame.Rect(cx-14,cy-14,28,28)
            pygame.draw.rect(surf,(123,89,54),box,border_radius=2)
            pygame.draw.rect(surf,(66,49,37),box,2,border_radius=2)
            pygame.draw.line(surf,(188,148,90),box.topleft,box.bottomright,3)
            pygame.draw.line(surf,(188,148,90),box.topright,box.bottomleft,3)
        else:
            pygame.draw.circle(surf, (92, 82, 74), (cx, cy), 14)
            pygame.draw.circle(surf, (58, 50, 46), (cx + 4, cy + 4), 8)
            pygame.draw.circle(surf, (24, 18, 16), (cx, cy), 14, 2)
        if self.state == "warn":
            pygame.draw.circle(surf, GOLD, (cx, cy - 22), 5)


class Projectile:
    def __init__(self, x, y, vx, vy, dmg, from_player=True, color=(120, 200, 255), life=1.4, radius=6):
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.rect = pygame.Rect(int(x - radius), int(y - radius), radius * 2, radius * 2)
        self.vx = vx
        self.vy = vy
        self.dmg = dmg
        self.from_player = from_player
        self.color = color
        self.life = life
        self.radius = radius
        self.hits_left = 1
        self.hit_targets = set()

    def update(self, dt, platforms):
        self.pos_x += self.vx * dt * 60
        self.pos_y += self.vy * dt * 60
        self.vy += getattr(self,"gravity",0.) * dt * 60
        self.rect.centerx = round(self.pos_x)
        self.rect.centery = round(self.pos_y)
        self.life -= dt
        for p in platforms:
            if self.rect.colliderect(p):
                if getattr(self,"bounces",0)>0 and self.vx:
                    self.bounces-=1
                    if self.vx>0:self.rect.right=p.left
                    else:self.rect.left=p.right
                    self.pos_x=float(self.rect.centerx)
                    self.vx=-self.vx
                else:self.life = 0
                break

    def draw(self, surf, cam_x, cam_y=0):
        cx = self.rect.centerx - int(round(cam_x))
        cy = self.rect.centery-round(cam_y)
        if getattr(self,"support_hero",None) in ("happidoh","neria"):
            # O corte de apoio é uma lâmina curva transitória, não um dardo.
            facing=1 if self.vx>=0 else -1
            blade=[(cx+facing*x,cy+y) for x,y in ((-12,-17),(5,-11),(15,0),(5,11),(-12,17),(-2,0))]
            pygame.draw.polygon(surf,self.color,blade)
            pygame.draw.lines(surf,WHITE,False,blade[:5],2)
        elif getattr(self,"visual_style",None)=="arrow":
            sign=1 if self.vx>0 else -1
            pygame.draw.line(surf,(79,62,42),(cx-sign*14,cy),(cx+sign*10,cy),3)
            pygame.draw.polygon(surf,(220,224,210),[(cx+sign*16,cy),(cx+sign*7,cy-4),(cx+sign*7,cy+4)])
            pygame.draw.polygon(surf,(180,153,93),[(cx-sign*16,cy-4),(cx-sign*8,cy),(cx-sign*16,cy+4)])
        elif getattr(self,"visual_style",None)=="frost":
            r=self.radius
            pygame.draw.polygon(surf,(138,211,245),[(cx-r,cy),(cx,cy-r),(cx+r,cy),(cx,cy+r)])
            pygame.draw.line(surf,WHITE,(cx-r//2,cy),(cx+r//2,cy),2)
            pygame.draw.line(surf,WHITE,(cx,cy-r//2),(cx,cy+r//2),2)
        elif getattr(self,"visual_style",None)=="fireball":
            sign=1 if self.vx>0 else -1;r=self.radius
            pygame.draw.polygon(surf,(171,67,36),[(cx-sign*(r+15),cy),(cx-sign*r,cy-r),(cx+sign*r,cy),(cx-sign*r,cy+r)])
            pygame.draw.circle(surf,(248,125,40),(cx,cy),r)
            pygame.draw.circle(surf,(255,215,107),(cx+sign*2,cy),max(3,r//2))
        else:
            pygame.draw.circle(surf, self.color, (cx, cy), self.radius)
            pygame.draw.circle(surf, WHITE, (cx, cy), max(2, self.radius // 2))


class Pickup:
    def __init__(self, x, y, kind="scroll"):
        self.kind = kind
        self.rect = pygame.Rect(x, y, 22, 22)
        self.base_y = y
        self.t = random.uniform(0, 6.28)
        self.collected = False

    def update(self, dt):
        self.t += dt * 3.5
        self.rect.y = int(round(self.base_y + math.sin(self.t) * 4))

    def draw(self, surf, cam_x, cam_y=0):
        if self.collected:
            return
        x = self.rect.x - int(round(cam_x))
        y = self.rect.y-round(cam_y)
        if getattr(self,'document_type',None)=='book':
            pygame.draw.rect(surf,(83,46,39),(x-2,y-3,26,28),border_radius=3)
            pygame.draw.rect(surf,(181,126,69),(x+2,y-1,20,23),2,border_radius=3)
            pygame.draw.line(surf,(232,216,166),(x+5,y+20),(x+21,y+20),3)
            return
        if getattr(self,'document_type',None)=='letter':
            pygame.draw.rect(surf,(222,205,164),(x-2,y+1,26,20),border_radius=2)
            pygame.draw.lines(surf,(142,104,66),False,[(x-2,y+2),(x+11,y+12),(x+24,y+2)],2)
            pygame.draw.circle(surf,(144,57,46),(x+11,y+12),4)
            return
        if self.kind == 'record':
            pygame.draw.circle(surf, (105,185,190), (x+11,y+11), 15, 2)
            surf.blit(item_symbol('scroll',28),(x-3,y-3))
            return
        if self.kind in ('coin', 'bandage', 'tonic', 'key', 'chart', 'dispatch', 'amber', 'relic', 'keepsake', 'herbs', 'ore', 'lore', 'map'):
            surf.blit(item_symbol(self.kind, 28), (x-3, y-3))
            return
        glow = _pickup_glow(self.kind)
        surf.blit(glow, (x - 8, y - 8))
        icon = get_assets().item_icon(self.kind)
        if icon is not None:
            surf.blit(icon,(x-2,y-2))
            return
        if self.kind == "scroll":
            pygame.draw.rect(surf, (238, 222, 178), (x + 2, y + 3, 18, 16), border_radius=3)
            pygame.draw.rect(surf, (158, 118, 64), (x + 2, y + 3, 18, 3))
            pygame.draw.rect(surf, (158, 118, 64), (x + 2, y + 16, 18, 3))
            pygame.draw.circle(surf, (186, 52, 48), (x + 11, y + 11), 3)
        else:
            pygame.draw.circle(surf, (214, 62, 72), (x + 11, y + 13), 7)
            pygame.draw.polygon(surf, (78, 168, 86), [(x + 11, y + 6), (x + 16, y + 2), (x + 12, y + 8)])


def solid_rects(platforms, moving_plats, crumble_plats):
    """Superfícies sólidas compartilhadas por personagens e projéteis."""
    return list(platforms) + [mp.rect for mp in moving_plats] + [
        cp.rect for cp in crumble_plats if cp.state in ("idle", "shake")
    ]


class Player:
    STAND_H = 72
    CROUCH_H = 46

    def __init__(self, char_id, x, y, level=1, bonuses=None, loadout=None):
        self.char_id = char_id
        self.level = level
        self.bonuses = dict(bonuses or {})
        self.loadout=dict(loadout or {})
        self.cfg = self._stats(level)
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.rect = pygame.Rect(int(x), int(y), 40, self.STAND_H)
        self.vx = 0.0
        self.vy = 0.0
        self.facing = 1
        self.on_ground = False
        self.just_landed = False
        self.landing_t = 0.0
        self.crouching = False
        self.jumps_left = self.cfg["max_jumps"]
        self.hp = self.cfg["hp"]
        self.max_hp = self.cfg["hp"]
        self.attack_timer = 0.0
        self.attack_active = 0.0
        self.attack_damage = self.cfg["attack_dmg"]
        self.attack_range = self.cfg["attack_range"]
        self.attack_facing = 1
        self.attack_kind = "basic"
        self.bow_elapsed = None
        self.combo_step = 0
        self.combo_window = 0.0
        self.attack_buffered = False
        self.max_stamina = float(self.cfg["stamina"])
        self.stamina = self.max_stamina
        self.stamina_delay = 0.0
        self.secondary_cd = 0.0
        self.ultimate_cd = 0.0
        self.supply_cd = {"bandage":0.0,"tonic":0.0}
        self.tonic_boost=0.0
        self.control_scheme="modern"
        self.guard_locked = False
        self.guard_flash = 0.0
        self.combat_notice = ""
        self.notice_timer = 0.0
        self.dash_facing = 1
        self.dash_timer = 0.0
        self.dash_cd = 0.0
        self.dash_max_cd = 0.68 if char_id == "happidoh" else 0.90
        self.invuln = 0.0
        self.knockback_vx = 0.0
        self.blocking = False
        self.anim_t = 0.0
        self.state_t = 0.0
        self.climb_phase = 0.0
        self.idle_time = 0.0
        self.stop_phase = None
        self.gait_phase = 0.0
        self.gait_facing = self.facing
        self.gait_moving = False
        self.attachment = None
        self.safe_camp = False
        self.assist_guard = 0.0
        self.assist_guard_used = False
        self.traversal_cd = 0.0
        self.spring_exit_y = None
        self.step_dust_cd = 0.0
        self.state = "idle"
        self.score = 0
        self.scrolls = 0
        self.melee_hitbox = None
        self.melee_targets = set()
        self.riding_platform = None

    def _stats(self, level):
        cfg = hero_stats(self.char_id, level)
        cfg.update(self.loadout)
        for stat, bonus in self.bonuses.items():
            cfg[stat] += bonus
        return cfg

    def apply_level(self, level):
        """Aumenta os tetos sem restaurar toda a vida/energia nem ressuscitar."""
        if level <= self.level:
            return
        cfg = self._stats(level)
        if self.hp > 0:
            self.hp += cfg["hp"] - self.max_hp
        self.stamina += cfg["stamina"] - self.max_stamina
        self.max_hp = cfg["hp"]
        self.max_stamina = float(cfg["stamina"])
        self.cfg = cfg
        self.level = level
        if self.attack_active <= 0:
            self.attack_damage = cfg["attack_dmg"]

    def refresh_equipment(self,bonuses,loadout):
        self.bonuses=dict(bonuses);self.loadout=dict(loadout)
        cfg=self._stats(self.level)
        if self.hp>0:self.hp=max(1,min(cfg["hp"],self.hp+cfg["hp"]-self.max_hp))
        self.stamina=max(0,min(cfg["stamina"],self.stamina+cfg["stamina"]-self.max_stamina))
        self.max_hp=cfg["hp"];self.max_stamina=float(cfg["stamina"]);self.cfg=cfg
        if self.attack_active<=0:self.attack_damage=cfg["attack_dmg"]

    def attack_ranged(self):
        if self.attack_kind=="secondary":
            return self.char_id in ("form","liana") or self.cfg.get("secondary_style")=="ricochet"
        return self.cfg["attack_type"]=="ranged"

    def _try_stand(self, platforms):
        if not self.crouching:
            return True
        stand = self.rect.copy()
        stand.height = self.STAND_H
        stand.bottom = self.rect.bottom
        if any(stand.colliderect(p) for p in platforms):
            return False
        self.rect = stand
        self.pos_y = float(stand.y)
        self.crouching = False
        return True

    def claim_melee_hit(self, enemy):
        """Cada ataque pode atingir vários alvos, mas apenas uma vez cada."""
        if self.melee_hitbox is None or enemy in self.melee_targets:
            return False
        if not self.melee_hitbox.colliderect(enemy.rect):
            return False
        self.melee_targets.add(enemy)
        return True

    def update(self, dt, keys, mouse_buttons, solid_platforms, moving_plats, crumble_plats, wind_push, sounds, projectiles=None):
        self.anim_t += dt
        previous_state = self.state
        self.just_landed = False
        self.landing_t = max(0., self.landing_t-dt)
        was_on_ground = self.on_ground
        all_rects = solid_rects(solid_platforms, moving_plats, crumble_plats)
        # Transportar a plataforma que sustentava o jogador antes da física.
        # O pouso posterior já ajusta bottom; não somar o deslocamento novamente.
        if self.on_ground and self.riding_platform in moving_plats and self.vy >= 0:
            mp = self.riding_platform
            self.pos_x += mp.move_x
            self.pos_y += mp.move_y
            self.rect.x = round(self.pos_x)
            self.rect.y = round(self.pos_y)
        self.riding_platform = None
        gait_origin = self.pos_x  # já exclui o transporte pela plataforma

        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.combo_window = max(0.0, self.combo_window - dt)
        if self.combo_window <= 0:
            self.combo_step = 0
        self.secondary_cd = max(0.0, self.secondary_cd - dt)
        self.ultimate_cd=max(0.,self.ultimate_cd-dt)
        self.tonic_boost=max(0.,self.tonic_boost-dt)
        for k in self.supply_cd:self.supply_cd[k]=max(0.,self.supply_cd[k]-dt)
        self.stamina_delay = max(0.0, self.stamina_delay - dt)
        self.notice_timer = max(0.0, self.notice_timer - dt)
        self.guard_flash = max(0.0, self.guard_flash - dt)
        self.assist_guard = max(0.,self.assist_guard-dt)
        if self.attack_active > 0:
            self.attack_active -= dt
            if self.attack_active <= 0:
                self.melee_hitbox = None
        if self.dash_timer > 0:
            self.dash_timer -= dt
        if self.dash_cd > 0:
            self.dash_cd = max(0.0, self.dash_cd - dt)
        if self.invuln > 0:
            self.invuln -= dt
        if self.step_dust_cd > 0:
            self.step_dust_cd -= dt
        if abs(self.knockback_vx) > 0.1:
            self.knockback_vx *= (0.86 ** (dt * 60))
        else:
            self.knockback_vx = 0.0

        self.traversal_cd=max(0.0,self.traversal_cd-dt)
        if self.attachment is not None:
            self.bow_elapsed=None
            if self.stamina_delay<=0:
                self.stamina=min(self.max_stamina,self.stamina+self.cfg["regen"]*(1.45 if self.tonic_boost>0 else .90)*dt)
            follow(self,dt,keys,all_rects,sounds)
            return

        want_crouch = (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.on_ground and self.dash_timer <= 0
        crouch_height=self.CROUCH_H
        if self.cfg.get("primary_style")=="bow":
            from bow_motion import LOW_CROUCH_HEIGHT
            crouch_height=LOW_CROUCH_HEIGHT
        if want_crouch and (not self.crouching or self.rect.height>crouch_height):
            bottom = self.rect.bottom
            self.crouching = True
            self.rect.height = crouch_height
            self.rect.bottom = bottom
            self.pos_y = float(self.rect.y)
        elif not want_crouch and self.crouching:
            self._try_stand(all_rects)

        guard_request = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or (
            self.char_id == "forty" and (keys[pygame.K_e] if self.control_scheme=="modern" else mouse_buttons[2]))
        if not guard_request:
            self.guard_locked = False
        elif self.stamina <= 0 and not self.guard_locked:
            self._break_guard()
        self.blocking = bool(guard_request and not self.guard_locked
                             and self.dash_timer <= 0 and self.attack_active <= 0
                             and self.stamina > 0)
        if self.blocking:
            if not self._spend_stamina(6.0 * dt, quiet=True) or self.stamina <= 0:
                self._break_guard()
        elif self.stamina_delay <= 0:
            self.stamina = min(self.max_stamina, self.stamina + self.cfg["regen"]*(1.45 if self.tonic_boost>0 else .90)*dt)

        if self.attack_buffered and self.attack_timer <= 0 and projectiles is not None:
            self.attack_buffered = False
            self.try_attack(projectiles, sounds)

        previous_vx=self.vx
        move_x = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x -= 1.0
            self.facing = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x += 1.0
            self.facing = 1

        if self.dash_timer > 0:
            self.facing = self.dash_facing
            self.vx = self.dash_facing * (self.cfg["speed"] * 2.15)
        elif (self.char_id == "forty" and self.attack_kind == "secondary"
              and self.attack_active > 0 and self.on_ground and not self.crouching):
            self.facing = self.attack_facing
            self.vx = self.attack_facing * self.cfg["speed"] * 1.15
        elif self.crouching:
            self.vx = move_x * (self.cfg["speed"] * self.cfg["crouch_speed"])
        elif self.blocking:
            self.vx = move_x * (self.cfg["speed"] * self.cfg["guard_speed"])
        else:
            self.vx = move_x * self.cfg["speed"]

        if getattr(self,"slippery",False) and self.on_ground and not self.crouching and not self.blocking and self.dash_timer<=0:
            self.vx=previous_vx+(self.vx-previous_vx)*min(1.,dt*7)
        env_push = 0.0 if (self.crouching or self.blocking) else wind_push
        total_vx = self.vx + self.knockback_vx + env_push
        if self.spring_exit_y is not None:
            if self.rect.bottom<=self.spring_exit_y or self.vy>=0:
                self.spring_exit_y=None
            else:
                # A mola guia a subida até os pés ultrapassarem a boca.
                # Depois disso A/D volta a comandar o pouso normalmente.
                total_vx=0.0
        self.vy = min(MAX_FALL, self.vy + GRAVITY * dt * 60)
        self.gliding=False
        if getattr(self,"glide_allowed",False):
            if self.on_ground:self.glide_meter=8.
            if self.vy>0 and not self.on_ground and keys[pygame.K_SPACE] and getattr(self,"glide_meter",8.)>0:
                self.glide_meter=max(0.,getattr(self,"glide_meter",8.)-dt)
                self.vy=min(self.vy,1.65);self.gliding=True

        self.pos_x += total_vx * dt * 60
        if self.pos_x < 0.0:
            self.pos_x = 0.0
        self.rect.x = round(self.pos_x)
        for p in all_rects:
            if self.rect.colliderect(p):
                if total_vx > 0:
                    self.rect.right = p.left
                elif total_vx < 0:
                    self.rect.left = p.right
                self.pos_x = float(self.rect.x)

        self.pos_y += self.vy * dt * 60
        self.rect.y = round(self.pos_y)
        self.on_ground = False
        for p in all_rects:
            if self.rect.colliderect(p):
                if self.vy > 0:
                    self.rect.bottom = p.top
                    self.vy = 0.0
                    self.on_ground = True
                    self.jumps_left = self.cfg["max_jumps"]
                elif self.vy < 0:
                    self.rect.top = p.bottom
                    self.vy = 0.0
                self.pos_y = float(self.rect.y)

        # Um contato exato também sustenta o jogador quando o movimento
        # vertical arredonda para zero. Identificar a plataforma para o próximo quadro.
        if self.vy >= 0:
            for p in all_rects:
                if self.rect.bottom == p.top and self.rect.right > p.left and self.rect.left < p.right:
                    self.on_ground = True
                    self.vy = 0.0
                    self.pos_y = float(self.rect.y)
                    self.jumps_left = self.cfg["max_jumps"]
                    break
        if self.on_ground:
            for mp in moving_plats:
                if self.rect.bottom == mp.rect.top and self.rect.right > mp.rect.left and self.rect.left < mp.rect.right:
                    self.riding_platform = mp
                    break
            for cp in crumble_plats:
                if cp.state == "idle" and self.rect.bottom == cp.rect.top and self.rect.right > cp.rect.left and self.rect.left < cp.rect.right:
                    cp.trigger(sounds)

        if self.on_ground and not was_on_ground:
            self.just_landed = True
            self.landing_t = LANDING_TIME[self.char_id]

        if self.attack_active > 0 and not self.attack_ranged():
            rng = self.attack_range
            self.facing = self.attack_facing
            if self.attack_kind=="secondary" and self.cfg.get("secondary_style") in ("staff_spin","shield_sweep"):
                self.melee_hitbox = pygame.Rect(self.rect.left-rng,self.rect.y+4,self.rect.width+2*rng,self.rect.height-6)
            elif self.attack_facing > 0:
                self.melee_hitbox = pygame.Rect(self.rect.right - 6, self.rect.y + 4, rng, self.rect.height - 6)
            else:
                self.melee_hitbox = pygame.Rect(self.rect.left - rng + 6, self.rect.y + 4, rng, self.rect.height - 6)

        if self.dash_timer > 0:
            self.state = "dash"
            self.idle_time = 0.0
        elif self.attack_active > 0:
            self.state = "attack"
            self.idle_time = 0.0
        elif self.blocking:
            self.state = "block"
            self.idle_time = 0.0
        elif not self.on_ground:
            self.state = "jump" if self.vy < 0 else "fall"
            self.idle_time = 0.0
        elif self.crouching:
            self.state = "crouch"
            self.idle_time = 0.0
        elif abs(self.vx) > 0.4:
            self.state = "walk"
            self.idle_time = 0.0
        else:
            self.idle_time += dt
            self.state = "idle"
        if self.state != previous_state:
            self.stop_phase = None
            if previous_state == "walk" and self.state == "idle":
                self.stop_phase = round(4*self.gait_phase)%4
        gait_state = ("guard_walk" if self.state=="block" else
                      "crouch_walk" if self.state=="crouch" else self.state)
        if self.bow_elapsed is not None and self.state=="attack" and self.on_ground:
            gait_state="crouch_walk" if self.crouching else "walk"
        dx=self.pos_x-gait_origin
        self.gait_moving=bool(self.on_ground and gait_state in GAIT_STATES and abs(dx)>.05 and abs(self.vx)>.4)
        if self.gait_moving:
            self.gait_phase=advance_phase(self.char_id,gait_state,self.gait_phase,dx,self.facing,self.gait_facing)
            self.gait_facing=self.facing
        self.state_t = self.state_t + dt if self.state == previous_state else 0.0
        self._update_bow(dt,projectiles,sounds)

    def try_jump(self, sounds, platforms=(), direction=0):
        if self.attachment is not None:
            release(self,True,direction);sounds.play("jump");return True
        if self.jumps_left > 0 and not self.blocking:
            if not self._try_stand(platforms):
                return False
            self.vy = self.cfg["jump"]
            self.jumps_left -= 1
            self.on_ground = False
            self.riding_platform = None
            self.idle_time = 0.0
            sounds.play("jump")
            return True
        return False

    def _notice(self, text):
        self.combat_notice = text
        self.notice_timer = 1.0

    def _spend_stamina(self, cost, quiet=False):
        if self.stamina + 1e-8 < cost:
            if not quiet:
                self._notice("Stamina insuficiente")
            return False
        self.stamina = max(0.0, self.stamina - cost)
        self.stamina_delay = .80
        return True

    def _break_guard(self):
        self.blocking = False
        self.guard_locked = True
        self.stamina_delay = .80
        self._notice("Guarda rompida")

    def _reset_combo(self):
        self.combo_step = 0
        self.combo_window = 0.0
        self.attack_buffered = False

    def try_special(self, sounds):
        # Forty mantém o botão direito como guarda (tratado no update).
        return self.try_dodge(sounds) if self.char_id != "forty" else False

    def try_dodge(self, sounds):
        if self.attachment is not None or self.dash_cd > 0 or self.attack_active > 0:
            return False
        if not self._spend_stamina(self.cfg["dodge_cost"]):
            return False
        self.blocking = False
        self._reset_combo()
        self.dash_facing = self.facing
        self.dash_timer = 0.16
        self.dash_cd = self.dash_max_cd
        self.invuln = max(self.invuln, 0.20)
        self.idle_time = 0.0
        sounds.play("dash")
        return True

    def _begin_attack(self, damage, reach, duration, cooldown, kind):
        self.bow_elapsed=None
        self.attack_timer = cooldown
        self.attack_active = duration
        self.attack_damage = damage
        self.attack_range = reach
        self.attack_kind = kind
        self.attack_facing = self.facing
        self.melee_targets.clear()
        self.melee_hitbox = None
        self.idle_time = 0.0
        self.state_t = 0.0

    def _fire_dart(self, projectiles, damage, piercing=False):
        px = self.rect.centerx + self.facing * 24
        py = self.rect.centery - 4
        pr = Projectile(px, py, self.facing * (13 if piercing else 11.4), 0,
                        damage, True, (245, 202, 102) if piercing else (112, 198, 255),
                        1.05 if piercing else .85, 7 if piercing else 6)
        pr.hits_left = 2 if piercing else 1
        pr.piercing = piercing
        projectiles.append(pr)

    def _fire_gear_projectile(self,projectiles,damage,style,origin=None,facing=None):
        speed={"arrow":self.cfg.get("arrow_speed",13.5),"orb":10.8,"fireball":9.6}[style]
        radius={"arrow":5,"orb":8,"fireball":self.cfg.get("fire_radius",11)}[style]
        color={"arrow":(211,188,128),"orb":(137,189,238),"fireball":(248,145,59)}[style]
        facing=self.facing if facing is None else facing
        x,y=origin if origin is not None else (self.rect.centerx+facing*24,self.rect.centery-4)
        pr=Projectile(x,y,facing*speed,0,damage,True,color,1.0 if style!="fireball" else 1.25,radius)
        pr.visual_style=style
        if style=="fireball":pr.hits_left=2;pr.piercing=True
        projectiles.append(pr)

    def bow_base(self):
        # A parte inferior conserva a marcha/salto real enquanto os braços
        # completam o disparo, sem reiniciar a cadência das pernas.
        if not self.on_ground:
            state="jump" if self.vy<0 else "fall"
            time=min(.25,self.state_t)
        elif self.crouching:
            state="crouch_walk" if self.gait_moving else "crouch"
            time=get_assets().gait_time(self.char_id,state,self.gait_phase) if self.gait_moving else 0.
        elif self.gait_moving:
            state="walk";time=get_assets().gait_time(self.char_id,state,self.gait_phase)
        else:state="idle";time=0.
        return state,time

    def _update_bow(self,dt,projectiles,sounds):
        if self.bow_elapsed is None:return
        from bow_motion import frame,RELEASE,END
        before=frame(self.bow_elapsed)
        if self.hp<=0 or self.safe_camp or self.blocking or self.dash_timer>0:
            self.bow_elapsed=None;return
        self.bow_elapsed+=dt
        now=frame(self.bow_elapsed)
        if before<RELEASE<=now and projectiles is not None:
            state,time=self.bow_base()
            dx,dy=get_assets().bow_origin(self.char_id,self.attack_facing,state,self.anim_t,time,RELEASE)
            origin=(self.rect.centerx+dx,self.rect.bottom+dy)
            style=self.cfg.get("secondary_style") if self.attack_kind=="secondary" else None
            if style in ("ricochet","precision","cross_shot"):
                self._release_special_arrow(projectiles,style,origin)
            else:self._fire_gear_projectile(projectiles,self.attack_damage,"arrow",origin,self.attack_facing)
            sounds.play("dart")
        if now>=END:self.bow_elapsed=None

    def try_attack(self, projectiles, sounds):
        if self.safe_camp or self.attachment is not None or self.blocking or self.dash_timer > 0:
            return False
        if self.attack_timer > 0:
            if self.attack_kind == "basic" and self.attack_timer <= .16:
                self.attack_buffered = True
            return False
        self.attack_buffered = False
        self.combo_step = self.combo_step % 3 + 1 if self.combo_window > 0 else 1
        mult = (1, 1.12, 1.50)[self.combo_step - 1]
        cooldown = self.cfg["attack_cd"] * (1.28 if self.combo_step == 3 else 1)
        self.combo_window = cooldown + .48
        ranged = self.cfg["attack_type"] == "ranged"
        heavy = self.cfg["attack_type"] == "melee_heavy"
        duration = .14 if ranged else .20 if heavy else .16
        self._begin_attack(round(self.cfg["attack_dmg"] * mult),
                           self.cfg["attack_range"] + (12 if not ranged and self.combo_step == 3 else 0),
                           duration, cooldown, "basic")
        if ranged:
            style=self.cfg.get("primary_style")
            if style=="bow":
                self.bow_elapsed=0.0
            elif style=="staff":
                self._fire_gear_projectile(projectiles,self.attack_damage,"orb")
            else:self._fire_dart(projectiles, self.attack_damage)
        if not (ranged and self.cfg.get("primary_style")=="bow"):
            sounds.play("dart" if ranged else "heavy" if heavy or self.combo_step == 3 else "attack")
        return True

    def _release_special_arrow(self,projectiles,style,origin):
        px,py=origin;facing=self.attack_facing
        if style=="ricochet":
            pr=Projectile(px,py,facing*15,0,self.attack_damage,True,(211,188,128),1.25,5)
            pr.visual_style="arrow";pr.bounces=1;projectiles.append(pr)
        elif style=="precision":
            pr=Projectile(px,py,facing*23,0,self.attack_damage,True,(211,188,128),1.3,5)
            pr.visual_style="arrow";pr.piercing=True;pr.hits_left=3;projectiles.append(pr)
        else:
            for dy in (-1.8,1.8):
                pr=Projectile(px,py,facing*20,dy,self.attack_damage,True,(211,188,128),1.1,5)
                pr.visual_style="arrow";projectiles.append(pr)

    def try_secondary(self, projectiles, sounds):
        if self.safe_camp or self.attachment is not None or self.secondary_cd > 0 or self.attack_timer > 0 or self.dash_timer > 0 or self.blocking:
            return False
        if not self._spend_stamina(self.cfg["secondary_cost"]):
            return False
        self._reset_combo()
        self.secondary_cd = self.cfg["secondary_cd"]
        style=self.cfg.get("secondary_style")
        ranged = self.char_id in ("form","liana") or style=="ricochet"
        self._begin_attack(round(self.cfg["attack_dmg"] * self.cfg["secondary_mult"]),
                           self.cfg["secondary_range"], .38 if style=="staff_spin" else .20 if ranged else .26, .48 if style=="staff_spin" else .42, "secondary")
        if style in ("ricochet","precision","cross_shot"):
            self.bow_elapsed=0.
        elif style in ("frost","arc_burst"):
            py=self.rect.bottom-(20 if self.crouching else 42)
            px=self.rect.centerx+self.facing*24
            if style=="frost":
                pr=Projectile(px,py,self.facing*11,0,self.attack_damage,True,(138,211,245),1.15,9)
                pr.visual_style="frost";pr.slow_seconds=2.4;projectiles.append(pr)
            else:
                for dy in (-2.,2.):
                    pr=Projectile(px,py,self.facing*11,dy,self.attack_damage,True,(173,147,237),1.05,8)
                    pr.visual_style="orb";projectiles.append(pr)
        elif ranged:
            if self.char_id=="liana":
                for dy in (-2.7,0,2.7):
                    pr=Projectile(self.rect.centerx+self.facing*24,self.rect.bottom-(20 if self.crouching else 42),self.facing*18,dy,self.attack_damage,True,(211,188,128),1.2,5)
                    pr.visual_style="arrow";projectiles.append(pr)
            elif self.cfg.get("secondary_style")=="fireball":self._fire_gear_projectile(projectiles,self.attack_damage,"fireball")
            else:self._fire_dart(projectiles, self.attack_damage, piercing=True)
        if self.bow_elapsed is None:sounds.play("dart" if ranged else "heavy")
        self._notice(self.cfg["secondary_name"])
        return True

    def try_ultimate(self,projectiles,sounds):
        from crafting import ULTIMATE_COST,ULTIMATE_CD,CLASS_SECRETS
        if not self.cfg.get("ultimate_unlocked"):
            self._notice("Ultimate ainda não descoberta");return False
        if self.safe_camp or self.hp<=0 or self.attachment is not None or self.ultimate_cd>0 or self.attack_active>0 or self.dash_timer>0 or self.blocking:return False
        if not self._spend_stamina(ULTIMATE_COST[self.char_id]):return False
        self.ultimate_cd=ULTIMATE_CD[self.char_id]
        self._reset_combo()
        damage=self.cfg["attack_dmg"]
        x=self.rect.centerx+self.facing*24;y=self.rect.centery-4
        if self.char_id=="happidoh":
            for dy in (-3,0,3):
                pr=Projectile(x,y,self.facing*15,dy,round(damage*.9),True,(218,193,119),.9,5)
                pr.visual_style="arrow";projectiles.append(pr)
        elif self.char_id=="liana":
            for dy in (-5,-2.5,0,2.5,5):
                pr=Projectile(x,y,self.facing*21,dy,round(damage*1.2),True,(211,188,128),1.35,5)
                pr.visual_style="arrow";pr.piercing=True;pr.hits_left=2;projectiles.append(pr)
        elif self.char_id=="neria":
            self.hp=min(self.max_hp,self.hp+round(self.max_hp*.24))
            self.invuln=max(self.invuln,1.2)
            for direction in (-1,1):
                pr=Projectile(self.rect.centerx,self.rect.centery,direction*9,0,round(damage*1.7),True,(191,132,164),.5,15)
                pr.hits_left=3;pr.piercing=True;projectiles.append(pr)
        elif self.char_id=="forty":
            self.invuln=max(self.invuln,1.5)
            for facing in (-1,1):
                pr=Projectile(self.rect.centerx+facing*24,self.rect.centery,facing*8,0,round(damage*2.2),True,(230,193,104),.55,20)
                pr.hits_left=4;projectiles.append(pr)
        else:
            pr=Projectile(x,y,self.facing*10,0,round(damage*2.7),True,(248,145,59),1.35,22)
            pr.visual_style="fireball";pr.hits_left=5;pr.piercing=True;projectiles.append(pr)
        self.attack_timer=max(self.attack_timer,.25)
        self._notice(CLASS_SECRETS[self.char_id][1][2])
        sounds.play("heavy" if self.char_id=="forty" else "dart")
        return True

    def parry_projectile(self,pr,sounds):
        if not self.cfg.get("projectile_parry") or self.hp<=0 or self.safe_camp:return False
        front=(pr.rect.centerx-self.rect.centerx)*self.facing>=-4 and pr.vx*self.facing<=0
        if not front:return False
        swung=self.melee_hitbox is not None and self.attack_active>0 and self.melee_hitbox.colliderect(pr.rect)
        guarded=self.blocking and pr.rect.colliderect(self.rect)
        if not swung and not guarded:return False
        if guarded and not self._spend_stamina(self.cfg["guard_cost"]):return False
        self.guard_flash=.25;self._notice("Projétil aparado");sounds.play("hit")
        return True

    def take_damage(self, amount, sounds, source_x=None, blockable=True):
        if self.invuln > 0 or self.safe_camp:
            return False
        protected=blockable and self.assist_guard>0
        if protected:
            self.assist_guard=0.
            self.assist_guard_used=True
            amount=max(1,round(amount*.30))
            self.guard_flash=.25
        if self.attachment is not None:release(self)
        red = self.cfg["defense"]
        front = source_x is not None and (source_x - self.rect.centerx) * self.facing >= 0
        guarded = False
        if self.blocking and front and blockable:
            if self._spend_stamina(self.cfg["guard_cost"]):
                red = min(0.82, red + self.cfg["guard_bonus"])
                self.guard_flash = .20
                guarded = True
                self._notice("Bloqueio")
                if self.stamina <= 0:
                    self._break_guard()
            else:
                self._break_guard()
        dmg = max(3, int(round(amount * (1.0 - red))))
        self.hp = max(0, self.hp - dmg)
        self.invuln = 0.72
        self.vy = -2.0 if guarded else -6.0
        if source_x is not None:
            self.knockback_vx = (2.0 if guarded else 5.5) * (1 if self.rect.centerx >= source_x else -1)
        if not guarded:
            self._reset_combo()
            self.attack_active = 0
            self.bow_elapsed = None
            self.melee_hitbox = None
        self.idle_time = 0.0
        sounds.play("hit" if guarded else "hurt")
        return True

    def draw(self, surf, cam_x, cam_y=0):
        if self.invuln > 0 and self.dash_timer <= 0 and self.guard_flash <= 0 and int(self.invuln * 20) % 2 == 0:
            return
        facing, state, time = self.facing, self.state, self.state_t
        if (self.landing_t > 0 and self.on_ground and state in ("idle", "walk")
                and (not self.gait_moving or self.landing_t > LANDING_TIME[self.char_id]*.60)):
            state, time = "land", LANDING_TIME[self.char_id]-self.landing_t
        elif state == "block" and self.gait_moving:
            state = "guard_walk"
        elif state == "walk" and not self.gait_moving:
            state = "idle"
        elif state == "idle" and self.stop_phase is not None and time < STOP_TIME:
            state = f"walk_stop_{self.stop_phase}"
        elif state == "idle":
            facing,state,time = resting_pose(self.char_id,self.idle_time,facing)
        elif state == "crouch" and self.gait_moving:
            state = "crouch_walk"
        if state == "climb":
            # Vista traseira, independente da direção horizontal anterior.
            # A fase visual é ancorada ao degrau real, inclusive após agarrar
            # a escada pelo meio, parar, descer ou retomar.
            from climb_art import phase_at
            from exploration import Ladder
            phase=phase_at(self.attachment.top,self.rect.bottom) if isinstance(self.attachment,Ladder) else self.climb_phase
            facing=1
            time = get_assets().gait_time(self.char_id,state,phase)
        elif state in GAIT_STATES:
            time = get_assets().gait_time(self.char_id,state,self.gait_phase)
        if state=="climb" and isinstance(self.attachment,Ladder):
            spr=get_assets().climb_hero(self.char_id,phase,top_clearance=max(0,self.rect.bottom-self.attachment.top))
        else:
            style=self.cfg.get("primary_style")
            if self.attack_active>0 and self.attack_kind=="secondary":
                if self.char_id=="happidoh":style="bow" if self.cfg.get("secondary_style")=="ricochet" else None
                elif self.char_id=="liana":style="bow"
                elif self.char_id=="neria":style="staff_spin" if self.cfg.get("secondary_style")=="staff_spin" else "staff_melee"
                elif self.cfg.get("secondary_style")=="fireball":style="fireball"
                else:style=None
            if self.bow_elapsed is not None:
                from bow_motion import frame
                state,time=self.bow_base();facing=self.attack_facing
                spr=get_assets().armed_hero(self.char_id,facing,state,self.anim_t,time,"bow",frame(self.bow_elapsed))
            else:
                spr=get_assets().armed_hero(self.char_id,facing,state,self.anim_t,time,style) if style else make_oleake_sprite(self.char_id, facing, state, self.anim_t, time)
        draw_x = self.rect.centerx - int(round(cam_x)) - spr.get_width()//2
        draw_y = self.rect.bottom - get_assets().hero_ground_y(self.char_id)-round(cam_y)
        if self.on_ground:
            shadow=contact_shadow(self.rect.width)
            surf.blit(shadow,(self.rect.centerx-round(cam_x)-shadow.get_width()//2,
                              self.rect.bottom-round(cam_y)-shadow.get_height()//2))
        surf.blit(spr, (draw_x, draw_y))
        cx = self.rect.centerx - int(round(cam_x))
        cy = self.rect.centery-round(cam_y)
        if self.blocking or self.guard_flash > 0:
            fx = pygame.Surface((76, 90), pygame.SRCALPHA)
            col = (245, 211, 120, 220) if self.guard_flash > 0 else (154, 210, 209, 130)
            pygame.draw.arc(fx, col, (4, 4, 68, 82), -1.12, 1.12, 4)
            if self.facing < 0:
                fx = pygame.transform.flip(fx, True, False)
            surf.blit(fx, (cx - 38, cy - 45))
        if self.melee_hitbox and self.attack_kind=="secondary" and self.cfg.get("secondary_style") in ("staff_spin","shield_sweep"):
            w=self.melee_hitbox.width
            fx=pygame.Surface((w,82),pygame.SRCALPHA)
            phase=max(0.,min(1.,1-self.attack_active/(.38 if self.cfg.get("secondary_style")=="staff_spin" else .26)))
            pygame.draw.ellipse(fx,(236,194,114,125),(2,6,w-4,70),2)
            pygame.draw.arc(fx,(255,222,155,230),(2,6,w-4,70),phase*6.28,phase*6.28+3.0,5)
            surf.blit(fx,(cx-w//2,cy-41))
        elif self.melee_hitbox and (self.attack_kind == "secondary" or self.combo_step == 3):
            w = self.attack_range + 34
            fx = pygame.Surface((w, 94), pygame.SRCALPHA)
            if self.char_id=="forty" and self.attack_kind=="secondary":
                # Investida de impacto, em vez de arco de corte/halo de guarda.
                for j in range(3):
                    x=w-9-j*13
                    pygame.draw.lines(fx,(245,186,93,205-j*45),False,[(x-12,20),(x,47),(x-12,73)],max(2,5-j))
            else:pygame.draw.arc(fx, (243, 204, 109, 185), (0, 4, w, 86), -.95, 1.1, 5)
            if self.attack_facing < 0:
                fx = pygame.transform.flip(fx, True, False)
            surf.blit(fx, (cx - 15 if self.attack_facing > 0 else cx - w + 15, cy - 47))


@lru_cache(maxsize=16)
def contact_shadow(width):
    shade=pygame.Surface((width+8,10),pygame.SRCALPHA)
    pygame.draw.ellipse(shade,(20,18,20,38),shade.get_rect())
    pygame.draw.ellipse(shade,(20,18,20,28),shade.get_rect().inflate(-10,-4))
    return shade


@lru_cache(maxsize=112)
def scaled_enemy_sprite(sprite,factor,vertical_factor=None):
    if vertical_factor is None:vertical_factor=factor
    return pygame.transform.smoothscale(sprite,(round(sprite.get_width()*factor*.85),round(sprite.get_height()*vertical_factor)))


class Enemy:
    """IA reativa com escalonamento de dificuldade, knockback, arqueiros e chefe de 2 fases."""
    def __init__(self, kind, x, y, patrol_left, patrol_right, diff=None,boss_spec=None):
        self.kind = kind
        self.archetype = archetype(kind)
        self.visual_height=standing_height(kind,x,patrol_left)
        self.stature=self.visual_height/NOGARD_RIG_HEIGHT[self.archetype] if self.visual_height is not None else 1.
        self.veteran=False
        self.phenotype=(int(x)//37+int(patrol_left)//113)%4
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        diff = diff or {"hp": 1.0, "spd": 1.0, "dmg": 1.0, "windup": 1.0}
        self.level=diff.get("level",1)
        self.boss_spec = boss_spec
        self.boss_name = boss_spec.name if boss_spec else "Comandante de Nogard"
        self.windup_mult = diff["windup"] * (boss_spec.windup if boss_spec else 1)
        profile = PROFILES[kind]
        w, h, hp, spd, dmg, pts = (profile.width,profile.height,profile.hp,profile.speed,profile.damage,profile.points)
        hp = int(round(hp * diff["hp"] * (boss_spec.hp if boss_spec else 1)))
        spd = spd * diff["spd"]
        dmg = int(round(dmg * diff["dmg"]))
        self.pos_x = float(x)
        self.rect = pygame.Rect(x, y, w, h)
        self.hp = hp
        self.max_hp = hp
        self.speed = spd
        self.dmg = dmg
        self.pts = pts
        self.facing = -1
        self.anim_t = 0.0
        self.state_t = 0.0
        self.gait_phase = 0.0
        self.gait_facing = self.facing
        self.gait_moving = False
        self.hit_flash = 0.0
        self.knockback_vx = 0.0
        self.shoot_cd = 1.6
        self.visual_attack_t = 0.0
        self.ai_state = "patrol"
        self.ai_timer = 0.0
        self.attack_pattern = ""
        self.attack_claimed = False
        self.pattern_index = 0
        self.attack_facing = self.facing
        self.volley_remaining = 0
        self.volley_timer = 0.0
        self.elite = False
        self.slow_timer=0.0
        self.pattern_phase = 1

    @property
    def boss_phase(self):
        if self.boss_spec and self.boss_spec.phase3_patterns and self.hp <= self.max_hp*.25:return 3
        return 2 if self.hp <= self.max_hp*.5 else 1

    def _set_state(self, state, duration=0.0):
        if self.ai_state != state:
            self.state_t = 0.0
        self.ai_state = state
        self.ai_timer = duration

    def _prepare(self, pattern, facing, duration):
        self.attack_pattern = pattern
        self.attack_facing = self.facing = facing
        self.attack_claimed = False
        self._set_state("windup", duration*self.windup_mult)

    def _update_advanced(self, dt, player, projectiles, sounds, dist, dy, direction):
        """Ataques anunciados, direção travada e recuperação vulnerável."""
        kind = self.archetype
        phase2 = kind == "nogard_boss" and self.boss_phase>=2
        phase3 = kind == "nogard_boss" and self.boss_phase==3
        self.ai_timer = max(0.0,self.ai_timer-dt)
        if self.ai_state == "windup":
            self.facing = self.attack_facing
            if self.ai_timer <= 0:
                durations = {"thrust":.24,"smash":.28,"charge":.66 if kind=="nogard_boss" else .82,
                             "sweep":.34,"shockwave":.42,"crossfire":.86,"volley":max(.65,.19*(self.boss_spec.volley if self.boss_spec else 3)+.08) if phase2 else .38}
                self._set_state("attack",durations[self.attack_pattern])
                if self.attack_pattern in ("volley","crossfire"):
                    self.volley_remaining = (self.boss_spec.volley if self.boss_spec else 3) if phase2 else 1
                    if self.attack_pattern=="crossfire":self.volley_remaining=2
                    self.volley_timer = 0.0
            return
        if self.ai_state == "attack":
            self.facing = self.attack_facing
            if self.attack_pattern == "charge":
                speed = self.boss_spec.charge if self.boss_spec else 7.0 if kind=="nogard_boss" else 8.3
                self.pos_x += self.attack_facing * speed * dt*60
            elif self.attack_pattern == "shockwave" and not self.attack_claimed:
                self.attack_claimed=True
                dirs=(-1,1) if phase2 else (self.attack_facing,)
                for direction in dirs:
                    projectiles.append(Projectile(self.rect.centerx+direction*28,self.rect.bottom-13,direction*7.0,0,self.dmg,False,(239,163,80),1.55,10))
                sounds.play("boss_roar")
            elif self.attack_pattern == "crossfire":
                # Primeira onda baixa bilateral, depois disparo alto bilateral.
                # Intervalo amplo: salto para a onda e abaixar/escudar na rajada.
                self.volley_timer-=dt
                if self.volley_remaining and self.volley_timer<=0:
                    self.volley_remaining-=1
                    low=self.volley_remaining==1
                    self.volley_timer=.54
                    for direction in (-1,1):
                        projectiles.append(Projectile(self.rect.centerx+direction*28,self.rect.bottom-(13 if low else 53),
                            direction*7.8,0,self.dmg,False,(242,132,80) if low else (213,170,238),1.65,8))
                    sounds.play("boss_roar")
            elif self.attack_pattern == "volley":
                self.volley_timer -= dt
                if self.volley_remaining and self.volley_timer <= 0:
                    self.volley_remaining -= 1
                    self.volley_timer = .19
                    projectiles.append(Projectile(self.rect.centerx+self.facing*22,self.rect.bottom-45,
                                                  self.facing*7.5,0,self.dmg,False,(246,158,78),1.9,8))
                    sounds.play("boss_roar")
            if self.ai_timer <= 0:
                self._set_state("recover", .78 if self.attack_pattern=="crossfire" else .60 if phase3 else .64 if phase2 else .92 if kind=="nogard_boss" else .83)
            return
        if self.ai_state == "recover":
            if self.ai_timer <= 0:
                self._set_state("patrol")
            return
        if self.ai_state == "guard":
            if self.ai_timer <= 0:
                if dist < 155 and dy < 85:
                    self._prepare("shockwave" if self.elite and self.pattern_index%2 else "smash",direction,.78 if self.elite else .7)
                    self.pattern_index+=1
                else:
                    self._set_state("patrol")
            return

        if dy < (100 if kind=="nogard_boss" else 78):
            if kind in ("nogard_lancer","nogard_boarder") and dist < (150 if self.kind=="nogard_halberdier" else 120):
                self._prepare("thrust",direction,.72 if self.kind=="nogard_halberdier" else .42 if kind=="nogard_boarder" else .50)
                return
            if kind == "nogard_heavy" and dist < 125:
                self.facing = direction
                self._set_state("guard",.92 if self.kind=="nogard_shieldbearer" else .55)
                return
            if kind == "nogard_cavalry" and dist < 350:
                self._prepare("charge",direction,.68)
                return
            if kind == "nogard_boss" and dist < 610:
                if self.boss_spec and self.boss_spec.phase3_patterns and self.pattern_phase!=self.boss_phase:
                    self.pattern_phase=self.boss_phase;self.pattern_index=0
                patterns = (self.boss_spec.phase3_patterns if phase3 else self.boss_spec.phase2_patterns if phase2 else self.boss_spec.patterns) if self.boss_spec else ("sweep","volley","charge")
                pattern = patterns[self.pattern_index%len(patterns)]
                # A varredura só é iniciada perto do jogador; não desperdiçar
                # a aproximação, nem causar dano passivo ao persegui-lo.
                if pattern == "sweep" and dist > 130:
                    self.facing = direction
                    self._set_state("chase")
                    self.pos_x += direction*self.speed*(1.25 if phase2 else 1)*dt*60
                    return
                self.pattern_index += 1
                self._prepare(pattern,direction, 1.15 if pattern=="crossfire" else (.58 if phase2 else .78) if pattern!="charge" else (.68 if phase2 else .90))
                return
            if dist < 400:
                self.facing = direction
        self._set_state("patrol")
        self.pos_x += self.facing*self.speed*dt*60

    def update(self, dt, player, projectiles, sounds):
        if self.hit_flash > 0:
            self.hit_flash -= dt
        self.anim_t += dt * 6
        self.visual_attack_t = max(0.0, self.visual_attack_t - dt)
        previous_state = self.ai_state
        gait_origin = self.pos_x

        if abs(self.knockback_vx) > 0.1:
            self.pos_x += self.knockback_vx * dt * 60
            self.knockback_vx *= (0.84 ** (dt * 60))
        else:
            self.knockback_vx = 0.0

        movement_origin=self.pos_x
        self.slow_timer=max(0.,self.slow_timer-dt)
        dx = player.rect.centerx - self.rect.centerx
        dy = abs(player.rect.centery - self.rect.centery)
        dist = abs(dx)
        dir_to_player = 1 if dx >= 0 else -1

        if self.archetype in ADVANCED:
            self._update_advanced(dt, player, projectiles, sounds, dist, dy, dir_to_player)
        elif self.archetype in ("nogard_archer","nogard_mariner"):
            self.shoot_cd = max(0.0,self.shoot_cd-dt)
            self.ai_timer -= dt
            if self.ai_state == "windup":
                if self.ai_timer <= 0:
                    self._set_state("attack",.25)
                    self.visual_attack_t = .25
                    marksman=self.kind=="nogard_marksman"
                    slinger=self.kind=="nogard_slinger"
                    self.shoot_cd = (2.1 if marksman else 1.85 if slinger else 1.2 if self.kind=="nogard_mariner" else 1.55)*self.windup_mult
                    shot=Projectile(self.rect.centerx+self.facing*16,self.rect.centery-8,self.facing*(10.8 if marksman else 6.4 if slinger else 7.8),-5.6 if slinger else 0,self.dmg,False,(174,157,135) if slinger else (242,198,72),1.8 if marksman else 1.6,7 if slinger else 5)
                    if slinger:shot.gravity=.23
                    if marksman:shot.visual_style="arrow"
                    projectiles.append(shot)
                    sounds.play("dart")
            elif self.ai_state == "attack":
                if self.ai_timer <= 0:self._set_state("recover",.35)
            elif self.ai_state == "recover":
                if self.ai_timer <= 0:self._set_state("patrol")
            elif dist < (650 if self.kind=="nogard_marksman" else 480) and dy < (165 if self.kind=="nogard_slinger" else 100) and self.shoot_cd <= 0:
                self.facing = dir_to_player
                self._set_state("windup",(.76 if self.kind=="nogard_marksman" else .68 if self.kind=="nogard_slinger" else .50)*self.windup_mult)
            else:
                self.facing = dir_to_player if dist < 520 else self.facing
                self.pos_x += self.facing*self.speed*.6*dt*60
        else:
            if self.ai_timer > 0:
                self.ai_timer -= dt

            if self.ai_state == "patrol":
                self.pos_x += self.facing * self.speed * dt * 60
                if dist < 270 and dy < 110:
                    self.facing = dir_to_player
                    if self.archetype == "nogard_guard":
                        self.ai_state = "guard"
                        self.ai_timer = 0.85 * self.windup_mult
                    else:
                        self.ai_state = "windup"
                        self.ai_timer = (.30 if self.kind=="wolf_runner" else .70 if self.kind=="scorpion_armored" else .35 if self.kind=="nogard_skirmisher" else .44) * self.windup_mult
            elif self.ai_state == "guard":
                self.facing = dir_to_player
                if dist < 95:
                    self.pos_x -= dir_to_player * (self.speed * 0.45) * dt * 60
                if self.ai_timer <= 0:
                    self.ai_state = "windup"
                    self.ai_timer = 0.38 * self.windup_mult
            elif self.ai_state == "windup":
                self.facing = dir_to_player
                if self.ai_timer <= 0:
                    self.ai_state = "attack"
                    self.ai_timer = .32 if self.kind=="nogard_skirmisher" else .42
            elif self.ai_state == "attack":
                self.pos_x += self.facing * (self.speed * 2.2) * dt * 60
                if self.ai_timer <= 0:
                    self.ai_state = "retreat"
                    self.ai_timer = .85 if self.kind in ("wolf_runner","nogard_skirmisher","scorpion_armored") else .55
            elif self.ai_state == "retreat":
                self.pos_x -= self.facing * (self.speed * 1.1) * dt * 60
                if self.ai_timer <= 0:
                    self.ai_state = "patrol"

        if self.slow_timer>0 and self.kind!="nogard_boss":
            self.pos_x=movement_origin+(self.pos_x-movement_origin)*.62
        self.rect.x = round(self.pos_x)
        if self.rect.left <= self.patrol_left:
            self.rect.left = self.patrol_left
            self.pos_x = float(self.rect.x)
            if (self.archetype in ADVANCED or self.archetype in ("nogard_archer","nogard_mariner")) and self.ai_state in ("windup","attack","recover"):
                if self.ai_state == "attack" and self.attack_pattern == "charge":self._set_state("recover",.83)
            else:
                self.facing = 1
                if self.ai_state in ("retreat","attack"):self._set_state("patrol")
        elif self.rect.right >= self.patrol_right:
            self.rect.right = self.patrol_right
            self.pos_x = float(self.rect.x)
            if (self.archetype in ADVANCED or self.archetype in ("nogard_archer","nogard_mariner")) and self.ai_state in ("windup","attack","recover"):
                if self.ai_state == "attack" and self.attack_pattern == "charge":self._set_state("recover",.83)
            else:
                self.facing = -1
                if self.ai_state in ("retreat","attack"):self._set_state("patrol")
        self.state_t = self.state_t + dt if self.ai_state == previous_state else 0.0
        dx=self.pos_x-gait_origin
        gait_state=("guard_walk" if self.ai_state=="guard" and self.visual_height is not None
                    else self.ai_state)
        self.gait_moving=bool(gait_state in GAIT_STATES and abs(dx)>.05)
        if self.gait_moving:
            # A trajetória é em pixels do rig; a largura renderizada
            # dos Nogards é escalada pela estatura, não pela hitbox.
            scale=self.stature*.85 if self.visual_height is not None else 1.
            self.gait_phase=advance_phase(self.archetype,gait_state,self.gait_phase,dx,self.facing,self.gait_facing,scale)
            self.gait_facing=self.facing

    @property
    def deals_contact_damage(self):
        return self.ai_state == "attack" and self.archetype not in ("nogard_archer","nogard_mariner") and self.attack_pattern not in ("volley","shockwave","crossfire")

    @property
    def attack_rect(self):
        if not self.deals_contact_damage:
            return None
        if self.archetype not in ADVANCED:
            return self.rect
        reach = {"thrust":102 if self.kind=="nogard_halberdier" else 68,"smash":64,"charge":24,"sweep":66}.get(self.attack_pattern,0)
        if self.attack_pattern == "charge":
            r = self.rect.copy()
            r.width += reach
            if self.attack_facing < 0:r.x -= reach
            return r
        # Golpes frontais podem ser evitados por distância ou salto.
        x = self.rect.centerx if self.attack_facing > 0 else self.rect.centerx-self.rect.width//2-reach
        return pygame.Rect(x,self.rect.bottom-60,self.rect.width//2+reach,49)

    def claim_player_hit(self, player):
        hitbox = self.attack_rect
        if hitbox is None or not hitbox.colliderect(player.rect):
            return False
        if self.archetype in ADVANCED:
            if self.attack_claimed:return False
            self.attack_claimed = True
        return True

    def take_damage(self, dmg, knock_dir=0, knock_strength=4.5, break_guard=False):
        front = not knock_dir or knock_dir*self.facing < 0
        if not break_guard and self.ai_state == "guard" and front and self.archetype in ("nogard_guard","nogard_heavy"):
            dmg = max(4,int(dmg*(.23 if self.kind=="nogard_shieldbearer" else .35 if self.archetype=="nogard_heavy" else .45)))
        elif self.kind=="scorpion_armored" and front and self.ai_state=="windup" and not break_guard:
            dmg=max(4,int(dmg*.55))
        self.hp = max(0,self.hp-dmg)
        self.hit_flash = .14
        if self.kind != "nogard_boss":
            resistance = .35 if self.archetype=="nogard_heavy" and self.ai_state!="recover" else .55 if self.kind=="nogard_cavalry" and self.ai_state=="attack" else 1.0
            self.knockback_vx = knock_dir*knock_strength*resistance
        return self.hp <= 0

    def visual_vertical_scale(self,boss_stage=None):
        """Mantém a referência de altura corporal com uma cabeça humana menor."""
        from character_art import humanoid_nogard_face
        if self.visual_height is not None and humanoid_nogard_face(self.phenotype,boss_stage):
            return self.visual_height/NOGARD_HUMANOID_RIG_HEIGHT[self.archetype]
        return self.stature

    def draw(self, surf, cam_x, cam_y=0):
        visual_state = "attack" if self.visual_attack_t > 0 else self.ai_state
        if self.kind == "nogard_boss" and self.ai_state in ("windup","attack"):
            visual_state = self.ai_state+"_"+("sweep" if self.attack_pattern=="shockwave" else "volley" if self.attack_pattern=="crossfire" else self.attack_pattern)
        elif self.ai_state == "recover" and self.archetype not in ADVANCED:
            visual_state = "retreat"
        visual_time = .25 - self.visual_attack_t if self.visual_attack_t > 0 else self.state_t
        if visual_state=="guard" and self.gait_moving and self.visual_height is not None:
            visual_state="guard_walk"
        if visual_state in ("patrol","chase","retreat") and not self.gait_moving:
            visual_state = "idle"
        boss_stage = next((stage for stage,spec in BOSSES.items() if spec == self.boss_spec),None) if self.boss_spec else None
        visual_kind={"nogard_boarder":"nogard_lancer","nogard_mariner":"nogard_archer","camouflage_guard":"nogard_scout"}.get(self.archetype,self.archetype)
        if visual_state in GAIT_STATES:
            visual_time = get_assets().gait_time(visual_kind,visual_state,self.gait_phase,"enemy")
        spr = (get_assets().boss(boss_stage,self.facing,visual_state,visual_time,self.phenotype) if boss_stage
               else make_enemy_sprite(visual_kind, self.facing, int(self.anim_t) % 2, visual_state, visual_time,self.phenotype if self.kind.startswith("nogard") or self.kind=="camouflage_guard" else None))
        vertical_scale=self.visual_vertical_scale(boss_stage)
        if self.stature!=1.:
            spr=scaled_enemy_sprite(spr,self.stature,vertical_scale)
        if self.hit_flash > 0:
            spr = damage_flash(spr)
        ground_y = get_assets().enemy_ground_y(visual_kind)
        if ground_y is not None:
            ground_y=round(ground_y*vertical_scale)
            # Cada silhueta tem uma âncora de pés/patas, inclusive em escala.
            x = self.rect.centerx - int(round(cam_x)) - spr.get_width()//2
            y = self.rect.bottom - ground_y-round(cam_y)
        else:
            x = self.rect.x - int(round(cam_x)) - 6
            y = self.rect.y - 6-round(cam_y)
        shadow=contact_shadow(self.rect.width)
        surf.blit(shadow,(self.rect.centerx-round(cam_x)-shadow.get_width()//2,
                          self.rect.bottom-round(cam_y)-shadow.get_height()//2))
        surf.blit(spr, (x, y))
        visual_top=self.rect.bottom-self.visual_height if self.visual_height is not None else self.rect.top

        if self.kind in ("nogard_boarder","nogard_mariner"):
            cx=self.rect.centerx-round(cam_x); cy=visual_top-round(cam_y)+25
            pygame.draw.line(surf,(54,45,38),(cx-13,cy-6),(cx+13,cy+3),5)
            pygame.draw.line(surf,(87,201,181) if self.kind=="nogard_boarder" else (223,179,88),(cx-13,cy-6),(cx+13,cy+3),3)
        if self.kind in VARIANTS:
            # Faixa no equipamento/carapaça, sem modificar o rig nem a silhueta.
            cx=self.rect.centerx-round(cam_x);cy=visual_top-round(cam_y)+(29 if self.visual_height else 15)
            pygame.draw.line(surf,(50,45,38),(cx-10,cy-4),(cx+10,cy+2),5)
            pygame.draw.line(surf,VARIANTS[self.kind][1],(cx-10,cy-4),(cx+10,cy+2),3)
        if self.elite or self.veteran:
            cx=self.rect.centerx-round(cam_x);cy=visual_top-round(cam_y)+23
            pygame.draw.polygon(surf,(229,190,100),[(cx,cy-5),(cx+5,cy),(cx,cy+5),(cx-5,cy)])
        if self.ai_state == "windup":
            cx = self.rect.centerx-int(round(cam_x))
            pygame.draw.circle(surf,GOLD,(cx,visual_top-16-round(cam_y)),6)
            if self.archetype in ADVANCED:
                distance = {"thrust":102 if self.kind=="nogard_halberdier" else 68,"smash":64,"sweep":66,"charge":190,"volley":120,"shockwave":210,"crossfire":210}.get(self.attack_pattern,50)
                tip = cx+self.attack_facing*distance
                y = self.rect.bottom-5-round(cam_y)
                pygame.draw.line(surf,(211,157,73),(cx,y),(tip,y),2)
                pygame.draw.polygon(surf,GOLD,[(tip,y),(tip-self.attack_facing*8,y-4),(tip-self.attack_facing*8,y+4)])

        if self.hp < self.max_hp:
            bw = self.rect.width + 10
            bx = self.rect.x - int(round(cam_x)) - 5
            by = visual_top - 12-round(cam_y)
            pygame.draw.rect(surf, (30, 26, 26), (bx, by, bw, 6))
            pygame.draw.rect(surf, RED, (bx + 1, by + 1, int((bw - 2) * max(0, self.hp / self.max_hp)), 4))
