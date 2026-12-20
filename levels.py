# -*- coding: utf-8 -*-
"""Fases v7: múltiplos níveis de plataforma, plataformas móveis e que caem,
rochas que despencam, checkpoint no meio da fase e dificuldade escalonada."""

import math
import random
import pygame
from constants import STAGE_INFO
import forest_art
from entities import Enemy, Pickup, MovingPlatform, CrumblePlatform, FallingHazard


def _lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _draw_organic_tree(surf, x, y_base, height, trunk_w, bark_col, canopy_dark, canopy_mid, canopy_light, seed):
    roots = [
        (x - trunk_w // 2 - 14, y_base),
        (x - trunk_w // 2, y_base - 36),
        (x + trunk_w // 2, y_base - 36),
        (x + trunk_w // 2 + 14, y_base),
    ]
    pygame.draw.polygon(surf, bark_col, roots)
    pygame.draw.rect(surf, bark_col, (x - trunk_w // 2, y_base - height, trunk_w, height))
    shade = (max(0, bark_col[0] - 18), max(0, bark_col[1] - 14), max(0, bark_col[2] - 12))
    pygame.draw.rect(surf, shade, (x - trunk_w // 2, y_base - height, max(4, trunk_w // 3), height))
    for i in range(3):
        bx = x - trunk_w // 2 + 6 + ((seed * 7 + i * 11) % max(4, trunk_w - 8))
        by1 = y_base - int(height * (0.2 + 0.25 * i))
        by2 = by1 + 38 + (seed + i * 5) % 30
        pygame.draw.line(surf, shade, (bx, by1), (bx, by2), 2)

    cy = y_base - height
    if trunk_w >= 26:
        pygame.draw.line(surf, bark_col, (x, cy + 75), (x - 42, cy + 32), max(5, trunk_w // 4))
        pygame.draw.line(surf, bark_col, (x, cy + 92), (x + 48, cy + 44), max(4, trunk_w // 5))

    r_base = max(44, trunk_w * 2)
    for ox, oy, sc in [(-r_base * 0.72, 14, 0.78), (r_base * 0.74, 18, 0.76), (0, 20, 0.92), (-r_base * 0.35, -18, 0.80), (r_base * 0.42, -16, 0.78)]:
        pygame.draw.circle(surf, canopy_dark, (int(x + ox), int(cy + oy)), int(r_base * sc))
    for ox, oy, sc in [(-r_base * 0.56, -4, 0.68), (r_base * 0.58, 0, 0.66), (0, -24, 0.78), (0, 4, 0.76)]:
        pygame.draw.circle(surf, canopy_mid, (int(x + ox), int(cy + oy)), int(r_base * sc))
    for ox, oy, sc in [(-r_base * 0.36, -24, 0.44), (r_base * 0.28, -28, 0.42), (-6, -40, 0.46)]:
        pygame.draw.circle(surf, canopy_light, (int(x + ox), int(cy + oy)), int(r_base * sc))


def _draw_birds(surf, width, time_s, cam_x, color, y_base=110):
    for i in range(5):
        bx = int((i * 290 + time_s * (26 + i * 3) - cam_x * 0.08) % (width + 120)) - 60
        by = y_base + int(math.sin(time_s * 2.2 + i * 1.3) * 14) + (i % 3) * 28
        wing = int(math.sin(time_s * 7.5 + i * 1.7) * 5)
        pygame.draw.line(surf, color, (bx - 8, by - wing), (bx, by), 2)
        pygame.draw.line(surf, color, (bx, by), (bx + 8, by - wing), 2)


# Clearances are based on the standing 72 px hitbox and the weakest single jump.
RUNWAY = 150
MIN_HEADROOM = 88
MAX_STEP = 18
MAX_GAP = 116
CONTEXT = {
    "deep_forest": ("galhos", "passarela de madeira", "elevador de cordas"),
    "meadow": ("terraços", "ponte de tábuas", "guincho de madeira"),
    "desert": ("arenito costeiro", "passarela de ruínas", "guincho costeiro"),
    "ships": ("conveses", "passarela de navio", "guincho naval"),
    "dark_castle": ("muralhas", "passadiço de madeira", "guincho da fortaleza"),
}


def build_level(stage_id, seed=None):
    meta = STAGE_INFO[stage_id - 1]
    theme = meta["theme"]
    rng = random.Random(stage_id * 786 if seed is None else seed)
    diff = meta["diff"]
    ground_y = 600
    level_w = 10400

    platforms, ground, ledges = [], [], []
    moving_plats, crumble_plats, hazards = [], [], []
    enemies, pickups, props = [], [], []
    checkpoint = None
    x = 0
    gy = ground_y
    segment = 0

    def stable(rect, base_y):
        platforms.append(rect)
        ledges.append((rect, base_y, CONTEXT[theme][0]))
        return rect

    def loot(rect, kind=None):
        kind = kind or ("scroll" if rng.random() < .65 else "berry")
        pickups.append(Pickup(rect.centerx - 11, rect.top - 35, kind))

    while x < level_w - 1900:
        seg_w = rng.randint(680 if segment % 3 == 1 else 590,820)
        gy = max(570, min(615, gy + rng.choice([-12, 0, 0, 12]))) if x else ground_y
        base = pygame.Rect(x, gy, seg_w, 180)
        platforms.append(base)
        ground.append(base)
        if checkpoint is None and x >= level_w * .43:
            checkpoint = pygame.Rect(x + 55, gy - 72, 28, 72)

        for _ in range(max(2, seg_w // 125)):
            px = rng.randint(x + 28, x + seg_w - 28)
            props.append((rng.choice(["bush","rock","tuft","mushroom","flower"]), px, gy, rng.randint(0,999)))

        # No overhead collision in the approach or landing runway. The lower
        # path is always open; elevated routes are optional and use stable entry.
        if segment % 5 == 0:
            # Breathing space and a ground-level healing reward.
            loot(pygame.Rect(x+seg_w//2-15,gy,30,20),"berry")
        elif seg_w >= 660 and segment % 3 == 1:
            # Fragile bridge joins two solid ledges at the same height.
            y = gy - 116
            left = stable(pygame.Rect(x+RUNWAY,y,110,22),gy)
            cp = CrumblePlatform(left.right,y,96,22)
            cp.context = CONTEXT[theme][1]
            cp.anchors = (left.right, cp.rect.right)
            crumble_plats.append(cp)
            right = stable(pygame.Rect(cp.rect.right,y,110,22),gy)
            loot(left,"scroll")
            loot(right)
        else:
            # First ledge within a single jump; enough standing clearance below.
            p1 = stable(pygame.Rect(x+RUNWAY,gy-116,142,22),gy)
            loot(p1)
            # Upper optional ledge starts beyond the first one; no stacked ceiling.
            p2_x = p1.right + 38
            if p2_x+120 <= base.right-RUNWAY and segment % 3 != 0:
                p2 = stable(pygame.Rect(p2_x,p1.top-96,120,22),gy)
                loot(p2,"scroll")
                if stage_id >= 2 and segment % 4 == 2:
                    hz = FallingHazard(p2.centerx-14,p2.bottom-2,int(14*diff["dmg"]))
                    hz.context = "carga" if theme in ("ships","dark_castle") else "rocha"
                    hazards.append(hz)

        if x > 320:
            progress = x / level_w
            if stage_id == 1:
                pool = ["wolf", "wolf", "nogard_scout"] if progress < 0.5 else ["wolf", "nogard_scout", "nogard_guard"]
            elif stage_id == 2:
                pool = ["wolf", "nogard_scout"] if progress < 0.45 else ["nogard_scout", "nogard_guard", "wolf"]
            elif stage_id == 3:
                pool = ["scorpion", "scorpion", "nogard_scout"] if progress < 0.45 else ["scorpion", "nogard_scout", "nogard_guard"]
            elif stage_id == 4:
                pool = ["nogard_scout", "nogard_guard", "nogard_archer"]
            else:
                pool = ["nogard_scout", "nogard_guard", "nogard_archer", "nogard_guard"]

            n_en = 1 if seg_w < 580 else (2 if stage_id < 4 else 3)
            for _ in range(n_en):
                kind = rng.choice(pool)
                eh = {"wolf": 34, "scorpion": 30, "nogard_scout": 64, "nogard_archer": 64, "nogard_guard": 68}[kind]
                ex = rng.randint(x + 60, x + seg_w - 80)
                enemies.append(Enemy(kind, ex, gy - eh, x + 20, x + seg_w - 20, diff=diff))


        # The gap is always crossable without special abilities or the lift.
        # Optional suspended rescue deck never rises above either bank.
        gap = rng.randint(85,MAX_GAP) if theme == "ships" else rng.randint(64,96 if theme == "desert" else MAX_GAP)
        if segment % 4 == 2:
            gap = 96 if theme == "desert" else 108
        if gap >= (90 if theme == "desert" else 100) and segment % 3 != 0:
            mp = MovingPlatform(base.right+8,gy+42,gap-16,20,dx=0,dy=20,speed=1.4)
            mp.context = CONTEXT[theme][2]
            mp.anchors = (base.right-14,base.right+gap+14,gy-100)
            mp.phase = rng.random()*math.tau
            mp.rect.y = round(mp.start_y+math.sin(mp.phase)*mp.dy)
            moving_plats.append(mp)
        x += seg_w + gap
        segment += 1

    # Open, level destination / boss arena; last step never exceeds the rest.
    final_y = ground_y if abs(gy-ground_y)<=MAX_STEP else gy
    last = pygame.Rect(x,final_y,level_w-x,180)
    ground.append(last)
    platforms.append(last)
    if checkpoint is None:
        checkpoint = pygame.Rect(last.x+55,last.top-72,28,72)

    if stage_id == 5:
        for ox,dy in ((180,116),(590,116),(390,210)):
            stable(pygame.Rect(x+ox,final_y-dy,150,22),final_y)
        loot(pygame.Rect(x+220,final_y-116,22,22),"berry")
        loot(pygame.Rect(x+640,final_y-116,22,22),"berry")
        enemies.append(Enemy("nogard_boss",x+520,final_y-90,x+120,level_w-240,diff=diff))

    goal = pygame.Rect(level_w-120,final_y-104,56,104)
    return {
        "stage_id":stage_id, "width":level_w, "ground_y":ground_y,
        "platforms":platforms, "ground":ground,"ledges":ledges,
        "moving_plats":moving_plats,"crumble_plats":crumble_plats,"hazards":hazards,
        "props":props,"enemies":enemies,"pickups":pickups,
        "checkpoint":checkpoint,"checkpoint_active":False,
        "goal":goal,"spawn":(90,ground_y-72),
    }


def draw_background(surf, theme, cam_x, width, height, level_w, time_s):
    progress = max(0.0, min(1.0, cam_x / max(1, level_w - width)))

    if theme == "deep_forest":
        if forest_art.draw_background(surf,cam_x,time_s):
            _draw_birds(surf,width,time_s,cam_x,(53,77,65),105)
            return
        if progress < 0.5:
            p = progress * 2.0
            top_c = _lerp_color((18, 38, 32), (38, 72, 58), p)
            bot_c = _lerp_color((42, 74, 56), (68, 104, 78), p)
        else:
            p = (progress - 0.5) * 2.0
            top_c = _lerp_color((38, 72, 58), (64, 58, 48), p)
            bot_c = _lerp_color((68, 104, 78), (94, 86, 66), p)
        for band in range(0, height, 24):
            pygame.draw.rect(surf, _lerp_color(top_c, bot_c, band / height), (0, band, width, 24))
        _draw_birds(surf, width, time_s, cam_x, (22, 34, 28), 105)
        for i in range(-1, 14):
            tx = int((i * 145 - cam_x * 0.14) % (width + 240)) - 100
            _draw_organic_tree(surf, tx, 610, 420 + (i % 3) * 38, 22, (34, 56, 46), (28, 56, 44), (38, 70, 52), (52, 88, 64), i + 10)
        ray_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        for i in range(4):
            rx = int((i * 390 - cam_x * 0.12) % (width + 420)) - 120
            pygame.draw.polygon(ray_surf, (214, 236, 178, 28), [(rx, 0), (rx + 95, 0), (rx + 250, height), (rx + 90, height)])
        surf.blit(ray_surf, (0, 0))
        for i in range(-1, 9):
            tx = int((i * 235 - cam_x * 0.34) % (width + 280)) - 120
            _draw_organic_tree(surf, tx, 620, 465 + (i % 2) * 36, 38, (52, 38, 28), (22, 48, 30), (34, 72, 40), (58, 104, 56), i * 3 + 7)
    elif theme == "meadow":
        surf.fill(_lerp_color((96, 162, 214), (218, 152, 106), progress))
        sun_y = int(115 + progress * 150)
        glow = pygame.Surface((220, 220), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 236, 172, 48), (110, 110), 100)
        pygame.draw.circle(glow, (255, 236, 172, 92), (110, 110), 70)
        surf.blit(glow, (870, sun_y - 110))
        pygame.draw.circle(surf, (252, 232, 164), (980, sun_y), 52)
        _draw_birds(surf, width, time_s, cam_x, (54, 62, 72), 140)
        for i in range(-1, 7):
            cx = int((i * 260 - cam_x * 0.08 + time_s * 12) % (width + 320)) - 140
            pygame.draw.ellipse(surf, (242, 242, 236), (cx, 110 + (i % 2) * 35, 140, 44))
            pygame.draw.ellipse(surf, (242, 242, 236), (cx + 28, 94 + (i % 2) * 35, 86, 42))
        for i in range(-1, 8):
            hx = int((i * 260 - cam_x * 0.2) % (width + 320)) - 140
            pygame.draw.ellipse(surf, (84, 146, 84), (hx, 390, 350, 260))
        for i in range(-1, 10):
            hx = int((i * 210 - cam_x * 0.36) % (width + 260)) - 120
            pygame.draw.ellipse(surf, (64, 124, 62), (hx, 460, 280, 220))
        for i in range(-1, 8):
            tx = int((i * 290 - cam_x * 0.30) % (width + 320)) - 120
            _draw_organic_tree(surf, tx, 580, 220 + (i % 2) * 40, 22, (82, 56, 36), (44, 98, 46), (68, 134, 58), (112, 174, 78), i)
    elif theme == "desert":
        surf.fill(_lerp_color((164, 202, 208), (224, 173, 129), progress))
        pygame.draw.circle(surf, (255, 228, 148), (940, int(130 + progress * 140)), 49)
        _draw_birds(surf, width, time_s, cam_x, (88, 86, 73), 160)
        # Costa meridional: horizonte marítimo atrás das dunas baixas.
        pygame.draw.rect(surf,(78,142,153),(0,355,width,height-355))
        for i in range(12):
            wx=int((i*155-cam_x*.10+time_s*12)%(width+130))-65
            pygame.draw.line(surf,(150,194,184),(wx,378+i%3*11),(wx+60,378+i%3*11),2)
        for i in range(-1, 8):
            dx = int((i * 280 - cam_x * 0.18) % (width + 340)) - 150
            pygame.draw.ellipse(surf, (206, 148, 86), (dx, 380, 390, 280))
        for i in range(-1, 8):
            dx = int((i * 240 - cam_x * 0.36) % (width + 300)) - 140
            pygame.draw.ellipse(surf, (182, 122, 68), (dx, 465, 330, 220))
    elif theme == "ships":
        surf.fill(_lerp_color((82, 138, 186), (54, 72, 108), progress))
        _draw_birds(surf, width, time_s, cam_x, (226, 232, 240), 120)
        sea_y = 495 + int(math.sin(time_s * 2.2) * 5)
        pygame.draw.rect(surf, (34, 78, 114), (0, sea_y, width, height - sea_y))
        for i in range(-1, 6):
            sx = int((i * 340 - cam_x * 0.22) % (width + 380)) - 160
            bob = int(math.sin(time_s * 1.8 + i) * 6)
            pygame.draw.rect(surf, (78, 56, 36), (sx + 60, 235 + bob, 8, 225))
            pygame.draw.polygon(surf, (238, 226, 198), [(sx + 68, 255 + bob), (sx + 138, 320 + bob), (sx + 68, 385 + bob)])
            pygame.draw.polygon(surf, (72, 52, 34), [(sx + 10, 455 + bob), (sx + 140, 455 + bob), (sx + 120, 495 + bob), (sx + 30, 495 + bob)])
    else:
        surf.fill(_lerp_color((24, 24, 38), (44, 22, 30), progress))
        pygame.draw.circle(surf, (216, 208, 192), (1020, 125), 50)
        _draw_birds(surf, width, time_s, cam_x, (18, 18, 26), 115)
        for i in range(-1, 8):
            cx = int((i * 240 - cam_x * 0.22) % (width + 280)) - 120
            pygame.draw.rect(surf, (38, 36, 48), (cx, 230, 110, 380))
            for b in range(0, 110, 22):
                pygame.draw.rect(surf, (38, 36, 48), (cx + b, 210, 14, 24))
            flick = 16 + int(math.sin(time_s * 8 + i) * 4)
            pygame.draw.rect(surf, (242, 168, 64), (cx + 42, 320, flick, 26))


def draw_props(surf, props, theme, cam_x):
    if theme == "deep_forest" and forest_art.draw_props(surf,props,cam_x):
        return
    cx = int(round(cam_x))
    for kind, px, py, seed in props:
        x = px - cx
        if x < -60 or x > 1340:
            continue
        if theme == "desert":
            if kind in ("bush", "flower"):
                # Vegetação costeira baixa, não cactos de deserto continental.
                for k in (-10,-5,0,5,10):
                    pygame.draw.line(surf,(103,121,77),(x,py),(x+k,py-14-abs(k)//2),2)
            elif kind == "rock":
                pygame.draw.ellipse(surf, (138, 102, 68), (x - 14, py - 10, 28, 12))
            continue
        if theme in ("ships", "dark_castle"):
            if kind == "rock":
                pygame.draw.ellipse(surf, (68, 64, 76), (x - 12, py - 9, 24, 11))
            continue
        if kind == "bush":
            c_d = (28, 68, 36) if theme == "deep_forest" else (48, 108, 48)
            c_l = (46, 98, 52) if theme == "deep_forest" else (78, 146, 66)
            pygame.draw.circle(surf, c_d, (x - 10, py - 9), 12)
            pygame.draw.circle(surf, c_d, (x + 10, py - 8), 11)
            pygame.draw.circle(surf, c_l, (x, py - 14), 14)
        elif kind == "rock":
            pygame.draw.ellipse(surf, (88, 92, 96), (x - 14, py - 10, 28, 12))
            pygame.draw.ellipse(surf, (118, 122, 126), (x - 10, py - 9, 14, 6))
        elif kind == "mushroom":
            pygame.draw.rect(surf, (226, 214, 188), (x - 2, py - 10, 5, 10))
            pygame.draw.ellipse(surf, (192, 58, 52), (x - 7, py - 16, 15, 9))
            pygame.draw.circle(surf, (245, 236, 222), (x - 2, py - 12), 2)
        elif kind == "flower":
            pygame.draw.line(surf, (56, 124, 52), (x, py), (x, py - 12), 2)
            fcol = (242, 206, 78) if seed % 2 == 0 else (238, 148, 168)
            pygame.draw.circle(surf, fcol, (x, py - 13), 4)
            pygame.draw.circle(surf, (255, 248, 220), (x, py - 13), 2)
        else:
            gcol = (52, 104, 48) if theme == "deep_forest" else (78, 152, 62)
            pygame.draw.polygon(surf, gcol, [(x - 5, py), (x - 2, py - 9), (x, py)])
            pygame.draw.polygon(surf, gcol, [(x, py), (x + 3, py - 11), (x + 6, py)])


def draw_structures(surf, level, theme, cam_x):
    """Apoios de fundo sem colisão; origem visível das plataformas especiais."""
    cx = round(cam_x)
    w = surf.get_width()
    wood = (83,68,48) if theme != "dark_castle" else (73,68,65)
    light = (146,119,78)
    stone = (119,101,77) if theme == "desert" else (75,77,85)
    for r,base_y,context in level.get("ledges",()):
        lx,rx = r.left-cx,r.right-cx
        if rx < -30 or lx > w+30:
            continue
        if theme == "deep_forest":
            # O galho nasce de tronco enraizado atrás da pista, não flutua.
            trunk=lx+14
            pygame.draw.polygon(surf,(69,49,34),[(trunk-11,base_y),(trunk-6,r.y-36),(trunk+7,r.y-48),(trunk+11,base_y)])
            pygame.draw.line(surf,wood,(trunk,r.bottom+32),(rx-8,r.bottom-3),9)
            pygame.draw.line(surf,(111,83,53),(trunk,r.bottom+26),(rx-8,r.bottom-6),3)
        elif theme in ("ships","meadow"):
            for pos in (lx+12,rx-12):
                pygame.draw.line(surf,wood,(pos,r.bottom),(pos,base_y),9)
                pygame.draw.line(surf,light,(pos-2,r.bottom),(pos-2,base_y),2)
            pygame.draw.line(surf,wood,(lx+12,base_y-8),(rx-12,r.bottom+3),5)
        else:
            # Muretas/contrafortes de ruínas por trás da área transitável.
            for pos in (lx+12,rx-24):
                pygame.draw.rect(surf,stone,(pos,r.bottom,14,max(0,base_y-r.bottom)))
                for yy in range(r.bottom+8,base_y,20):
                    pygame.draw.line(surf,(58,59,58),(pos,yy),(pos+14,yy),1)
    for mp in level["moving_plats"]:
        anchors=getattr(mp,"anchors",None)
        if anchors is None:continue
        a,b,y=anchors; a-=cx;b-=cx
        if b < -30 or a > w+30:continue
        gy = y+100
        for x in (a,b):
            pygame.draw.rect(surf,wood,(x-5,y,10,100),border_radius=2)
            pygame.draw.line(surf,light,(x-2,y+4),(x-2,gy),2)
        pygame.draw.line(surf,wood,(a-6,y),(b+6,y),9)
        for x,edge in ((a,mp.rect.left-cx+5),(b,mp.rect.right-cx-5)):
            pygame.draw.circle(surf,(51,46,42),(x,y+5),8)
            pygame.draw.circle(surf,light,(x,y+5),5,2)
            pygame.draw.line(surf,(174,144,98),(x,y+9),(edge,mp.rect.top+3),2)
    for cp in level["crumble_plats"]:
        anchors=getattr(cp,"anchors",None)
        if anchors is None:continue
        a,b=anchors;a-=cx;b-=cx; y=cp.home_y
        if b < -30 or a > w+30:continue
        for x in (a-4,b+4):
            pygame.draw.rect(surf,wood,(x-4,y-25,8,29),border_radius=2)
            pygame.draw.circle(surf,light,(x,y-17),3)
        if cp.state in ("idle","shake"):
            pygame.draw.lines(surf,(169,136,91),False,[(a-4,y-12),((a+b)//2,y-3),(b+4,y-12)],2)


def draw_platform(surf, rect, theme, cam_x, tint=None):
    r = pygame.Rect(rect.x - int(round(cam_x)), rect.y, rect.width, rect.height)
    if r.right < -20 or r.left > 1300:
        return
    is_floating = rect.height <= 36

    if tint in ("moving","crumble"):
        # Tábuas, ferragens, rebites e desgaste, coerentes com a sustentação.
        base = (112,81,53) if tint == "moving" else (125,91,58)
        pygame.draw.rect(surf,base,r,border_radius=3)
        pygame.draw.rect(surf,(185,146,94),(r.x,r.y,r.width,5),border_radius=2)
        for px in range(r.x+13,r.right-4,21):
            pygame.draw.line(surf,(65,49,38),(px,r.y+5),(px,r.bottom-2),1)
        if tint == "moving":
            for px in (r.x+4,r.right-9):
                pygame.draw.rect(surf,(65,73,75),(px,r.y+2,6,r.height-4),border_radius=2)
                pygame.draw.circle(surf,(218,195,148),(px+3,r.y+7),2)
        else:
            for px in (r.x+r.width//3,r.x+2*r.width//3):
                pygame.draw.lines(surf,(54,37,30),False,[(px,r.y+4),(px+5,r.y+10),(px-2,r.bottom-2)],2)
        pygame.draw.rect(surf,(38,33,29),r,1,border_radius=3)
        return

    if theme == "deep_forest":
        if forest_art.draw_platform(surf,r):
            return
        if is_floating:
            pygame.draw.rect(surf, (78, 52, 32), r, border_radius=8)
            pygame.draw.rect(surf, (54, 36, 22), (r.x, r.y + r.height // 2, r.width, r.height // 2), border_radius=6)
            pygame.draw.rect(surf, (54, 118, 52), (r.x + 2, r.y, r.width - 4, 9), border_radius=5)
            for gx in range(r.x + 12, r.right - 12, 28):
                pygame.draw.circle(surf, (68, 134, 62), (gx, r.y + 6), 5)
            for vx in range(r.x + 22, r.right - 22, 68):
                pygame.draw.line(surf, (46, 102, 46), (vx, r.bottom - 2), (vx, r.bottom + 14), 2)
                pygame.draw.circle(surf, (64, 128, 56), (vx, r.bottom + 15), 3)
            pygame.draw.rect(surf, (24, 18, 16), r, 2, border_radius=8)
        else:
            pygame.draw.rect(surf, (68, 46, 30), r, border_radius=4)
            for sx in range(rect.x + 24, rect.right - 30, 95):
                rx = sx - int(round(cam_x))
                ry = r.y + 34 + ((sx * 13) % 58)
                pygame.draw.ellipse(surf, (52, 36, 24), (rx, ry, 34, 18))
            pygame.draw.rect(surf, (48, 104, 48), (r.x, r.y, r.width, 16), border_radius=4)
            for gx in range(r.x + 6, r.right - 10, 22):
                pygame.draw.circle(surf, (62, 124, 56), (gx, r.y + 15), 6)
            pygame.draw.rect(surf, (24, 18, 16), r, 2, border_radius=4)
    elif theme == "meadow":
        pygame.draw.rect(surf, (108, 76, 48), r, border_radius=6 if is_floating else 4)
        pygame.draw.rect(surf, (78, 158, 72), (r.x, r.y, r.width, min(14, r.height)), border_radius=5)
        if not is_floating:
            for gx in range(r.x + 8, r.right - 10, 24):
                pygame.draw.circle(surf, (92, 174, 82), (gx, r.y + 14), 6)
        pygame.draw.rect(surf, (24, 18, 16), r, 2, border_radius=6 if is_floating else 4)
    elif theme == "desert":
        pygame.draw.rect(surf, (168, 118, 66), r, border_radius=4)
        pygame.draw.rect(surf, (224, 182, 112), (r.x, r.y, r.width, min(12, r.height)), border_radius=4)
        pygame.draw.rect(surf, (24, 18, 16), r, 2, border_radius=4)
    elif theme == "ships":
        pygame.draw.rect(surf, (92, 62, 36), r, border_radius=3)
        pygame.draw.rect(surf, (132, 92, 52), (r.x, r.y, r.width, min(10, r.height)), border_radius=3)
        pygame.draw.rect(surf, (24, 18, 16), r, 2, border_radius=3)
    else:
        pygame.draw.rect(surf, (58, 56, 68), r, border_radius=3)
        pygame.draw.rect(surf, (88, 84, 98), (r.x, r.y, r.width, min(10, r.height)), border_radius=3)
        pygame.draw.rect(surf, (24, 18, 16), r, 2, border_radius=3)
