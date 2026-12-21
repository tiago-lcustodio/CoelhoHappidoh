# -*- coding: utf-8 -*-
"""Sprites ilustrados com idle de frente, respiração e poses de IA (v7)."""

import math
import pygame
from constants import CHARACTERS

OUTLINE = (24, 18, 16)


def _shade(color, delta):
    return tuple(max(0, min(255, c + delta)) for c in color)


def make_oleake_sprite(char_id, facing=1, state="idle", anim_t=0.0):
    c = CHARACTERS[char_id]
    w, h = 112, 98
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    fur = c["fur"]
    fur_d = c["fur_dark"]
    fur_l = c["fur_light"]
    hair = c["hair"]
    coat = c["coat"]
    shirt = c["shirt"]
    scarf = c["scarf"]
    accent = c["accent"]

    cx = 44

    if state == "idle_front":
        bob = round(math.sin(anim_t * 2.1) * 1.1)
        ear_sway = round(math.sin(anim_t * 1.6) * 2.2)
        look_shift = round(math.sin(anim_t * 0.9) * 1.8)
        blink = (anim_t % 3.8) > 3.62
        scarf_wave = math.sin(anim_t * 2.0) * 3.0

        pygame.draw.ellipse(surf, (0, 0, 0, 78), (cx - 17, 86, 34, 8))
        for dx in (-8, 8):
            pygame.draw.rect(surf, (46, 36, 28), (cx + dx - 5, 64, 10, 24), border_radius=3)
            pygame.draw.rect(surf, OUTLINE, (cx + dx - 5, 64, 10, 24), 2, border_radius=3)

        coat_y = 40 + bob
        coat_rect = pygame.Rect(cx - 15, coat_y, 30, 30)
        pygame.draw.rect(surf, coat, coat_rect, border_radius=6)
        pygame.draw.rect(surf, shirt, (cx - 5, coat_y + 1, 10, 20))
        pygame.draw.rect(surf, OUTLINE, coat_rect, 2, border_radius=6)

        pygame.draw.rect(surf, (62, 42, 28), (cx - 15, coat_y + 19, 30, 5))
        pygame.draw.rect(surf, accent, (cx - 4, coat_y + 18, 8, 7), border_radius=2)
        pygame.draw.rect(surf, OUTLINE, (cx - 4, coat_y + 18, 8, 7), 1, border_radius=2)

        sy = coat_y - 2
        pygame.draw.rect(surf, scarf, (cx - 13, sy, 26, 7), border_radius=3)
        tail_pts = [(cx - 8, sy + 5), (cx - 16 + round(scarf_wave * 0.6), sy + 18), (cx - 7 + round(scarf_wave * 0.4), sy + 20), (cx - 2, sy + 7)]
        pygame.draw.polygon(surf, scarf, tail_pts)
        pygame.draw.rect(surf, OUTLINE, (cx - 13, sy, 26, 7), 2, border_radius=3)

        arm_y = coat_y + 7
        pygame.draw.rect(surf, coat, (cx - 22, arm_y, 8, 16), border_radius=3)
        pygame.draw.rect(surf, OUTLINE, (cx - 22, arm_y, 8, 16), 2, border_radius=3)
        pygame.draw.rect(surf, coat, (cx + 14, arm_y, 8, 16), border_radius=3)
        pygame.draw.rect(surf, OUTLINE, (cx + 14, arm_y, 8, 16), 2, border_radius=3)

        hy = coat_y - 21
        head_box = pygame.Rect(cx - 13, hy, 26, 22)
        pygame.draw.ellipse(surf, fur, head_box)
        pygame.draw.ellipse(surf, OUTLINE, head_box, 2)
        snout = pygame.Rect(cx - 6, hy + 11, 12, 8)
        pygame.draw.ellipse(surf, fur_l, snout)
        pygame.draw.circle(surf, (78, 42, 34), (cx, hy + 13), 2)
        if blink:
            pygame.draw.line(surf, OUTLINE, (cx - 8, hy + 9), (cx - 3, hy + 9), 2)
            pygame.draw.line(surf, OUTLINE, (cx + 3, hy + 9), (cx + 8, hy + 9), 2)
        else:
            for ex in (-5, 5):
                pygame.draw.ellipse(surf, (250, 248, 242), (cx + ex - 3, hy + 6, 6, 6))
                pygame.draw.circle(surf, (28, 22, 18), (cx + ex + look_shift // 2, hy + 9), 2)
                pygame.draw.circle(surf, (255, 255, 255), (cx + ex - 1, hy + 8), 1)
        ear_l = [(cx - 10, hy + 2), (cx - 15 + ear_sway, hy - 16), (cx - 6 + ear_sway, hy - 14), (cx - 3, hy + 1)]
        ear_r = [(cx + 3, hy + 1), (cx + 6 + ear_sway, hy - 15), (cx + 15 + ear_sway, hy - 17), (cx + 10, hy + 2)]
        pygame.draw.polygon(surf, fur, ear_l)
        pygame.draw.polygon(surf, OUTLINE, ear_l, 2)
        pygame.draw.polygon(surf, fur, ear_r)
        pygame.draw.polygon(surf, OUTLINE, ear_r, 2)
        return surf

    body_bob = 0
    leg_bob = 0
    squash_y = 0
    lean = 0
    ear_tilt = 0
    scarf_wave = math.sin(anim_t * 2.0) * 2.5
    blink = False
    leg1_dx, leg1_dy = -6, 0
    leg2_dx, leg2_dy = 6, 0
    arm_extend = 0
    arm_lift = 0

    if state == "idle":
        body_bob = round(math.sin(anim_t * 1.9) * 0.9)
        ear_tilt = round(math.sin(anim_t * 1.4) * 2.0)
        scarf_wave = math.sin(anim_t * 1.8) * 3.0
        if (anim_t % 4.2) > 4.02:
            blink = True
    elif state == "walk":
        cycle = anim_t * 11.2
        body_bob = round(abs(math.sin(cycle)) * -2.6)
        lean = 5
        ear_tilt = round(-5 + math.sin(cycle) * 3.5)
        scarf_wave = -8 + math.sin(cycle * 1.2) * 5.0
        leg1_dx = round(math.sin(cycle) * 11) - 2
        leg2_dx = round(-math.sin(cycle) * 11) + 2
        leg1_dy = round(max(0, -math.cos(cycle)) * -5.0)
        leg2_dy = round(max(0, math.cos(cycle)) * -5.0)
    elif state == "climb":
        step=math.cos(anim_t*math.tau/.56)
        body_bob=round(2*(1-abs(step)))
        leg1_dy=-round(10*max(0.,step))
        leg2_dy=-round(10*max(0.,-step))
        ear_tilt=round(step*5)
    elif state == "jump":
        body_bob = -3
        leg_bob = -2
        lean = 4
        ear_tilt = -10
        scarf_wave = -12
        leg1_dx, leg1_dy = -7, -6
        leg2_dx, leg2_dy = 6, -2
        arm_lift = -5
    elif state == "fall":
        body_bob = -2
        leg_bob = -1
        lean = -2
        ear_tilt = 12
        scarf_wave = 10
        leg1_dx, leg1_dy = -8, -2
        leg2_dx, leg2_dy = 8, -4
        arm_lift = -7
    elif state == "crouch":
        squash_y = 18
        lean = 5
        ear_tilt = -14
        scarf_wave = -4
        leg1_dx, leg1_dy = -8, -2
        leg2_dx, leg2_dy = 7, -2
    elif state == "attack":
        lean = 8
        ear_tilt = -8
        scarf_wave = -11
        leg1_dx, leg1_dy = -9, 0
        leg2_dx, leg2_dy = 10, 0
        arm_extend = 11
        arm_lift = -3
    elif state == "block":
        lean = -2
        ear_tilt = -6
        leg1_dx, leg1_dy = -8, 0
        leg2_dx, leg2_dy = 8, 0
        arm_extend = 5
    elif state == "dash":
        lean = 12
        ear_tilt = -18
        scarf_wave = -18
        leg1_dx, leg1_dy = -14, -3
        leg2_dx, leg2_dy = 6, -1

    if state == "dash":
        for i in range(1, 4):
            alpha = 95 - i * 24
            trail = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.ellipse(trail, (*accent, alpha), (cx - 18 - i * 10, 32 + body_bob, 32, 46))
            surf.blit(trail, (0, 0))
        pygame.draw.line(surf, (235, 248, 255), (cx - 38, 36), (cx - 12, 36), 2)
        pygame.draw.line(surf, (235, 248, 255), (cx - 42, 54), (cx - 16, 54), 3)
        pygame.draw.line(surf, (235, 248, 255), (cx - 34, 70), (cx - 10, 70), 2)

    shadow_w = 40 if state == "crouch" else 32
    pygame.draw.ellipse(surf, (0, 0, 0, 78), (cx - shadow_w // 2, 86, shadow_w, 8))

    leg_top = 64 + leg_bob + squash_y
    leg_h = max(10, 24 - squash_y // 2)
    for dx, dy in ((leg1_dx, leg1_dy), (leg2_dx, leg2_dy)):
        lx = cx + dx - 5
        ly = leg_top + dy
        pygame.draw.rect(surf, (46, 36, 28), (lx, ly, 10, leg_h), border_radius=3)
        pygame.draw.rect(surf, OUTLINE, (lx, ly, 10, leg_h), 2, border_radius=3)

    coat_h = max(18, 30 - squash_y // 3)
    coat_y = 40 + body_bob + squash_y
    coat_x = cx - 15 + lean // 2
    coat_rect = pygame.Rect(coat_x, coat_y, 30, coat_h)
    pygame.draw.rect(surf, coat, coat_rect, border_radius=6)
    pygame.draw.rect(surf, _shade(coat, -22), (coat_x, coat_y, 11, coat_h), border_radius=5)
    pygame.draw.rect(surf, shirt, (coat_x + 10, coat_y + 1, 10, max(8, coat_h - 10)))
    pygame.draw.rect(surf, OUTLINE, coat_rect, 2, border_radius=6)

    belt_y = coat_y + coat_h - 11
    pygame.draw.rect(surf, (62, 42, 28), (coat_x, belt_y, 30, 5))
    pygame.draw.rect(surf, accent, (coat_x + 13, belt_y - 1, 7, 7), border_radius=2)
    pygame.draw.rect(surf, OUTLINE, (coat_x + 13, belt_y - 1, 7, 7), 1, border_radius=2)

    sy = coat_y - 2
    pygame.draw.rect(surf, scarf, (coat_x + 3, sy, 24, 7), border_radius=3)
    tail_pts = [
        (coat_x + 5, sy + 4),
        (coat_x - 10 + round(scarf_wave * 0.6), sy + 14 + round(abs(scarf_wave) * 0.35)),
        (coat_x - 3 + round(scarf_wave * 0.6), sy + 19 + round(abs(scarf_wave) * 0.35)),
        (coat_x + 10, sy + 7),
    ]
    pygame.draw.polygon(surf, scarf, tail_pts)
    pygame.draw.rect(surf, OUTLINE, (coat_x + 3, sy, 24, 7), 2, border_radius=3)

    hx = coat_x + 3 + lean // 2
    hy = coat_y - 20
    head_box = pygame.Rect(hx, hy, 25, 20)
    pygame.draw.ellipse(surf, fur, head_box)
    pygame.draw.ellipse(surf, OUTLINE, head_box, 2)
    snout = pygame.Rect(hx + 14, hy + 8, 12, 9)
    pygame.draw.ellipse(surf, fur_l, snout)
    pygame.draw.ellipse(surf, OUTLINE, snout, 1)
    pygame.draw.circle(surf, (78, 42, 34), (hx + 24, hy + 11), 2)
    if blink:
        pygame.draw.line(surf, OUTLINE, (hx + 14, hy + 8), (hx + 20, hy + 8), 2)
    else:
        pygame.draw.ellipse(surf, (250, 248, 242), (hx + 14, hy + 5, 6, 6))
        pygame.draw.circle(surf, (28, 22, 18), (hx + 18, hy + 8), 2)
        pygame.draw.circle(surf, (255, 255, 255), (hx + 17, hy + 7), 1)

    pygame.draw.polygon(surf, hair, [(hx - 2, hy + 5), (hx + 2, hy - 3), (hx + 13, hy - 2), (hx + 9, hy + 4), (hx + 3, hy + 10)])

    et = int(ear_tilt)
    ear1 = [(hx + 3, hy + 1), (hx - 4 + et, hy - 15), (hx + 5 + et, hy - 13), (hx + 9, hy + 1)]
    ear2 = [(hx + 10, hy + 1), (hx + 8 + et, hy - 17), (hx + 17 + et, hy - 14), (hx + 16, hy + 1)]
    pygame.draw.polygon(surf, fur, ear1)
    pygame.draw.polygon(surf, fur_d, [(hx - 2 + et, hy - 10), (hx - 4 + et, hy - 15), (hx + 5 + et, hy - 13), (hx + 4 + et // 2, hy - 9)])
    pygame.draw.polygon(surf, OUTLINE, ear1, 2)
    pygame.draw.polygon(surf, fur, ear2)
    pygame.draw.polygon(surf, fur_d, [(hx + 9 + et, hy - 11), (hx + 8 + et, hy - 17), (hx + 17 + et, hy - 14), (hx + 15 + et // 2, hy - 10)])
    pygame.draw.polygon(surf, OUTLINE, ear2, 2)

    arm_x = coat_x + 17 + arm_extend
    arm_y = coat_y + 6 + arm_lift

    if state=="climb":
        for side in (-1,1):
            hand=(coat_x+15+side*13,coat_y-8-round(11*max(0.,step*side)))
            elbow=(coat_x+15+side*15,coat_y+2)
            pygame.draw.line(surf,OUTLINE,(coat_x+15+side*7,coat_y+7),elbow,9)
            pygame.draw.line(surf,coat,(coat_x+15+side*7,coat_y+7),elbow,6)
            pygame.draw.line(surf,OUTLINE,elbow,hand,8)
            pygame.draw.line(surf,coat,elbow,hand,5)
            pygame.draw.circle(surf,fur,hand,4)
    elif char_id == "happidoh":
        pygame.draw.rect(surf, coat, (arm_x, arm_y, 12, 8), border_radius=3)
        pygame.draw.rect(surf, OUTLINE, (arm_x, arm_y, 12, 8), 2, border_radius=3)
        if state == "attack":
            pygame.draw.arc(surf, (220, 245, 255), (arm_x - 10, arm_y - 26, 62, 58), -1.0, 1.1, 6)
            pygame.draw.arc(surf, (112, 214, 200), (arm_x - 6, arm_y - 22, 54, 50), -0.9, 1.0, 4)
            blade = [(arm_x + 10, arm_y + 1), (arm_x + 38, arm_y + 4), (arm_x + 10, arm_y + 7)]
            pygame.draw.polygon(surf, (240, 248, 255), blade)
            pygame.draw.polygon(surf, OUTLINE, blade, 1)
        else:
            pygame.draw.rect(surf, (212, 222, 232), (arm_x + 10, arm_y + 2, 12, 4))
    elif char_id == "form":
        pygame.draw.rect(surf, coat, (arm_x - 1, arm_y, 12, 8), border_radius=3)
        pygame.draw.rect(surf, OUTLINE, (arm_x - 1, arm_y, 12, 8), 2, border_radius=3)
        pygame.draw.rect(surf, (240, 226, 188), (arm_x + 8, arm_y - 3, 11, 13), border_radius=2)
        pygame.draw.rect(surf, OUTLINE, (arm_x + 8, arm_y - 3, 11, 13), 1, border_radius=2)
        if state == "attack":
            fx, fy = arm_x + 26, arm_y + 3
            pygame.draw.circle(surf, (92, 184, 255), (fx, fy), 12)
            pygame.draw.circle(surf, (235, 248, 255), (fx, fy), 6)
            pygame.draw.line(surf, (140, 220, 255), (fx - 14, fy), (fx + 18, fy), 3)
            pygame.draw.line(surf, (140, 220, 255), (fx, fy - 12), (fx, fy + 12), 2)
    else:
        pygame.draw.rect(surf, coat, (arm_x, arm_y, 12, 9), border_radius=3)
        pygame.draw.rect(surf, OUTLINE, (arm_x, arm_y, 12, 9), 2, border_radius=3)
        sx = arm_x + (14 if state == "attack" else 10)
        sy_sh = arm_y - 10
        sh = pygame.Rect(sx, sy_sh, 13, 28)
        pygame.draw.rect(surf, (142, 98, 52), sh, border_radius=4)
        pygame.draw.rect(surf, accent, (sx + 3, sy_sh + 4, 7, 20), border_radius=2)
        pygame.draw.rect(surf, OUTLINE, sh, 2, border_radius=4)
        if state == "attack":
            pygame.draw.arc(surf, (255, 214, 102), (sx - 4, sy_sh - 10, 48, 50), -1.1, 1.1, 7)
            pygame.draw.arc(surf, (255, 244, 198), (sx + 4, sy_sh - 6, 40, 42), -0.9, 0.9, 4)
        elif state == "block":
            shield_aura = pygame.Surface((42, 66), pygame.SRCALPHA)
            pygame.draw.arc(shield_aura, (124, 218, 255, 210), (0, 2, 36, 62), -1.35, 1.35, 7)
            pygame.draw.arc(shield_aura, (255, 244, 200, 175), (6, 8, 28, 50), -1.2, 1.2, 3)
            surf.blit(shield_aura, (sx + 2, sy_sh - 16))

    if facing < 0:
        surf = pygame.transform.flip(surf, True, False)
    return surf


def make_portrait(char_id, size=52):
    full = make_oleake_sprite(char_id, 1, "idle", 0.0)
    crop = full.subsurface(pygame.Rect(20, 0, 52, 52)).copy()
    return pygame.transform.smoothscale(crop, (size, size))


def make_enemy_sprite(kind, facing=-1, frame=0, ai_state="patrol"):
    if kind == "nogard_lancer":
        kind = "nogard_scout"
    elif kind == "nogard_heavy":
        kind = "nogard_guard"
    elif kind == "nogard_cavalry":
        surf = pygame.Surface((144,108),pygame.SRCALPHA)
        bob = -2 if frame%2 else 0
        pygame.draw.ellipse(surf,(103,77,57),(12,51+bob,94,34))
        pygame.draw.polygon(surf,(103,77,57),[(83,65),(94,40),(118,40),(132,58),(118,72)])
        for x in (27,45,83,99):
            pygame.draw.line(surf,(77,60,47),(x,77),(x+(4 if frame%2 else -4),103),9)
        pygame.draw.rect(surf,(69,87,119),(48,20+bob,27,37),border_radius=5)
        pygame.draw.ellipse(surf,(123,135,139),(51,5+bob,26,23))
        pygame.draw.line(surf,(204,209,202),(66,39+bob),(135,36+bob),3)
        return pygame.transform.flip(surf,True,False) if facing<0 else surf
    bob = -2 if (frame % 2 == 1) else 0
    if ai_state == "windup":
        bob = 2
    elif ai_state == "attack":
        bob = -3

    if kind == "wolf":
        surf = pygame.Surface((56, 38), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (92, 86, 80), (8, 13 + bob, 32, 16))
        pygame.draw.ellipse(surf, OUTLINE, (8, 13 + bob, 32, 16), 2)
        pygame.draw.polygon(surf, (78, 72, 66), [(34, 11 + bob), (50, 17 + bob), (36, 25 + bob)])
        eye_col = (255, 78, 52) if ai_state in ("windup", "attack") else (238, 190, 62)
        pygame.draw.circle(surf, eye_col, (41, 17 + bob), 2)
        pygame.draw.rect(surf, (64, 58, 54), (12, 26, 6, 10), border_radius=2)
        pygame.draw.rect(surf, (64, 58, 54), (30, 26, 6, 10), border_radius=2)
    elif kind == "scorpion":
        surf = pygame.Surface((52, 34), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (152, 86, 40), (12, 16 + bob, 22, 11))
        pygame.draw.ellipse(surf, OUTLINE, (12, 16 + bob, 22, 11), 2)
        pygame.draw.arc(surf, (118, 64, 28), (2, 4 + bob, 16, 20), 1.5, 4.7, 4)
        pygame.draw.circle(surf, (255, 62, 52) if ai_state == "windup" else (226, 62, 52), (10, 6 + bob), 3)
        pygame.draw.line(surf, (186, 110, 52), (32, 18 + bob), (46, 13 + bob), 3)
        pygame.draw.line(surf, (186, 110, 52), (32, 22 + bob), (46, 27 + bob), 3)
    elif kind == "nogard_scout":
        surf = pygame.Surface((60, 72), pygame.SRCALPHA)
        pygame.draw.rect(surf, (44, 56, 86), (18, 30 + bob, 22, 26), border_radius=4)
        pygame.draw.rect(surf, (206, 164, 66), (18, 30 + bob, 22, 5))
        pygame.draw.rect(surf, OUTLINE, (18, 30 + bob, 22, 26), 2, border_radius=4)
        pygame.draw.rect(surf, (40, 34, 32), (20, 55 + bob, 7, 14), border_radius=2)
        pygame.draw.rect(surf, (40, 34, 32), (31, 55 + bob, 7, 14), border_radius=2)
        pygame.draw.ellipse(surf, (158, 122, 68), (16, 12 + bob, 25, 19))
        pygame.draw.ellipse(surf, OUTLINE, (16, 12 + bob, 25, 19), 2)
        pygame.draw.polygon(surf, (82, 56, 36), [(19, 14 + bob), (8, 5 + bob), (23, 11 + bob)])
        pygame.draw.polygon(surf, (82, 56, 36), [(34, 13 + bob), (30, 3 + bob), (39, 10 + bob)])
        pygame.draw.circle(surf, (255, 86, 52) if ai_state in ("windup", "attack") else (248, 202, 68), (34, 20 + bob), 2)
        if ai_state == "attack":
            pygame.draw.line(surf, (92, 62, 36), (26, 36 + bob), (58, 34 + bob), 4)
            pygame.draw.polygon(surf, (206, 218, 228), [(52, 30 + bob), (60, 34 + bob), (52, 38 + bob)])
        else:
            pygame.draw.line(surf, (92, 62, 36), (44, 8 + bob), (44, 64 + bob), 4)
            pygame.draw.polygon(surf, (206, 218, 228), [(40, 12 + bob), (44, 1 + bob), (48, 12 + bob)])
    elif kind == "nogard_archer":
        surf = pygame.Surface((60, 72), pygame.SRCALPHA)
        pygame.draw.rect(surf, (58, 42, 68), (18, 30 + bob, 22, 26), border_radius=4)
        pygame.draw.rect(surf, (212, 168, 72), (18, 30 + bob, 22, 5))
        pygame.draw.rect(surf, OUTLINE, (18, 30 + bob, 22, 26), 2, border_radius=4)
        pygame.draw.rect(surf, (40, 34, 32), (20, 55 + bob, 7, 14), border_radius=2)
        pygame.draw.rect(surf, (40, 34, 32), (31, 55 + bob, 7, 14), border_radius=2)
        pygame.draw.ellipse(surf, (148, 112, 64), (16, 12 + bob, 25, 19))
        pygame.draw.ellipse(surf, OUTLINE, (16, 12 + bob, 25, 19), 2)
        pygame.draw.polygon(surf, (88, 36, 42), [(16, 13 + bob), (12, 3 + bob), (36, 6 + bob), (39, 13 + bob)])
        pygame.draw.circle(surf, (255, 108, 62), (34, 20 + bob), 2)
        # Arco
        pygame.draw.arc(surf, (124, 82, 42), (34, 18 + bob, 18, 34), -1.3, 1.3, 3)
        pygame.draw.line(surf, (226, 222, 208), (43, 19 + bob), (43, 51 + bob), 1)
    elif kind == "nogard_guard":
        surf = pygame.Surface((62, 76), pygame.SRCALPHA)
        pygame.draw.rect(surf, (36, 48, 82), (16, 29 + bob, 26, 29), border_radius=4)
        pygame.draw.rect(surf, (218, 174, 68), (16, 29 + bob, 26, 6))
        pygame.draw.rect(surf, OUTLINE, (16, 29 + bob, 26, 29), 2, border_radius=4)
        pygame.draw.rect(surf, (38, 32, 32), (18, 57 + bob, 8, 16), border_radius=2)
        pygame.draw.rect(surf, (38, 32, 32), (32, 57 + bob, 8, 16), border_radius=2)
        pygame.draw.ellipse(surf, (138, 98, 56), (17, 11 + bob, 25, 19))
        pygame.draw.ellipse(surf, OUTLINE, (17, 11 + bob, 25, 19), 2)
        pygame.draw.polygon(surf, (68, 44, 28), [(18, 13 + bob), (7, 3 + bob), (22, 10 + bob)])
        pygame.draw.polygon(surf, (68, 44, 28), [(34, 12 + bob), (31, 1 + bob), (40, 9 + bob)])
        pygame.draw.circle(surf, (252, 152, 54), (35, 19 + bob), 2)
        sx = 44 if ai_state == "guard" else 41
        sh = pygame.Rect(sx, 28 + bob, 13, 27)
        pygame.draw.rect(surf, (172, 134, 64), sh, border_radius=3)
        pygame.draw.rect(surf, (42, 68, 122), (sx + 3, 32 + bob, 7, 19), border_radius=2)
        pygame.draw.rect(surf, OUTLINE, sh, 2, border_radius=3)
        if ai_state == "guard":
            aura = pygame.Surface((26, 48), pygame.SRCALPHA)
            pygame.draw.arc(aura, (124, 196, 255, 180), (0, 2, 22, 44), -1.2, 1.2, 4)
            surf.blit(aura, (sx + 4, 18 + bob))
    else:
        surf = pygame.Surface((82, 98), pygame.SRCALPHA)
        pygame.draw.polygon(surf, (124, 28, 28), [(12, 30 + bob), (4, 88 + bob), (28, 84 + bob)])
        pygame.draw.rect(surf, (32, 42, 74), (20, 32 + bob, 40, 42), border_radius=5)
        pygame.draw.rect(surf, (232, 184, 68), (20, 32 + bob, 40, 7))
        pygame.draw.rect(surf, (232, 184, 68), (35, 39 + bob, 10, 26))
        pygame.draw.rect(surf, OUTLINE, (20, 32 + bob, 40, 42), 2, border_radius=5)
        pygame.draw.rect(surf, (40, 32, 30), (24, 73 + bob, 12, 22), border_radius=2)
        pygame.draw.rect(surf, (40, 32, 30), (44, 73 + bob, 12, 22), border_radius=2)
        pygame.draw.ellipse(surf, (144, 98, 48), (23, 10 + bob, 34, 25))
        pygame.draw.ellipse(surf, OUTLINE, (23, 10 + bob, 34, 25), 2)
        pygame.draw.polygon(surf, (52, 32, 18), [(24, 14 + bob), (6, 2 + bob), (30, 11 + bob)])
        pygame.draw.polygon(surf, (52, 32, 18), [(48, 12 + bob), (56, 0 + bob), (58, 14 + bob)])
        pygame.draw.circle(surf, (255, 116, 44), (48, 20 + bob), 3)
        pygame.draw.line(surf, (88, 56, 30), (66, 10 + bob), (66, 88 + bob), 5)
        pygame.draw.polygon(surf, (248, 140, 52), [(58, 20 + bob), (66, 0 + bob), (74, 20 + bob)])

    if facing < 0:
        surf = pygame.transform.flip(surf, True, False)
    return surf
