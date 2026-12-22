# -*- coding: utf-8 -*-
"""Constantes globais e fichas dos três heróis oleakes (v7)."""

VERSION = "0.50.0"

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

CHAR_ORDER = ["happidoh", "forty", "form"]

from stage_catalog import STAGES, difficulty

STAGE_INFO = [dict(id=s.id,name=s.name,subtitle=s.subtitle,theme=s.theme,
                   diff=difficulty(s.id)) for s in STAGES]
