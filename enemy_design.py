"""Perfis e distribuição de inimigos em terreno de Oleakia."""
from dataclasses import dataclass


@dataclass(frozen=True)
class EnemyProfile:
    width: int
    height: int
    hp: int
    speed: float
    damage: int
    points: int


PROFILES = {
    "wolf": EnemyProfile(46,34,42,2.0,14,150),
    "scorpion": EnemyProfile(44,30,36,1.5,12,140),
    "nogard_scout": EnemyProfile(44,64,65,2.2,18,240),
    "nogard_archer": EnemyProfile(44,64,58,1.4,16,280),
    "nogard_guard": EnemyProfile(48,68,105,1.6,22,320),
    "nogard_lancer": EnemyProfile(46,68,88,1.7,23,360),
    "nogard_heavy": EnemyProfile(56,76,150,1.15,32,470),
    "nogard_cavalry": EnemyProfile(108,100,125,2.4,30,520),
    "nogard_boss": EnemyProfile(68,90,460,2.3,28,2500),
}
ADVANCED = {"nogard_lancer","nogard_heavy","nogard_cavalry","nogard_boss"}


def roster(stage, progress):
    if stage == 1:
        return ("wolf","wolf","nogard_scout") if progress < .5 else ("wolf","nogard_scout","nogard_guard")
    if stage == 2:
        return ("wolf","nogard_scout") if progress < .45 else ("nogard_scout","nogard_guard","wolf","nogard_lancer")
    if stage == 3:
        return ("scorpion","scorpion","nogard_scout","nogard_lancer") if progress < .45 else ("scorpion","nogard_scout","nogard_guard","nogard_lancer")
    if stage == 4:
        return ("nogard_scout","nogard_guard","nogard_archer","nogard_lancer","nogard_heavy")
    return ("nogard_guard","nogard_archer","nogard_lancer","nogard_heavy")


def forced_unit(stage, index, cavalry_index):
    if stage in (3,5) and index == cavalry_index:
        return "nogard_cavalry"
    if stage >= 2 and index == 5:
        return "nogard_lancer"
    if stage >= 4 and index == 4:
        return "nogard_heavy"
    return None
