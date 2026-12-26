"""Progressão individual por campanha, independente de Pygame e da pontuação."""
from dataclasses import dataclass
from constants import CHARACTERS

MAX_LEVEL = 20
# Curva cumulativa crescente: 0, 160, 380, 660, ...
THRESHOLDS = tuple(160 * n + 30 * n * (n - 1) for n in range(MAX_LEVEL))
GROWTH = {"happidoh": (5, 1, 4), "form": (6, 2, 3), "forty": (8, 2, 3)}
GROWTH.update(neria=(5,1,4),liana=(4,2,3))
SCROLL_XP = 15
TUNNEL_XP = 25
CLEAR_XP = 100


def level_for_xp(xp):
    return sum(xp >= threshold for threshold in THRESHOLDS) or 1


def hero_stats(hero, level=1):
    """Nova ficha; geometria, mobilidade, defesa e custos permanecem iguais."""
    if not 1 <= level <= MAX_LEVEL:
        raise ValueError("Nível inválido")
    stats = dict(CHARACTERS[hero])
    for attr, growth in zip(("hp", "attack_dmg", "stamina"), GROWTH[hero]):
        stats[attr] += growth * (level - 1)
    return stats


@dataclass(frozen=True)
class Experience:
    amount: int
    old_level: int
    new_level: int


class Progression:
    def __init__(self):
        self._xp = dict.fromkeys(CHARACTERS, 0)
        self._claimed = {hero: set() for hero in CHARACTERS}

    def xp(self, hero):
        return self._xp[hero]

    def level(self, hero):
        return level_for_xp(self.xp(hero))

    def stats(self, hero):
        return hero_stats(hero, self.level(hero))

    def bar(self, hero):
        """XP dentro do nível atual, meta; nível máximo mostra barra cheia."""
        level = self.level(hero)
        if level == MAX_LEVEL:
            return 1, 1
        start = THRESHOLDS[level - 1]
        return self.xp(hero) - start, THRESHOLDS[level] - start

    def catch_up(self, party):
        """Treino entre fases: reserva fica até três níveis atrás do líder.
        Não cria eventos de combate nem recompensas de inventário.
        """
        floor=max(1,max(self.level(hero) for hero in party)-3)
        for hero in party:
            self._xp[hero]=max(self._xp[hero],THRESHOLDS[floor-1])

    def award(self, hero, stage, event, amount):
        old = self.level(hero)
        key = (stage, event)
        if event is None or key in self._claimed[hero] or amount <= 0:
            return Experience(0, old, old)
        self._claimed[hero].add(key)
        gained = min(int(amount), THRESHOLDS[-1] - self.xp(hero))
        self._xp[hero] += gained
        return Experience(gained, old, self.level(hero))
