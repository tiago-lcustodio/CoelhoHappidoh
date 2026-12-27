"""Perfis e distribuição de inimigos em terreno de Oleakia."""
from dataclasses import dataclass
from hashlib import sha256
from stage_catalog import CAVALRY_STAGES, STAGE_BY_ID


@dataclass(frozen=True)
class EnemyProfile:
    width: int
    height: int
    hp: int
    speed: float
    damage: int
    points: int


PROFILES = {
    "cliff_bird": EnemyProfile(43,30,50,1.9,17,230),
    "burrower": EnemyProfile(48,32,65,1.7,21,300),
    "camouflage_guard": EnemyProfile(46,65,95,1.65,25,380),
    "wolf": EnemyProfile(46,34,42,2.0,14,150),
    "scorpion": EnemyProfile(44,30,36,1.5,12,140),
    "nogard_scout": EnemyProfile(44,64,65,2.2,18,240),
    "nogard_archer": EnemyProfile(44,64,58,1.4,16,280),
    "nogard_guard": EnemyProfile(48,68,105,1.6,22,320),
    "nogard_lancer": EnemyProfile(46,68,88,1.7,23,360),
    "nogard_heavy": EnemyProfile(56,76,150,1.15,32,470),
    "nogard_cavalry": EnemyProfile(108,100,125,2.4,30,520),
    "nogard_boarder": EnemyProfile(46,68,82,2.1,22,390),
    "nogard_mariner": EnemyProfile(44,64,70,1.8,17,340),
    "nogard_boss": EnemyProfile(68,90,460,2.3,28,2500),
}
ADVANCED = {"nogard_boarder","nogard_lancer","nogard_heavy","nogard_cavalry","nogard_boss"}


@dataclass(frozen=True)
class BossSpec:
    name: str
    patterns: tuple
    phase2_patterns: tuple
    hp: float
    windup: float
    volley: int
    charge: float
    color: tuple
    phase3_patterns: tuple = ()


BOSSES = {
    5: BossSpec("Capitão de Aurenval",("sweep","charge"),("charge","sweep","volley"),1.18,1.08,2,6.5,(162,186,126)),
    10: BossSpec("Marechal dos Ancoradouros",("volley","sweep","volley"),("volley","charge","volley"),1.22,1.0,3,7.0,(112,179,211)),
    15: BossSpec("Comandante Meridional",("charge","sweep","shockwave"),("charge","shockwave","volley"),1.26,.95,3,8.0,(219,152,92)),
    20: BossSpec("Guardião da Ponta",("sweep","volley","shockwave"),("volley","charge","shockwave","sweep"),1.34,.90,4,8.4,(197,141,209)),
    25: BossSpec("Comandante do Estreito",("volley","charge","shockwave"),("sweep","shockwave","charge","volley"),1.37,.93,4,8.6,(108,205,189)),
    28: BossSpec("Guardião das Torres",("sweep","shockwave","charge"),("charge","volley","sweep","shockwave"),1.42,.91,4,8.7,(214,172,98)),
    30: BossSpec("Marechal da Cidadela",("sweep","charge","volley"),("shockwave","volley","charge","sweep"),1.58,.98,4,9.0,(220,106,109),("crossfire","charge","shockwave","sweep","volley")),
}


def roster(stage, progress):
    theme=STAGE_BY_ID[stage].theme
    if stage>=26:
        return ("nogard_guard","nogard_archer","nogard_lancer","nogard_heavy",
                "nogard_archer" if stage in (26,29) else "nogard_heavy")
    if stage in (21,22,23,24,25):
        return ("nogard_boarder","nogard_mariner","nogard_guard","nogard_lancer","nogard_heavy")
    fauna="scorpion" if theme=="desert" else "wolf"
    if stage == 1:
        return ("wolf","wolf","nogard_scout") if progress < .5 else ("wolf","nogard_scout","nogard_guard")
    if stage == 2:
        return ("wolf","nogard_scout") if progress < .45 else ("nogard_scout","nogard_guard","wolf","nogard_lancer")
    if stage == 3:
        return (fauna,fauna,"nogard_scout","nogard_lancer") if progress < .45 else (fauna,"nogard_scout","nogard_guard","nogard_lancer")
    if stage <= 5:
        return ("nogard_scout","nogard_guard","nogard_archer","nogard_lancer","nogard_heavy")
    if stage <= 10:
        return ("nogard_scout","nogard_guard","nogard_archer","nogard_lancer","nogard_heavy",fauna)
    if stage <= 15:
        return ("nogard_guard","nogard_archer","nogard_lancer","nogard_lancer","nogard_heavy")
    return ("nogard_guard","nogard_archer","nogard_lancer","nogard_heavy","nogard_heavy")


def forced_unit(stage, index, cavalry_index):
    if stage in CAVALRY_STAGES and index == cavalry_index:
        return "nogard_cavalry"
    if 21 <= stage <= 25 and index == 3:
        return "nogard_boarder"
    if 21 <= stage <= 25 and index == 6:
        return "nogard_mariner"
    if stage >= 2 and index == 5:
        return "nogard_lancer"
    if stage >= 4 and index == 4:
        return "nogard_heavy"
    return None

# Altura visual de Liana em repouso: 105 px acima do apoio. Todos os
# Nogards adultos compartilham essa referência, sem relação com a face,
# o ofício, a armadura ou a patente. Armas/cristas podem exceder a medida.
NOGARD_MIN_HEIGHT = 106
NOGARD_MAX_HEIGHT = 112
# Altura pintada do rig em repouso antes da normalização, sem a margem.
NOGARD_RIG_HEIGHT = {
    "nogard_scout":68, "nogard_archer":72, "nogard_guard":70,
    "nogard_lancer":73, "nogard_heavy":87, "nogard_boarder":73,
    "nogard_mariner":72, "nogard_boss":86, "camouflage_guard":68,
}

# Medidas anatômicas dos rigs humanoides após reduzir a cabeça. Armas
# e aljava não entram na altura do corpo: a haste pode passar da crista.
NOGARD_HUMANOID_RIG_HEIGHT = {
    "nogard_scout":59, "nogard_archer":61, "nogard_guard":60,
    "nogard_lancer":62, "nogard_heavy":76, "nogard_boarder":62,
    "nogard_mariner":61, "nogard_boss":75, "camouflage_guard":59,
}

def nogard_height(identity):
    return NOGARD_MIN_HEIGHT + sha256(str(identity).encode()).digest()[8] % (
        NOGARD_MAX_HEIGHT-NOGARD_MIN_HEIGHT+1)

def standing_height(kind, x, patrol_left):
    if kind not in NOGARD_RIG_HEIGHT:return None
    return nogard_height(f"{kind}:{int(x)}:{int(patrol_left)}")

def fit_nogard_hitbox(e, platforms):
    """Aumenta a zona atingível sem mudar o apoio, largura ou a passagem.

    Túneis existentes podem ter um teto mais baixo que o desenho ereto;
    nesses casos a colisão conserva a folga anterior. A estatura visual
    não é reduzida, nem usada para decidir atributos ou fisionomia.
    """
    if e.visual_height is None:return
    desired=max(e.rect.h,e.visual_height-6)
    corridor=e.rect.copy()
    corridor.left=e.patrol_left
    corridor.width=e.patrol_right-e.patrol_left
    corridor.height=desired
    corridor.bottom=e.rect.bottom
    for p in platforms:
        if corridor.colliderect(p):
            desired=min(desired,max(e.rect.h,e.rect.bottom-p.bottom))
    feet=e.rect.midbottom
    e.rect.height=desired
    e.rect.midbottom=feet
    e.pos_x=float(e.rect.x)

def resize_patrols(level, veterans=True):
    """Conserva a progressão dos veteranos, agora sem gigantes visuais."""
    import random
    import pygame
    sid=level["stage_id"]
    rng=random.Random(level["seed"]^0xF870)
    def on_main_ground(e):
        return any(g.left<=e.rect.centerx<g.right and g.top==e.rect.bottom for g in level["ground"])
    candidates=[e for e in level["enemies"] if e.kind in ("nogard_guard","nogard_heavy","nogard_lancer")
                and getattr(e,"xp_key","").startswith("enemy:") and e.rect.centerx>level["width"]*.18 and on_main_ground(e)]
    rng.shuffle(candidates)
    count=0 if not veterans or sid<9 else 1 if sid<15 else 2 if sid<21 else 3 if sid<26 else 5
    for e in candidates:
        if count<=0:break
        # Mesmos bônus e critério de seleção anteriores, não uma altura biológica.
        bonus=rng.choice((1.40,1.60,1.85)) if sid<19 else rng.choice((1.5,1.85,2.05))
        if sid>=26 and count==5:bonus=2.05
        w,h=round(e.rect.w*bonus*.85),round(e.rect.h*bonus)
        corridor=pygame.Rect(e.patrol_left,e.rect.bottom-h,e.patrol_right-e.patrol_left,h)
        if corridor.w<w+60 or any(corridor.colliderect(p) for p in level["platforms"]):continue
        if corridor.colliderect(level["camp"].inflate(220,80)):continue
        e.veteran=True
        e.max_hp=e.hp=round(e.hp*(1+.30*(bonus-1)))
        e.dmg=round(e.dmg*(1+.18*(bonus-1)))
        e.speed*=.94
        count-=1
    for e in level["enemies"]:
        fit_nogard_hitbox(e,level["platforms"])
