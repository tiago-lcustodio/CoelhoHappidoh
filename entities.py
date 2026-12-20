# -*- coding: utf-8 -*-
"""Entidades v7: clima variado por bioma, plataformas móveis/que caem,
rochas que despencam, checkpoint, knockback e IA com dificuldade escalonada."""

import math
import random
import pygame
from constants import GRAVITY, MAX_FALL, CHARACTERS, WHITE, RED, GOLD
from assets import make_oleake_sprite, make_enemy_sprite, get_assets
import forest_art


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

    def draw(self, surf, font, cam_x):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        txt = font.render(self.text, True, self.color)
        txt.set_alpha(alpha)
        shadow = font.render(self.text, True, (18, 16, 14))
        shadow.set_alpha(alpha)
        sx = int(round(self.x - cam_x)) - txt.get_width() // 2
        sy = int(round(self.y))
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

    def draw(self, surf, cam_x):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.size, self.size), self.size)
        surf.blit(s, (self.x - int(round(cam_x)) - self.size, self.y - self.size))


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
        s = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha // 3), (self.radius * 2, self.radius * 2), self.radius * 2)
        pygame.draw.circle(s, (*self.color, alpha), (self.radius * 2, self.radius * 2), self.radius)
        surf.blit(s, (int(self.x) - self.radius * 2, int(self.y) - self.radius * 2))


class WeatherSystem:
    """Alterna fenômenos atmosféricos coerentes com cada bioma."""
    MODES = {
        "deep_forest": ["clear", "rain", "fog"],
        "meadow": ["clear", "leaves", "rain"],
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
        self.target = 0.0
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

    def draw(self, surf):
        if self.intensity <= 0.02 and self.flash_alpha <= 0:
            return
        ov = pygame.Surface((self.w, self.h), pygame.SRCALPHA)

        if self.mode in ("rain", "storm"):
            ov.fill((18, 28, 42, int((78 if self.mode == "storm" else 48) * self.intensity)))
            active = int(len(self.drops) * self.intensity)
            col = (196, 218, 238, int(145 * self.intensity))
            for i in range(active):
                x, y, ln = self.drops[i]
                pygame.draw.line(ov, col, (int(x), int(y)), (int(x - ln * 0.35), int(y + ln)), 1)
        elif self.mode == "fog" and self.theme == "deep_forest" and forest_art.available():
            forest_art.draw_weather_fog(ov,self.intensity,self.visual_t)
        elif self.mode == "fog":
            fog_col = (26, 24, 34) if self.theme == "dark_castle" else (186, 206, 198)
            for i in range(3):
                h_band = 150 + i * 70
                alpha = int((42 - i * 10) * self.intensity)
                pygame.draw.rect(ov, (*fog_col, alpha), (0, self.h - h_band, self.w, h_band))
        elif self.mode == "sandstorm":
            ov.fill((214, 152, 74, int(74 * self.intensity)))
            active = int(len(self.drops) * 0.7 * self.intensity)
            col = (238, 192, 118, int(125 * self.intensity))
            for i in range(active):
                x, y, ln = self.drops[i]
                pygame.draw.line(ov, col, (int(x), int(y)), (int(x - ln * 2.2), int(y + 2)), 2)
        elif self.mode == "wind":
            ov.fill((236, 196, 134, int(24 * self.intensity)))
        elif self.mode == "leaves":
            for lf in self.leaves:
                pygame.draw.ellipse(ov, (*lf[3], int(210 * self.intensity)), (int(lf[0]), int(lf[1]), 9, 5))
        elif self.mode == "spray":
            pygame.draw.rect(ov, (196, 224, 242, int(52 * self.intensity)), (0, self.h - 140, self.w, 140))
        elif self.mode == "embers":
            ov.fill((38, 18, 16, int(36 * self.intensity)))
            for em in self.embers:
                pygame.draw.circle(ov, (255, 148, 52, int(205 * self.intensity)), (int(em[0]), int(em[1])), 2)

        if self.flash_alpha > 0:
            ov.fill((245, 248, 255, int(min(180, self.flash_alpha))))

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
            if self.rect.y > 900:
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
            if self.rect.y > 820:
                self.state = "gone"
                self.timer = 4.0
        elif self.state == "gone":
            self.timer -= dt
            if self.timer <= 0:
                self.rect.y = self.home_y
                self.vy = 0.0
                self.state = "idle"

    def draw(self, surf, cam_x):
        if self.state == "gone":
            return
        dx = random.choice([-2, 2]) if self.state == "warn" else 0
        cx = self.rect.centerx - int(round(cam_x)) + dx
        cy = self.rect.centery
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

    def update(self, dt, platforms):
        self.pos_x += self.vx * dt * 60
        self.pos_y += self.vy * dt * 60
        self.rect.centerx = round(self.pos_x)
        self.rect.centery = round(self.pos_y)
        self.life -= dt
        for p in platforms:
            if self.rect.colliderect(p):
                self.life = 0
                break

    def draw(self, surf, cam_x):
        cx = self.rect.centerx - int(round(cam_x))
        cy = self.rect.centery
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

    def draw(self, surf, cam_x):
        if self.collected:
            return
        x = self.rect.x - int(round(cam_x))
        y = self.rect.y
        glow = pygame.Surface((38, 38), pygame.SRCALPHA)
        gcol = (242, 206, 102, 52) if self.kind == "scroll" else (228, 86, 92, 52)
        pygame.draw.circle(glow, gcol, (19, 19), 16)
        surf.blit(glow, (x - 8, y - 8))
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

    def __init__(self, char_id, x, y):
        self.char_id = char_id
        self.cfg = CHARACTERS[char_id]
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.rect = pygame.Rect(int(x), int(y), 40, self.STAND_H)
        self.vx = 0.0
        self.vy = 0.0
        self.facing = 1
        self.on_ground = False
        self.just_landed = False
        self.crouching = False
        self.jumps_left = self.cfg["max_jumps"]
        self.hp = self.cfg["hp"]
        self.max_hp = self.cfg["hp"]
        self.attack_timer = 0.0
        self.attack_active = 0.0
        self.dash_timer = 0.0
        self.dash_cd = 0.0
        self.dash_max_cd = 0.68 if char_id == "happidoh" else 0.90
        self.invuln = 0.0
        self.knockback_vx = 0.0
        self.blocking = False
        self.anim_t = 0.0
        self.state_t = 0.0
        self.idle_time = 0.0
        self.step_dust_cd = 0.0
        self.state = "idle"
        self.score = 0
        self.scrolls = 0
        self.melee_hitbox = None
        self.melee_targets = set()
        self.riding_platform = None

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

    def update(self, dt, keys, mouse_buttons, solid_platforms, moving_plats, crumble_plats, wind_push, sounds):
        self.anim_t += dt
        previous_state = self.state
        self.just_landed = False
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

        if self.attack_timer > 0:
            self.attack_timer -= dt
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

        want_crouch = (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.on_ground and self.dash_timer <= 0
        if want_crouch and not self.crouching:
            bottom = self.rect.bottom
            self.crouching = True
            self.rect.height = self.CROUCH_H
            self.rect.bottom = bottom
            self.pos_y = float(self.rect.y)
        elif not want_crouch and self.crouching:
            self._try_stand(all_rects)

        self.blocking = (self.char_id == "forty" and (mouse_buttons[2] or keys[pygame.K_LSHIFT]))

        move_x = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x -= 1.0
            self.facing = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x += 1.0
            self.facing = 1

        if self.dash_timer > 0:
            self.vx = self.facing * (self.cfg["speed"] * 2.15)
        elif self.crouching:
            self.vx = move_x * (self.cfg["speed"] * 0.40)
        elif self.blocking:
            self.vx = move_x * (self.cfg["speed"] * 0.45)
        else:
            self.vx = move_x * self.cfg["speed"]

        env_push = 0.0 if (self.crouching or self.blocking) else wind_push
        total_vx = self.vx + self.knockback_vx + env_push
        self.vy = min(MAX_FALL, self.vy + GRAVITY * dt * 60)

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

        if self.attack_active > 0 and self.cfg["attack_type"] != "ranged":
            rng = self.cfg["attack_range"]
            if self.facing > 0:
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
            self.state = "idle_front" if self.idle_time > 2.4 else "idle"
        self.state_t = self.state_t + dt if self.state == previous_state else 0.0

    def try_jump(self, sounds, platforms=()):
        if self.jumps_left > 0:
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

    def try_special(self, sounds):
        if self.char_id == "forty":
            return False
        if self.dash_cd <= 0:
            self.dash_timer = 0.16
            self.dash_cd = self.dash_max_cd
            self.invuln = max(self.invuln, 0.20)
            self.idle_time = 0.0
            sounds.play("dash")
            return True
        return False

    def try_attack(self, projectiles, sounds):
        if self.attack_timer > 0:
            return False
        self.attack_timer = self.cfg["attack_cd"]
        self.melee_targets.clear()
        self.idle_time = 0.0
        if self.cfg["attack_type"] == "ranged":
            px = self.rect.centerx + self.facing * 24
            py = self.rect.centery - 4
            projectiles.append(Projectile(px, py, self.facing * 11.4, 0, self.cfg["attack_dmg"], True, (112, 198, 255), 0.85, 6))
            sounds.play("dart")
            self.attack_active = 0.14
        elif self.cfg["attack_type"] == "melee_heavy":
            self.attack_active = 0.20
            sounds.play("heavy")
        else:
            self.attack_active = 0.16
            sounds.play("attack")
        return True

    def take_damage(self, amount, sounds, source_x=None):
        if self.invuln > 0:
            return False
        red = self.cfg["defense"]
        if self.blocking:
            red = min(0.82, red + 0.35)
        dmg = max(3, int(round(amount * (1.0 - red))))
        self.hp = max(0, self.hp - dmg)
        self.invuln = 0.72
        self.vy = -6.0
        if source_x is not None:
            self.knockback_vx = 5.5 if self.rect.centerx >= source_x else -5.5
        self.idle_time = 0.0
        sounds.play("hurt")
        return True

    def draw(self, surf, cam_x):
        if self.invuln > 0 and int(self.invuln * 20) % 2 == 0:
            return
        spr = make_oleake_sprite(self.char_id, self.facing, self.state, self.anim_t, self.state_t)
        draw_x = self.rect.centerx - int(round(cam_x)) - 56
        draw_y = self.rect.bottom - 90
        surf.blit(spr, (draw_x, draw_y))


class Enemy:
    """IA reativa com escalonamento de dificuldade, knockback, arqueiros e chefe de 2 fases."""
    def __init__(self, kind, x, y, patrol_left, patrol_right, diff=None):
        self.kind = kind
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        diff = diff or {"hp": 1.0, "spd": 1.0, "dmg": 1.0, "windup": 1.0}
        self.windup_mult = diff["windup"]
        stats = {
            "wolf": (46, 34, 42, 2.0, 14, 150),
            "scorpion": (44, 30, 36, 1.5, 12, 140),
            "nogard_scout": (44, 64, 65, 2.2, 18, 240),
            "nogard_archer": (44, 64, 58, 1.4, 16, 280),
            "nogard_guard": (48, 68, 105, 1.6, 22, 320),
            "nogard_boss": (68, 90, 460, 2.3, 28, 2500),
        }
        w, h, hp, spd, dmg, pts = stats[kind]
        hp = int(round(hp * diff["hp"]))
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
        self.hit_flash = 0.0
        self.knockback_vx = 0.0
        self.shoot_cd = 1.6
        self.ai_state = "patrol"
        self.ai_timer = 0.0

    def update(self, dt, player, projectiles, sounds):
        if self.hit_flash > 0:
            self.hit_flash -= dt
        self.anim_t += dt * 6
        previous_state = self.ai_state

        if abs(self.knockback_vx) > 0.1:
            self.pos_x += self.knockback_vx * dt * 60
            self.knockback_vx *= (0.84 ** (dt * 60))
        else:
            self.knockback_vx = 0.0

        dx = player.rect.centerx - self.rect.centerx
        dy = abs(player.rect.centery - self.rect.centery)
        dist = abs(dx)
        dir_to_player = 1 if dx >= 0 else -1

        if self.kind == "nogard_boss":
            phase2 = self.hp <= self.max_hp * 0.5
            spd_mult = 1.35 if phase2 else 0.9
            self.ai_state = "chase" if dist < 720 else "patrol"
            self.facing = dir_to_player if dist < 720 else self.facing
            self.pos_x += self.facing * self.speed * spd_mult * dt * 60
            self.shoot_cd -= dt
            if self.shoot_cd <= 0 and dist < 720:
                self.shoot_cd = 1.05 if phase2 else 1.65
                col = (255, 72, 48) if phase2 else (255, 138, 48)
                projectiles.append(Projectile(self.rect.centerx, self.rect.centery - 10, dir_to_player * (8.6 if phase2 else 7.2), 0, self.dmg, False, col, 2.0, 9))
                sounds.play("boss_roar")
        elif self.kind == "nogard_archer":
            self.facing = dir_to_player if dist < 520 else self.facing
            self.shoot_cd -= dt
            if dist < 480 and dy < 160 and self.shoot_cd <= 0:
                self.shoot_cd = 2.0 * self.windup_mult
                self.ai_state = "attack"
                projectiles.append(Projectile(self.rect.centerx + dir_to_player * 16, self.rect.centery - 8, dir_to_player * 7.8, 0, self.dmg, False, (242, 198, 72), 1.6, 5))
                sounds.play("dart")
            else:
                self.ai_state = "patrol"
                self.pos_x += self.facing * (self.speed * 0.6) * dt * 60
        else:
            if self.ai_timer > 0:
                self.ai_timer -= dt

            if self.ai_state == "patrol":
                self.pos_x += self.facing * self.speed * dt * 60
                if dist < 270 and dy < 110:
                    self.facing = dir_to_player
                    if self.kind == "nogard_guard":
                        self.ai_state = "guard"
                        self.ai_timer = 0.85 * self.windup_mult
                    else:
                        self.ai_state = "windup"
                        self.ai_timer = 0.44 * self.windup_mult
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
                    self.ai_timer = 0.42
            elif self.ai_state == "attack":
                self.pos_x += self.facing * (self.speed * 2.2) * dt * 60
                if self.ai_timer <= 0:
                    self.ai_state = "retreat"
                    self.ai_timer = 0.55
            elif self.ai_state == "retreat":
                self.pos_x -= self.facing * (self.speed * 1.1) * dt * 60
                if self.ai_timer <= 0:
                    self.ai_state = "patrol"

        self.rect.x = round(self.pos_x)
        if self.rect.left <= self.patrol_left:
            self.rect.left = self.patrol_left
            self.pos_x = float(self.rect.x)
            self.facing = 1
            if self.ai_state in ("retreat", "attack"):
                self.ai_state = "patrol"
        elif self.rect.right >= self.patrol_right:
            self.rect.right = self.patrol_right
            self.pos_x = float(self.rect.x)
            self.facing = -1
            if self.ai_state in ("retreat", "attack"):
                self.ai_state = "patrol"
        self.state_t = self.state_t + dt if self.ai_state == previous_state else 0.0

    @property
    def deals_contact_damage(self):
        # Arqueiros atacam à distância; chefe mantém ameaça por contato
        # durante perseguição. Outros só ferem durante o golpe ativo.
        return (self.ai_state == "chase" if self.kind == "nogard_boss"
                else self.kind != "nogard_archer" and self.ai_state == "attack")

    def take_damage(self, dmg, knock_dir=0):
        if self.kind == "nogard_guard" and self.ai_state == "guard":
            dmg = max(4, int(dmg * 0.45))
        self.hp = max(0, self.hp - dmg)
        self.hit_flash = 0.14
        if self.kind != "nogard_boss":
            self.knockback_vx = knock_dir * 4.5
        return self.hp <= 0

    def draw(self, surf, cam_x):
        spr = make_enemy_sprite(self.kind, self.facing, int(self.anim_t) % 2, self.ai_state, self.state_t)
        if self.hit_flash > 0:
            flash = spr.copy()
            flash.fill((255, 255, 255, 160), special_flags=pygame.BLEND_RGBA_ADD)
            spr = flash
        if "enemy:"+self.kind in get_assets().actors:
            # O canvas inclui espaço para a lança sem ampliar a hitbox.
            x = self.rect.centerx - int(round(cam_x)) - spr.get_width()//2
            y = self.rect.bottom - 79
        else:
            x = self.rect.x - int(round(cam_x)) - 6
            y = self.rect.y - 6
        surf.blit(spr, (x, y))

        if self.ai_state == "windup":
            pygame.draw.circle(surf, GOLD, (self.rect.centerx - int(round(cam_x)), self.rect.y - 20), 6)

        if self.hp < self.max_hp:
            bw = self.rect.width + 10
            bx = self.rect.x - int(round(cam_x)) - 5
            by = self.rect.y - 12
            pygame.draw.rect(surf, (30, 26, 26), (bx, by, bw, 6))
            pygame.draw.rect(surf, RED, (bx + 1, by + 1, int((bw - 2) * max(0, self.hp / self.max_hp)), 4))
