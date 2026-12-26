"""Grupo durante uma tentativa: sem IA, sem alterar a bolsa ou as sementes."""
from dataclasses import dataclass, field
import pygame
from constants import HERO_ORDER as CHAR_ORDER, CHARACTERS
from progression import hero_stats

@dataclass(frozen=True)
class Support:
    name: str
    cost: int
    cooldown: float
    color: tuple
    description: str

SUPPORT={
    "happidoh":Support("Corte de apoio",16,9.,(110,211,189),"Golpe rápido de curto alcance"),
    "forty":Support("Cobertura de escudo",18,12.,(230,193,104),"Reduz o próximo golpe bloqueável por 4 s"),
    "form":Support("Dardo de apoio",17,10.,(140,195,244),"Disparo à distância; para em paredes"),
}
SUPPORT.update(neria=Support("Cobertura de bastão",15,9.,(191,132,164),"Golpe de cobertura"),
    liana=Support("Flecha certeira",17,10.,(169,205,116),"Disparo de longa distância"))
SUPPORT_DURATION=1.15
SHARED_COOLDOWN=3.
SUPPORT_XP=15
PARTICIPATION_XP=35
COOP_COINS=20

@dataclass
class Vitals:
    hp_missing: int=0
    stamina_missing: float=0.
    secondary_cd: float=0.
    dash_cd: float=0.
    stamina_delay: float=0.
    ultimate_cd: float=0.
    supply_cd: dict=field(default_factory=dict)
    tonic_boost: float=0.

@dataclass
class PartySession:
    """Recursos individuais congelados na reserva; apenas o líder regenera."""
    vitals: dict=field(default_factory=dict)
    cooldowns: dict=field(default_factory=dict)
    shared_cd: float=0.
    contributors: set=field(default_factory=set)
    supported: set=field(default_factory=set)
    effects: list=field(default_factory=list)

    def remember(self,p):
        self.vitals[p.char_id]=Vitals(max(0,p.max_hp-p.hp),max(0.,p.max_stamina-p.stamina),
                                    p.secondary_cd,p.dash_cd,p.stamina_delay,p.ultimate_cd,dict(p.supply_cd),p.tonic_boost)

    def restore(self,p):
        v=self.vitals.get(p.char_id,Vitals())
        p.hp=max(1,p.max_hp-v.hp_missing)
        p.stamina=max(0.,p.max_stamina-v.stamina_missing)
        p.secondary_cd=v.secondary_cd
        p.dash_cd=v.dash_cd
        p.stamina_delay=v.stamina_delay
        p.ultimate_cd=v.ultimate_cd
        p.supply_cd.update(v.supply_cd)
        p.tonic_boost=v.tonic_boost

    def resources(self,hero,campaign,active):
        if hero==active.char_id:return active.hp,active.max_hp,active.stamina,active.max_stamina
        cfg=campaign.inventory.stats(hero,hero_stats(hero,campaign.progress.level(hero)))
        v=self.vitals.get(hero,Vitals())
        return max(1,cfg["hp"]-v.hp_missing),cfg["hp"],max(0,cfg["stamina"]-v.stamina_missing),cfg["stamina"]

    @staticmethod
    def slots(party,active):
        return tuple(h for h in CHAR_ORDER if h!=active and h in party)

    def remaining(self,hero):
        return max(self.shared_cd,self.cooldowns.get(hero,0.))

    def tick(self,dt):
        self.shared_cd=max(0.,self.shared_cd-dt)
        for h in self.cooldowns:self.cooldowns[h]=max(0.,self.cooldowns[h]-dt)
        for effect in self.effects:effect.elapsed+=dt
        self.effects[:]=[e for e in self.effects if e.elapsed<SUPPORT_DURATION]

    def activate(self,hero,p,position=None):
        spec=SUPPORT[hero]
        if self.remaining(hero)>0 or not p._spend_stamina(spec.cost):return False
        self.cooldowns[hero]=spec.cooldown
        self.shared_cd=SHARED_COOLDOWN
        x,feet=position if position is not None else (p.rect.centerx,p.rect.bottom)
        self.effects.append(Appearance(hero,x,feet,p.facing))
        return True

@dataclass
class Appearance:
    hero: str
    x: int
    feet: int
    facing: int
    elapsed: float=0.


def support_position(p,platforms):
    """Avança somente até um ponto com apoio e espaço livre para o aliado."""
    x,feet=p.rect.midbottom
    for distance in (42,36,30,24):
        target=x+p.facing*distance
        floors=[r for r in platforms if r.left+15<=target<=r.right-15 and abs(r.top-feet)<=22]
        for floor in sorted(floors,key=lambda r:abs(r.top-feet)):
            body=pygame.Rect(target-15,floor.top-66,30,66)
            sweep=pygame.Rect(min(x,target)-8,floor.top-61,abs(target-x)+16,61)
            if not any(body.colliderect(r) or sweep.colliderect(r) for r in platforms):
                return target,floor.top
    return None

def camp_zone(level):
    if not level or level.get("room_id") or "camp" not in level:return None
    return level["camp"]


def in_camp(level,p):
    zone=camp_zone(level)
    return bool(zone and p and p.hp>0 and p.attachment is None and
                zone.left+12<=p.rect.centerx<=zone.right-12 and abs(p.rect.bottom-zone.bottom)<=7)


def install_camp(level):
    """Usa a primeira faixa livre do segmento do checkpoint, sem mudar loot/IDs."""
    cp=level["checkpoint"]
    base=next(g for g in level["ground"] if g.left<=cp.x<g.right)
    zone=level["camp"]
    left_side=zone.centerx<base.centerx
    # Manter patrulhas fora da área de descanso; não remover adversários.
    for e in level["enemies"]:
        if e.rect.bottom!=base.top or not base.left<=e.rect.centerx<base.right:continue
        if e.kind in ("nogard_cavalry","nogard_boss"):continue
        if left_side:
            e.patrol_left=max(e.patrol_left,zone.right+100)
        else:
            e.patrol_right=min(e.patrol_right,zone.left-100)
        e.rect.x=max(e.patrol_left,min(e.rect.x,e.patrol_right-e.rect.width))
        e.pos_x=float(e.rect.x)


# Conversas de campo, sem acrescentar biografias ou personagens não canônicos.
def camp_conversation(active,other,stage):
    from stage_catalog import STAGE_BY_ID
    theme=STAGE_BY_ID[stage].theme
    settings={
        "deep_forest":"O bosque guarda passagens que não se veem de longe.",
        "meadow":"Nas clareiras somos visíveis. Convém observar os acessos.",
        "wetland":"Nos baixios, o terreno firme pode esconder a entrada de uma galeria.",
        "ships":"As cargas e passadiços oferecem abrigo, mas não podemos baixar a guarda.",
        "desert":"O vento muda o alcance dos saltos. Vamos usar os patamares.",
        "dark_castle":"A fortaleza adiante terá uma defesa mais forte. Guardemos recursos.",
    }
    setting=settings[theme]
    if stage>=16:setting+=" O estreito está próximo."
    answer={
        "happidoh":"Posso reconhecer um caminho alto. Se necessário, chame meu corte de apoio.",
        "forty":"Não precisam avançar sozinhos. Meu escudo pode cobrir um golpe perigoso.",
        "form":"Vou observar os sinais e as distâncias. Posso lançar um dardo quando precisar.",
        "neria":"Um caminho de volta seguro vale mais que um atalho sem saída.",
        "liana":"Observe o terreno antes de atirar. O vento e os rastros também contam uma história.",
    }[other]
    return f"{CHARACTERS[active]['name']}: {setting}",f"{CHARACTERS[other]['name']}: {answer}"
