"""Planta determinística de trechos; sem dependência de Pygame."""
from dataclasses import dataclass
import random
from stage_catalog import CAVALRY_STAGES

LEVEL_WIDTH = 10400
GROUND_Y = 550
LOWER_Y = 692
DECK_DEPTH = 22
MAX_GAP = 116
MAX_STEP = 18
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


def make_layout(stage_id, theme, seed):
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
    final_y = GROUND_Y if abs(y-GROUND_Y) <= MAX_STEP else y
    result.append(Segment(i, x, LEVEL_WIDTH-x, final_y, 0, "arena"))
    return tuple(result)
