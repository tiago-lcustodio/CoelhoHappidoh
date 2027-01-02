"""Progressão individual por campanha, independente de Pygame e da pontuação."""
from dataclasses import dataclass
from constants import CHARACTERS

MAX_LEVEL = 20
# Primeiros níveis próximos da curva homologada; o final exige a jornada
# inteira, não apenas a exploração intensa dos primeiros biomas.
LEGACY_THRESHOLDS = tuple(160*n+30*n*(n-1) for n in range(MAX_LEVEL))
XP_CURVE = 2
THRESHOLDS = (0,160,380,750,1250,1900,2700,3650,4750,6000,7400,8950,10650,12500,14500,16650,18950,21400,24000,26750)

ATTRIBUTE_NAMES=("vigor","forca","destreza","foco","resistencia")
ATTRIBUTE_LABELS=("VIG","FOR","DES","FOC","RES")
# Base, evolução a cada cinco níveis, atributo de dano, stamina por RES.
# Os valores iniciais de combate continuam os da identidade de cada classe.
BUILD={
    "happidoh":((9,7,13,8,10),(5,3,5,3,5),"destreza",4),
    "forty":((15,15,6,6,13),(8,10,2,2,5),"forca",3),
    "form":((11,6,9,15,11),(6,2,3,10,5),"foco",3),
    "neria":((10,9,12,9,12),(5,4,5,4,5),"destreza",4),
    "liana":((8,7,16,10,12),(4,3,10,4,5),"destreza",3),
}

def attributes(hero,level=1):
    if not 1<=level<=MAX_LEVEL:raise ValueError("Nível inválido")
    base,points,_,_=BUILD[hero]
    return {k:v+g*(level-1)//5 for k,v,g in zip(ATTRIBUTE_NAMES,base,points)}

def legacy_xp_to_current(xp):
    # Mantém nível e proporção da barra (inclusive heróis no máximo).
    level=sum(xp>=v for v in LEGACY_THRESHOLDS) or 1
    if level>=MAX_LEVEL:return THRESHOLDS[-1]
    lo,hi=LEGACY_THRESHOLDS[level-1:level+1]
    newlo,newhi=THRESHOLDS[level-1:level+1]
    return newlo+(xp-lo)*(newhi-newlo)//(hi-lo)

SCROLL_XP = 15
TUNNEL_XP = 25
CLEAR_XP = 100


def level_for_xp(xp):
    return sum(xp >= threshold for threshold in THRESHOLDS) or 1


def hero_stats(hero, level=1):
    """Derivação determinística: a classe define a base, o nível os atributos.
    Mobilidade, salto, ritmo e colisões permanecem homologados; equipamento
    modifica a ficha resultante, não os atributos naturais.
    """
    current=attributes(hero,level)
    initial=attributes(hero,1)
    delta={k:current[k]-initial[k] for k in ATTRIBUTE_NAMES}
    stats=dict(CHARACTERS[hero])
    _,_,damage_attr,stamina_factor=BUILD[hero]
    stats["hp"]+=5*delta["vigor"]
    stats["attack_dmg"]+=delta[damage_attr]
    stats["stamina"]+=stamina_factor*delta["resistencia"]
    stats["defense"]=round(stats["defense"]+min(.03,.0015*delta["resistencia"]),4)
    stats["regen"]=round(stats["regen"]+min(3.,.10*delta["foco"]),2)
    stats["guard_bonus"]=round(stats["guard_bonus"]+min(.02,.001*delta["forca"]),3)
    stats["dodge_cost"]-=min(2,delta["destreza"]//9)
    return stats

def next_gains(hero,level):
    if level>=MAX_LEVEL:return {}
    a,b=hero_stats(hero,level),hero_stats(hero,level+1)
    return {k:round(b[k]-a[k],4) for k in ("hp","attack_dmg","stamina","defense","regen")}

TRAINING_EVENT="training:clear"
def training_target(stage):return 5+stage//5
def training_xp(stage,level):
    from stage_catalog import recommended_level
    gap=max(0,level-recommended_level(stage)-3)
    return max(60,((120+stage*12)*max(1,4-gap))//4)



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

    def training_available(self,hero,stage):
        return (self.level(hero)<MAX_LEVEL and (stage,"clear") in self._claimed[hero]
                and (stage,TRAINING_EVENT) not in self._claimed[hero])

    def award(self, hero, stage, event, amount):
        old = self.level(hero)
        key = (stage, event)
        if event is None or key in self._claimed[hero] or amount <= 0:
            return Experience(0, old, old)
        self._claimed[hero].add(key)
        gained = min(int(amount), THRESHOLDS[-1] - self.xp(hero))
        self._xp[hero] += gained
        return Experience(gained, old, self.level(hero))
