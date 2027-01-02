# -*- coding: utf-8 -*-
"""Constantes globais e fichas dos três heróis oleakes (v7)."""

VERSION = "0.92.0"

WIDTH = 1280
HEIGHT = 720
FPS = 60
GRAVITY = 0.72
MAX_FALL = 16.0

# Paleta base
WHITE = (245, 242, 232)
BLACK = (18, 18, 22)
GOLD = (228, 184, 72)
RED = (205, 62, 58)
GREEN = (78, 168, 92)
BLUE = (72, 134, 198)
TEAL = (58, 158, 148)
SHADOW = (10, 10, 16)
UI_BG = (22, 24, 30)
UI_BORDER = (186, 156, 98)

CHARACTERS = {
    "happidoh": {
        "name": "Happidoh",
        "role": "Batedor da Costa",
        "desc": "Mapeou acessos discretos em 786. Ágil, salto duplo e golpe rápido com adaga.",
        "fur": (162, 128, 86),
        "fur_dark": (84, 58, 38),
        "fur_light": (228, 212, 186),
        "hair": (92, 62, 38),
        "coat": (108, 72, 44),
        "shirt": (232, 224, 204),
        "scarf": (196, 168, 112),
        "accent": (72, 162, 152),
        "hp": 95,
        "speed": 5.8,
        "crouch_speed": .48, "guard_speed": .46, "step_interval": .24, "step_dust": 1,
        "jump": -15.4,
        "max_jumps": 2,
        "attack_dmg": 24,
        "attack_cd": 0.24,
        "attack_range": 68,
        "attack_type": "melee_fast",
        "defense": 0.15,
        "special_name": "Passo Ágil",
        "secondary_name": "Corte Crescente",
        "stamina": 100, "regen": 25, "dodge_cost": 18,
        "guard_cost": 14, "guard_bonus": .28, "secondary_cost": 30,
        "secondary_cd": 1.15, "secondary_range": 108, "secondary_mult": 1.75,
    },
    "form": {
        "name": "Form",
        "role": "Verificador de Relatos",
        "desc": "Investiga infiltrações costeiras. Equilibrado, dispara dardos táticos à distância.",
        "fur": (194, 186, 170),
        "fur_dark": (118, 108, 96),
        "fur_light": (240, 234, 222),
        "hair": (146, 136, 122),
        "coat": (44, 64, 102),
        "shirt": (196, 188, 168),
        "scarf": (88, 122, 166),
        "accent": (214, 182, 102),
        "hp": 115,
        "speed": 5.5,
        "crouch_speed": .40, "guard_speed": .45, "step_interval": .28, "step_dust": 2,
        "jump": -14.4,
        "max_jumps": 1,
        "attack_dmg": 28,
        "attack_cd": 0.34,
        "attack_range": 340,
        "attack_type": "ranged",
        "defense": 0.25,
        "special_name": "Esquiva Tática",
        "secondary_name": "Dardo Perfurante",
        "stamina": 110, "regen": 23, "dodge_cost": 22,
        "guard_cost": 13, "guard_bonus": .30, "secondary_cost": 34,
        "secondary_cd": 1.30, "secondary_range": 0, "secondary_mult": 1.70,
    },
    "forty": {
        "name": "Forty",
        "role": "Defensor Comunitário",
        "desc": "Organizou a proteção de Oleakia. Forte, alta defesa e golpe de escudo pesado.",
        "fur": (182, 106, 56),
        "fur_dark": (108, 56, 28),
        "fur_light": (236, 198, 162),
        "hair": (142, 68, 34),
        "coat": (58, 96, 62),
        "shirt": (214, 186, 146),
        "scarf": (62, 86, 134),
        "accent": (212, 156, 68),
        "hp": 155,
        "speed": 4.8,
        "crouch_speed": .33, "guard_speed": .40, "step_interval": .34, "step_dust": 3,
        "jump": -13.8,
        "max_jumps": 1,
        "attack_dmg": 40,
        "attack_cd": 0.42,
        "attack_range": 84,
        "attack_type": "melee_heavy",
        "defense": 0.40,
        "special_name": "Guarda Firme",
        "secondary_name": "Investida de Escudo",
        "stamina": 120, "regen": 20, "dodge_cost": 28,
        "guard_cost": 9, "guard_bonus": .40, "secondary_cost": 35,
        "secondary_cd": 1.45, "secondary_range": 110, "secondary_mult": 1.60,
    },
}

# O trio histórico continua visível; convidados só aparecem após recrutamento.
CHAR_ORDER = ["happidoh", "forty", "form"]
HERO_ORDER = CHAR_ORDER + ["neria", "liana"]
CHARACTERS["neria"] = dict(CHARACTERS["happidoh"], name="Néria", role="Guardatrilhas",
    desc="Oleake das rotas de abrigo. Golpes de bastão, vigor e proteção de viajantes.",
    fur=(142,125,108), fur_dark=(81,65,57), fur_light=(228,209,181), hair=(69,51,40),
    coat=(103,55,76), scarf=(190,151,78), hp=106, speed=5.95, attack_dmg=26,
    attack_cd=.30, attack_range=96, primary_style="staff_melee", special_name="Passo de trilha",
    secondary_name="Varredura do bastão", secondary_range=135, secondary_mult=1.55,
    secondary_cost=24, regen=29, stamina=112)
CHARACTERS["liana"] = dict(CHARACTERS["happidoh"], name="Liana Meywood", role="Ranger de Thaelorien",
    desc="Elfa das florestas; arqueira de precisão, rastreamento e tiros múltiplos.",
    hp=90, speed=5.65, attack_dmg=35, attack_cd=.22, attack_range=440,
    attack_type="ranged", primary_style="bow", arrow_speed=19.0,
    secondary_name="Leque de flechas", secondary_style="volley", secondary_cost=32,
    secondary_range=0, secondary_cd=1.2, secondary_mult=1.0, defense=.12, stamina=118)

from stage_catalog import STAGES, difficulty, recommended_level

STAGE_INFO = [dict(id=s.id,name=s.name,subtitle=s.subtitle,theme=s.theme,
                   diff=difficulty(s.id),recommended_level=recommended_level(s.id)) for s in STAGES]
