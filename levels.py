# -*- coding: utf-8 -*-
"""Montagem procedural por segmentos e renderização dos biomas."""

import math
import random
import pygame
from constants import STAGE_INFO
from stage_catalog import CAVALRY_STAGES, MARITIME_STAGES
import forest_art
import world_art
from entities import Enemy, Pickup, MovingPlatform, CrumblePlatform, FallingHazard
from exploration import install, Ladder
from treasure import install_chests
from discoveries import install as install_discoveries
from enemy_design import PROFILES, roster, forced_unit, BOSSES, varied_unit
from quests import QUESTS
from stage_layout import (make_layout, LEVEL_WIDTH, GROUND_Y, LOWER_Y, DECK_DEPTH,
                          RUNWAY, MIN_HEADROOM, MAX_STEP, MAX_GAP, MAX_ESCARPMENT, TUNNEL_NAMES, TUNNEL_DEPTH)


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


CONTEXT = {
    "deep_forest": ("galhos", "passarela de madeira", "elevador de cordas"),
    "wetland": ("barrancos", "passarela sobre o brejo", "guincho de estacas"),
    "meadow": ("terraços", "ponte de tábuas", "guincho de madeira"),
    "desert": ("arenito costeiro", "passarela de ruínas", "guincho costeiro"),
    "ships": ("conveses", "passarela de navio", "guincho naval"),
    "dark_castle": ("muralhas", "passadiço de madeira", "guincho da fortaleza"),
}


def build_level(stage_id, seed=None, legacy=False, classic=False):
    meta = STAGE_INFO[stage_id - 1]
    theme = meta["theme"]
    seed = stage_id * 786 if seed is None else seed
    rng = random.Random(seed ^ 0xA7E1)
    diff = meta["diff"]
    layout = make_layout(stage_id, theme, seed, legacy=True) if legacy else make_layout(stage_id, theme, seed, classic=classic)
    width = layout[-1].right
    world_bottom=max(seg.y for seg in layout)+TUNNEL_DEPTH+240
    platforms, ground, ledges = [], [], []
    moving_plats, crumble_plats, hazards = [], [], []
    enemies, pickups, props, tunnels, lookouts = [], [], [], [], []
    # Preferir clareiras seguras próximas ao meio; nunca a faixa de cavalaria.
    eligible=[seg for seg in layout[:-1] if seg.kind!="tunnel" and
              not (stage_id in CAVALRY_STAGES and seg.index==8) and
              width*.40<=seg.x<=width*.66]
    selected=min(eligible,key=lambda seg:(seg.width<650,seg.kind!="quiet",abs(seg.x-width*.49))) if eligible else min((s for s in layout[:-1] if s.kind!="tunnel" and s.x>=width*.40 and not (stage_id in CAVALRY_STAGES and s.index==8)),key=lambda s:abs(s.x-width*.55))
    camp_width=120 if selected.width<650 else 230 if selected.kind in ("quiet","arena") else 140
    camp_left=selected.x+15 if camp_width in (120,230) else selected.right-150
    camp=pygame.Rect(camp_left,selected.y-100,camp_width,100)
    checkpoint=pygame.Rect(camp.centerx-14,selected.y-72,28,72)

    def stable(rect, base_y):
        platforms.append(rect)
        ledges.append((rect, base_y, CONTEXT[theme][0]))
        return rect

    def loot(rect, kind=None, route="main"):
        kind = kind or ("scroll" if rng.random() < .65 else "berry")
        item = Pickup(rect.centerx - 11, rect.top - 35, kind)
        item.route = route
        # A oscilação também é reproduzível a partir da semente.
        item.t = rng.random() * math.tau
        pickups.append(item)
        return item

    for seg in layout[:-1]:
        x, gy, seg_w, gap = seg.x, seg.y, seg.width, seg.gap
        base = pygame.Rect(x, gy, seg_w, DECK_DEPTH if seg.kind == "tunnel" else world_bottom-gy)
        platforms.append(base)
        ground.append(base)

        for _ in range(max(2, seg_w // 125)):
            px = rng.randint(x + 28, x + seg_w - 28)
            choices = ("bush", "rock", "tuft", "mushroom", "flower") if theme in ("deep_forest","meadow") else ("rock", "tuft")
            props.append((rng.choice(choices), px, gy, rng.randint(0,999)))

        if seg.kind == "quiet":
            loot(pygame.Rect(x+(seg_w//2 if legacy else rng.randint(80,seg_w-80))-15,gy,30,20),"berry")
        elif seg.kind == "bridge":
            y = gy - 116
            offset=0 if legacy else rng.randint(0,max(0,seg_w-2*RUNWAY-316))
            left = stable(pygame.Rect(x+RUNWAY+offset,y,110,22),gy)
            cp = CrumblePlatform(left.right,y,96,22)
            cp.context = CONTEXT[theme][1]
            cp.anchors = (left.right, cp.rect.right)
            crumble_plats.append(cp)
            right = stable(pygame.Rect(cp.rect.right,y,110,22),gy)
            loot(left,"scroll","upper")
            loot(right,route="upper")
        elif seg.kind == "lookout":
            # Isolated high platform: Happidoh may use his double jump.
            offset=0 if legacy else rng.randint(0,max(0,seg_w-2*RUNWAY-216))
            p = stable(pygame.Rect(x+RUNWAY+80+offset,gy-188,136,22),gy)
            lookouts.append(p)
            for dx in (-34,34):
                loot(pygame.Rect(p.centerx+dx-11,p.top,22,20),"scroll","high")
        elif seg.kind in ("terraces","ruins"):
            ruined = seg.kind == "ruins"
            # Terraços alternam forma, extensão e posição; não se amontoam
            # todos no mesmo lado do segmento.
            offset = 0 if legacy else rng.randint(0,max(0,seg_w-2*RUNWAY-370))
            direction = 1 if legacy or rng.random()<.55 else -1
            w1=118 if ruined else 142
            p1_x=x+RUNWAY+offset if direction==1 else base.right-RUNWAY-offset-w1
            p1 = stable(pygame.Rect(p1_x,gy-116,w1,22),gy)
            loot(p1,route="upper")
            p2_w = 146 if ruined else 120
            spacing=52 if ruined else 38
            p2_x = p1.right+spacing if direction==1 else p1.left-spacing-p2_w
            if p2_x>=base.left+RUNWAY and p2_x+p2_w <= base.right-RUNWAY:
                p2 = stable(pygame.Rect(p2_x,p1.top-(96 if legacy and not ruined else 82 if legacy else rng.randint(82,108)),p2_w,22),gy)
                loot(p2,"scroll","upper")
                # Plataformas em três cotas nas clareiras largas: uma rota
                # superior contínua, diferente das passarelas curtas.
                if not legacy and seg_w>=970 and stage_id not in MARITIME_STAGES:
                    p3_w=rng.randint(96,150)
                    p3_x=p2.right+36 if direction==1 else p2.left-36-p3_w
                    if base.left+RUNWAY<=p3_x and p3_x+p3_w<=base.right-RUNWAY:
                        p3=stable(pygame.Rect(p3_x,p2.top-rng.randint(82,106),p3_w,22),gy)
                        loot(p3,"coin","upper")
                if stage_id >= 2 and (seg.kind=="ruins" or rng.random()<.4):
                    hz = FallingHazard(p2.centerx-14,p2.bottom-2,int(14*diff["dmg"]))
                    hz.context = "carga" if theme in ("ships","dark_castle") else "rocha"
                    hazards.append(hz)

        if x > 320:
            progress = x / width
            pool = roster(stage_id,progress)
            forced = forced_unit(stage_id,seg.index,8)
            n_en = 1 if seg.width<650 or seg.kind in ("quiet","lookout") else (2 if stage_id < 4 else 3)
            if not legacy and not classic:
                if stage_id==1:n_en=1
                elif stage_id<=5 and seg_w>=650 and seg.kind not in ("quiet","lookout"):
                    n_en=2 if stage_id<5 or seg.kind!="ruins" else 3
                elif stage_id>=21 and seg_w>=1050:
                    n_en=4 if stage_id>=26 and seg.kind in ("ruins","terraces") else max(2,n_en)
            for j in range(n_en):
                kind = forced if j==0 and forced else rng.choice(pool)
                original_width=PROFILES[kind].width
                if not (j==0 and forced):kind=varied_unit(kind,stage_id,seed,seg.index,j)
                profile = PROFILES[kind]
                # A cavalaria tem faixa livre, nunca nasce no porão/navio.
                cell = (seg_w-120)//n_en
                ex = x+60+j*cell+rng.randint(0,max(0,cell-original_width-10))
                en=Enemy(kind,ex,gy-profile.height,x+20,x+seg_w-20,diff=diff)
                if stage_id>=26 and kind=="nogard_heavy" and j==0:
                    en.elite=True
                    en.hp=en.max_hp=round(en.hp*1.10)
                enemies.append(en)

        if seg.lift:
            bank_y = max(gy,layout[seg.index+1].y)
            mp = MovingPlatform(base.right+8,bank_y+42,gap-16,20,dx=0,dy=20,speed=1.4)
            mp.context = CONTEXT[theme][2]
            mp.anchors = (base.right-14,base.right+gap+14,bank_y-100)
            mp.phase = rng.random()*math.tau
            mp.rect.y = round(mp.start_y+math.sin(mp.phase)*mp.dy)
            moving_plats.append(mp)

    final = layout[-1]
    x, final_y = final.x, final.y
    # Encurta somente a arena/clareira terminal. O comprimento usado pelo
    # sorteio anterior permanece estável para preservar inimigos e loot.
    final_width=final.width if legacy else min(final.width,1500 if stage_id in BOSSES else 1120)
    play_width=final.x+final_width
    last = pygame.Rect(x,final_y,final_width,world_bottom-final_y)
    ground.append(last)
    platforms.append(last)

    # Escarpas sólidas: patamar entre as duas margens, não plataforma
    # suspensa. Formam uma escada de terreno com degraus <= 72 px.
    transition_steps = []
    cliffs = []
    for a,b in zip(ground,ground[1:]):
        if abs(a.top-b.top)>MAX_STEP:
            cliff=abs(a.top-b.top)>MAX_ESCARPMENT
            y=max(a.top,b.top) if cliff else (a.top+b.top)//2
            step=pygame.Rect(a.right,y,b.left-a.right,world_bottom-y)
            platforms.append(step)
            transition_steps.append(step)
            if cliff:
                high=a if a.top<b.top else b
                shaft_x=(a.right+b.left)//2
                landing=high.right-29 if high is a else high.left+29
                cliffs.append(Ladder(shaft_x,high.top,y,landing))

    # Each lower route is an actual passage under a thin main deck. Gaps at
    # either end are intentionally reserved for an open shaft and a foothold.
    for seg in layout[:-1]:
        if seg.kind != "tunnel":
            continue
        deck = ground[seg.index]
        west, east = ground[seg.index-1], ground[seg.index+1]
        depth = TUNNEL_DEPTH if legacy or stage_id in MARITIME_STAGES else rng.choice((164,188,208,218))
        lower_y = deck.top + depth
        floor = pygame.Rect(west.right, lower_y, east.left-west.right, 44)
        left_step = pygame.Rect(west.right, deck.top+(75 if legacy or stage_id in MARITIME_STAGES else depth//2), 42, 16)
        right_step = pygame.Rect(east.left-42, deck.top+(75 if legacy or stage_id in MARITIME_STAGES else depth//2), 42, 16)
        platforms.extend((floor,left_step,right_step))
        tunnel = {"deck":deck, "floor":floor, "left_step":left_step, "right_step":right_step,
                  "name":TUNNEL_NAMES[theme], "index":seg.index}
        tunnels.append(tunnel)
        # Câmara profunda com balcão interno e piso livre por baixo.
        # Não invade os poços de entrada/saída e não bloqueia a rota rasa.
        if depth>=208 and deck.width>=740:
            shelf=pygame.Rect(deck.centerx-65,lower_y-108,130,18)
            platforms.append(shelf)
            tunnel["shelves"]=[shelf]
            loot(shelf,"coin","lower")
        for fraction in ((.25,.55,.78) if legacy else tuple(sorted(rng.sample((.18,.28,.38,.48,.58,.68,.78),3)))):
            px = deck.left+int(deck.width*fraction)
            loot(pygame.Rect(px,lower_y,22,20),"scroll","lower")
        loot(pygame.Rect(deck.left+45,lower_y,22,20),"berry","lower")
        if stage_id >= 3:
            kind, eh = ("scorpion",30) if theme=="desert" else ("nogard_scout",64)
            enemies.append(Enemy(kind,deck.centerx,lower_y-eh,deck.left+50,deck.right-50,diff=diff))

    if stage_id in BOSSES:
        for ox,dy in ((180,116),(590,116),(390,210)):
            stable(pygame.Rect(x+ox,final_y-dy,150,22),final_y)
        loot(pygame.Rect(x+220,final_y-116,22,22),"berry")
        loot(pygame.Rect(x+640,final_y-116,22,22),"berry")
        enemies.append(Enemy("nogard_boss",x+520,final_y-90,x+120,play_width-240,diff=diff,boss_spec=BOSSES[stage_id]))
        if stage_id==30:
            for ox in (95,930):
                loot(pygame.Rect(x+ox,final_y,22,22),"bandage")
            loot(pygame.Rect(x+1050,final_y,22,22),"tonic")

    # Provisões e bolsas junto a caminhos estáveis; nenhuma mudança na
    # geração de plataformas, inimigos ou nos IDs anteriores.
    for seg in layout[:-1]:
        if seg.kind == "quiet":
            loot(pygame.Rect(seg.x+(90 if legacy else rng.randint(65,seg.width-65)),seg.y,22,20), "bandage")
        elif seg.kind == "tunnel":
            loot(pygame.Rect(seg.x+seg.width//2,seg.y,22,20), "coin")
    for tunnel in tunnels:
        deck = tunnel["deck"]
        loot(pygame.Rect(deck.left+int(deck.width*.40),tunnel["floor"].top,22,20),"tonic","lower")
    # Contato no início do trecho sem inimigos; registros em pontos estáveis
    # e acessíveis a todos (primeira passarela e primeira galeria).
    npc = None
    if stage_id in QUESTS:
        npc = {"key": QUESTS[stage_id].npc, "rect": pygame.Rect(244,ground[0].top-84,55,84)}
        upper = ledges[0][0]
        record = loot(pygame.Rect(upper.left+14,upper.top,22,20),"record","upper")
        record.record_index = 0
        deck = tunnels[0]["deck"]
        record = loot(pygame.Rect(deck.left+int(deck.width*.65),tunnels[0]["floor"].top,22,20),"record","lower")
        record.record_index = 1
    if not legacy:
        variety=random.Random(seed ^ 0x73E50)
        kept_lower=set()
        for item in pickups:
            if item.kind!="scroll":continue
            tunnel=next((t for t in tunnels if t["floor"].left<=item.rect.centerx<t["floor"].right),None)
            if item.route=="lower" and tunnel and tunnel["index"] not in kept_lower:
                kept_lower.add(tunnel["index"]);continue
            if variety.random()<.68:
                item.kind=variety.choice(("coin","herbs","ore","amber","bandage","tonic"))
    # Identidades estáveis para recompensas, inclusive após checkpoint/revisita.
    for i, enemy in enumerate(enemies):
        enemy.xp_key = f"enemy:{i}"
    for i, item in enumerate(pickups):
        item.xp_key = f"pickup:{i}"
    goal = pygame.Rect(play_width-(245 if legacy else 190),final_y-104,56,104)
    from dataclasses import replace
    layout=(*layout[:-1],replace(final,width=final_width))
    level = {
        "stage_id":stage_id, "width":play_width, "ground_y":GROUND_Y, "seed":seed,
        "fall_limit":max(p.top for p in platforms)+180,
        "maritime":stage_id in (22,23), "legacy_layout":legacy, "classic_layout":classic, "segments":layout, "tunnels":tunnels, "lookouts":lookouts, "discovered_tunnels":set(),
        "platforms":platforms, "ground":ground,"ledges":ledges,
        "transition_steps":transition_steps,
        "moving_plats":moving_plats,"crumble_plats":crumble_plats,"hazards":hazards,
        "props":props,"enemies":enemies,"pickups":pickups,"npc":npc,
        "checkpoint":checkpoint,"checkpoint_active":False,"camp":camp,
        "goal":goal,"spawn":(90,GROUND_Y-72),
    }
    install(level,theme)
    level["cliffs"]=cliffs
    level["ladders"].extend(cliffs)
    install_chests(level)
    install_discoveries(level)
    from party import install_camp
    install_camp(level)
    from extra_exploration import install as install_extra
    install_extra(level,theme)
    from vertical_routes import install as install_vertical
    if not legacy:
        install_vertical(level,theme)
        from altitude import install as install_altitude
        install_altitude(level,theme)
        from caverns import install as install_caverns
        install_caverns(level,theme)
        from underworld import install as install_underworld
        install_underworld(level,theme)
        from caverns import ensure_alternate_exit
        ensure_alternate_exit(level)
    from settlements import SECRET_BY_STAGE
    if stage_id in SECRET_BY_STAGE:
        from exploration import choose_access
        exits=level.get("cavern_exits",())
        # A saída interna fica próxima do abrigo; o extremo oposto da fase guarda a chave.
        target=0.14 if exits and exits[0].x>level["width"]*.5 else .86
        try:
            kx,ky=choose_access(level,target,reserved=exits)
            level["pickups"][:]=[p for p in level["pickups"] if p.xp_key!="cavern:exit:key"]
            pk=Pickup(kx-11,ky-35,"key");pk.xp_key="cavern:exit:key";pk.route="cavern";pk.t=0
            level["pickups"].append(pk)
        except ValueError:pass
    from hero_gear import install as install_gear
    install_gear(level)
    from quest_actions import install as install_actions
    install_actions(level)
    from challenges import install as install_challenges
    install_challenges(level,theme,diff)
    if stage_id>=26:
        import island
        island.install(level)
    if not legacy:
        from siege import install as install_siege
        install_siege(level,theme,diff)
    from enemy_design import resize_patrols
    resize_patrols(level,veterans=not legacy)
    from field_documents import install as install_documents
    install_documents(level)
    from field_houses import install as install_houses
    install_houses(level)
    from ambient_story import install as install_story_props
    install_story_props(level)
    from challenges import validate_pits
    validate_pits(level)
    return level


def draw_background(surf, theme, cam_x, width, height, level_w, time_s,stage_id=1):
    if stage_id in (22,23):
        from maritime_art import draw_sea
        draw_sea(surf,cam_x,time_s,stage_id)
        return
    if world_art.draw_background(surf,theme,cam_x,time_s,stage_id):
        _draw_birds(surf,width,time_s,cam_x,(58,67,75),135)
        return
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
    elif theme == "wetland":
        surf.fill(_lerp_color((108,143,145),(74,100,107),progress))
        for i in range(-1,9):
            x=int((i*245-cam_x*.15)%(width+300))-130
            pygame.draw.ellipse(surf,(83,116,107),(x,330,350,235))
        pygame.draw.rect(surf,(65,111,113),(0,490,width,height-490))
        for i in range(20):
            x=int((i*89-cam_x*.38)%(width+100))-50
            y=514+i%4*21
            pygame.draw.line(surf,(113,153,150),(x,y),(x+48,y),2)
            for j in range(4):
                tip=x+j*7+int(math.sin(time_s*1.8+i+j)*5)
                pygame.draw.line(surf,(71,94,66),(x+j*7,y),(tip,y-38-j*7),3)
                pygame.draw.ellipse(surf,(92,73,55),(tip-3,y-46-j*7,6,12))
        _draw_birds(surf,width,time_s,cam_x,(51,74,76),140)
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


def draw_props(surf, props, theme, cam_x, cam_y=0):
    if world_art.draw_props(surf,props,theme,cam_x,cam_y):
        return
    if theme == "deep_forest" and forest_art.draw_props(surf,props,cam_x,cam_y):
        return
    cx = int(round(cam_x))
    for kind, px, py, seed in props:
        py -= round(cam_y)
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


def draw_structures(surf, level, theme, cam_x, cam_y=0):
    """Apoios de fundo sem colisão; origem visível das plataformas especiais."""
    cx = round(cam_x)
    cy = round(cam_y)
    w = surf.get_width()
    wood = (83,68,48) if theme != "dark_castle" else (73,68,65)
    light = (146,119,78)
    stone = (119,101,77) if theme == "desert" else (75,77,85)
    for r,base_y,context in level.get("ledges",()):
        r = r.move(0,-cy)
        base_y -= cy
        lx,rx = r.left-cx,r.right-cx
        if rx < -30 or lx > w+30 or base_y<0 or r.top>surf.get_height()+70:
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
                for yy in range(max(r.bottom+8,r.bottom+8+((-20-r.bottom-8)//20)*20),min(base_y,surf.get_height()+20),20):
                    pygame.draw.line(surf,(58,59,58),(pos,yy),(pos+14,yy),1)
    for mp in level["moving_plats"]:
        anchors=getattr(mp,"anchors",None)
        if anchors is None:continue
        a,b,y=anchors; a-=cx;b-=cx;y-=cy
        if b < -30 or a > w+30:continue
        gy = y+100
        for x in (a,b):
            pygame.draw.rect(surf,wood,(x-5,y,10,100),border_radius=2)
            pygame.draw.line(surf,light,(x-2,y+4),(x-2,gy),2)
        pygame.draw.line(surf,wood,(a-6,y),(b+6,y),9)
        for x,edge in ((a,mp.rect.left-cx+5),(b,mp.rect.right-cx-5)):
            pygame.draw.circle(surf,(51,46,42),(x,y+5),8)
            pygame.draw.circle(surf,light,(x,y+5),5,2)
            pygame.draw.line(surf,(174,144,98),(x,y+9),(edge,mp.rect.top+3-cy),2)
    for cp in level["crumble_plats"]:
        anchors=getattr(cp,"anchors",None)
        if anchors is None:continue
        a,b=anchors;a-=cx;b-=cx; y=cp.home_y-cy
        if b < -30 or a > w+30:continue
        for x in (a-4,b+4):
            pygame.draw.rect(surf,wood,(x-4,y-25,8,29),border_radius=2)
            pygame.draw.circle(surf,light,(x,y-17),3)
        if cp.state in ("idle","shake"):
            pygame.draw.lines(surf,(169,136,91),False,[(a-4,y-12),((a+b)//2,y-3),(b+4,y-12)],2)


TUNNEL_PALETTE = {
    "deep_forest": ((38,48,37),(77,59,43),(113,91,62)),
    "wetland": ((39,53,50),(73,76,57),(111,126,91)),
    "meadow": ((49,51,41),(87,77,57),(131,115,82)),
    "desert": ((77,54,42),(130,88,53),(191,141,85)),
    "ships": ((43,39,36),(86,62,42),(140,104,68)),
    "dark_castle": ((38,38,47),(70,67,78),(112,108,119)),
}


def active_tunnel(level, rect):
    """Identifica o interior e os poços de entrada/saída para abrigo do vento."""
    for tunnel in level.get("tunnels", ()):
        floor, deck = tunnel["floor"], tunnel["deck"]
        if floor.left <= rect.centerx < floor.right and rect.centery >= deck.top:
            return tunnel
    return None


def draw_tunnel_backdrops(surf, level, theme, cam_x, time_s, cam_y=0):
    """Cenografia em corte: raízes, rocha, porão ou alvenaria sem colisão extra."""
    offset = int(round(cam_x))
    dark, material, light = TUNNEL_PALETTE[theme]
    protected = []
    for tunnel in level.get("tunnels", ()):
        deck, floor = (tunnel[k].move(0,-round(cam_y)) for k in ("deck","floor"))
        if floor.right-offset < 0 or floor.left-offset > surf.get_width():
            continue
        room = pygame.Rect(deck.left-offset, deck.bottom, deck.width, floor.top-deck.bottom)
        protected.append(room)
        pygame.draw.rect(surf, dark, room)
        # Interior da galeria: cada bioma tem um material estrutural próprio.
        if theme == "ships":
            for y in range(room.top+8,room.bottom,19):
                pygame.draw.line(surf,material,(room.left,y),(room.right,y),2)
            for x in range(room.left+20,room.right,105):
                pygame.draw.line(surf,light,(x,room.top),(x-12,room.bottom),7)
        elif theme == "deep_forest":
            if room.height>155:
                for x in range(room.left+22,room.right-42,73):
                    h=22+(x*17%25)
                    pygame.draw.polygon(surf,material,[(x,room.top),(x+32,room.top),(x+18,room.top+h)])
                    pygame.draw.polygon(surf,material,[(x+8,room.bottom),(x+39,room.bottom),(x+24,room.bottom-h//2)])
            for x in range(room.left+12,room.right,95):
                pygame.draw.lines(surf,material,False,[(x,room.top),(x+15,room.top+26),(x+8,room.bottom-10)],8)
                pygame.draw.lines(surf,light,False,[(x+8,room.top+15),(x+35,room.top+32),(x+40,room.top+49)],3)
        else:
            for row,y in enumerate(range(room.top+8,room.bottom-5,26)):
                pygame.draw.line(surf,material,(room.left,y),(room.right,y),2)
                for x in range(room.left+20+row%2*28,room.right,60):
                    pygame.draw.line(surf,material,(x,y),(x-4,y+22),2)
        for x in range(room.left+70,room.right-35,180):
            y = room.top+20
            radius = 16+round(2*math.sin(time_s*6+x*.04))
            glow = pygame.Surface((radius*2,radius*2),pygame.SRCALPHA)
            pygame.draw.circle(glow,(238,175,90,32),(radius,radius),radius)
            surf.blit(glow,(x-radius,y-radius))
            pygame.draw.line(surf,light,(x,y-10),(x,y+7),3)
            pygame.draw.ellipse(surf,(253,198,106),(x-4,y-7,8,13))
        # Escadas/apoios laterais sinalizam os poços abertos, sem bloquear.
        for step,sign in ((tunnel["left_step"],1),(tunnel["right_step"],-1)):
            step=step.move(0,-round(cam_y))
            sx = step.centerx-offset
            pygame.draw.line(surf,material,(sx,step.bottom),(sx+sign*9,floor.top),6)
            pygame.draw.line(surf,light,(sx-4,step.top+4),(sx-4,floor.top),2)
            # Sinal discreto indicando um caminho explorável abaixo.
            y=deck.top-12
            pygame.draw.polygon(surf,(207,172,104),[(sx-7,y-10),(sx+7,y-10),(sx,y)])
    from caverns import draw_backdrops
    protected.extend(draw_backdrops(surf,level,theme,cam_x,cam_y))
    return protected


def tunnel_platform_tints(level):
    """Identifica superfícies de galeria; IDs locais são recriados após deepcopy."""
    result = {}
    for tunnel in level.get("tunnels", ()):
        for key in ("floor","left_step","right_step"):
            result[id(tunnel[key])] = "lower"
        for shelf in tunnel.get("shelves",()):
            result[id(shelf)]="lower"
    for gallery in level.get("caverns",()):
        for piece in gallery["pieces"]:
            if piece.top!=gallery["host"].top:result[id(piece)]="rock"
    return result


def draw_platform(surf, rect, theme, cam_x, tint=None, cam_y=0):
    r = pygame.Rect(rect.x - int(round(cam_x)), rect.y-round(cam_y), rect.width, rect.height)
    if r.right < -20 or r.left > surf.get_width()+20 or r.bottom<0 or r.top>surf.get_height():
        return
    is_floating = rect.height <= 36

    if tint == "lower":
        dark, material, light = TUNNEL_PALETTE[theme]
        pygame.draw.rect(surf, material, r, border_radius=2)
        pygame.draw.rect(surf, light, (r.x,r.y,r.width,min(5,r.height)))
        for x in range(r.left+18,r.right,42):
            pygame.draw.line(surf,dark,(x,r.y+5),(x-4,r.bottom),2)
        pygame.draw.rect(surf,dark,r,1,border_radius=2)
        return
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

    if world_art.draw_platform(surf,r,theme,top=tint!="rock"):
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
    elif theme in ("meadow","wetland"):
        pygame.draw.rect(surf, (83,67,52) if theme=="wetland" else (108, 76, 48), r, border_radius=6 if is_floating else 4)
        pygame.draw.rect(surf, (92,120,78) if theme=="wetland" else (78, 158, 72), (r.x, r.y, r.width, min(14, r.height)), border_radius=5)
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
