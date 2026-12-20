"""Planta determinística de trechos; sem dependência de Pygame."""
from dataclasses import dataclass, replace
import random
from stage_catalog import CAVALRY_STAGES

LEVEL_WIDTH = 10400
GROUND_Y = 550
LOWER_Y = 692
DECK_DEPTH = 22
MAX_GAP = 116
MAX_STEP = 76
MAX_ESCARPMENT = 144
TUNNEL_DEPTH = LOWER_Y - GROUND_Y
TUNNEL_STEP = 14
RUNWAY = 150
MIN_HEADROOM = 88

TUNNEL_NAMES = {
    "deep_forest": "Galeria de raízes",
    "meadow": "Passagem sob os terraços",
    "desert": "Gruta de arenito",
    "ships": "Passagem pelo porão",
    "dark_castle": "Galeria da fortaleza",
    "wetland": "Refúgio sob os baixios",
}


@dataclass(frozen=True)
class Segment:
    index: int
    x: int
    width: int
    y: int
    gap: int
    kind: str
    lift: bool = False

    @property
    def right(self):
        return self.x + self.width


def base_layout(stage_id, theme, seed):
    """Sorteia dimensões e módulos, com entradas e saídas reservadas.

    O caminho principal não depende de nenhum módulo opcional. Todas
    as variações preservam a mesma faixa de saltos e desníveis.
    """
    rng = random.Random(seed)
    tunnels = {rng.choice((2, 3))}
    if stage_id >= 3:
        tunnels.add(rng.choice((6, 7)))
    fixed = {0: "quiet", 1: "bridge", 4: "ruins" if stage_id >= 3 else "terraces", 5: "lookout"}
    if stage_id >= 11:
        tunnels.add(9)
    if stage_id in CAVALRY_STAGES:
        fixed[8] = "quiet"  # faixa de carga, sem teto baixo
    modules = ("quiet", "terraces", "bridge", "lookout")
    if stage_id >= 3:
        modules += ("ruins", "terraces")
    if stage_id >= 11:
        modules += ("ruins","ruins","bridge")
    result = []
    x, y, i = 0, GROUND_Y, 0
    while x < LEVEL_WIDTH - 1900:
        width = rng.randint(680 if i == 1 else 650, 820)
        y = max(530, min(560, y + rng.choice((-12, 0, 0, 12)))) if i else GROUND_Y
        kind = "tunnel" if i in tunnels else fixed.get(i, rng.choice(modules))
        tunnel_gap = i in tunnels or i + 1 in tunnels
        if tunnel_gap:
            gap = 96 if theme == "desert" else 112
        else:
            gap = rng.randint(85, MAX_GAP) if theme == "ships" else rng.randint(64, 96 if theme == "desert" else MAX_GAP)
            if i == 0:
                gap = 96 if theme == "desert" else 108
        lift = not tunnel_gap and gap >= (90 if theme == "desert" else 100) and (i == 0 or rng.random() < .55)
        result.append(Segment(i, x, width, y, gap, kind, lift))
        x += width + gap
        i += 1
    final_y = GROUND_Y if abs(y-GROUND_Y) <= 18 else y
    result.append(Segment(i, x, LEVEL_WIDTH-x, final_y, 0, "arena"))
    return tuple(result)


def make_layout(stage_id, theme, seed):
    """Relevo por setor, sem alterar identidades de módulos ou recompensas.

    Uma subida/descida contínua é composta de patamares. As bordas dos
    túneis conservam desnível pequeno e o maior salto obrigatório é limitado.
    """
    layout = base_layout(stage_id, theme, seed)
    rng = random.Random(seed ^ 0x21A17 ^ (stage_id*0x9E37))
    limit = min(MAX_STEP, 34 + 3*stage_id)
    if theme == "desert":
        limit = min(limit, 52)  # vento desfavorável + herói de um salto
    turn = len(layout)//2 + rng.choice((-1, 0, 1))
    direction = rng.choice((-1, 1))
    # Escarpas em setores mais avançados: um patamar intermediário
    # preenche o vão e divide a diferença em dois saltos curtos.
    eligible = [i for i in range(2,len(layout)-1)
                if not layout[i-1].lift and
                "tunnel" not in (layout[i-1].kind,layout[i].kind)]
    rng.shuffle(eligible)
    escarpments = set(eligible[:min(3,(stage_id-1)//5)])
    y = GROUND_Y
    result = [layout[0]]
    for i, seg in enumerate(layout[1:], 1):
        previous = layout[i-1]
        bound = min(TUNNEL_STEP, 10+stage_id) if "tunnel" in (previous.kind,seg.kind) else limit
        if i in escarpments:
            bound = min(MAX_ESCARPMENT, 96+stage_id*3)
            magnitude = rng.randint(max(MAX_STEP+2,bound-16),bound)
        else:
            magnitude = rng.randint(max(4, bound*3//4), bound)
        sign = direction if i <= turn else -direction
        y = max(140, min(980, y + sign*magnitude))
        result.append(replace(seg,y=y))
    return tuple(result)
