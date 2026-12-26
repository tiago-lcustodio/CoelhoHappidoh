"""Segredos opcionais e domínio individual; IDs persistentes e independentes da semente."""
from dataclasses import dataclass
import pygame
from exploration import Portal, build_room, choose_access
from treasure import Chest


@dataclass(frozen=True)
class Secret:
    id: str
    stage: int
    title: str
    site: str = ""
    npc: str = ""
    clue: str = ""
    source: int = 0
    record: bool = False
    hero: str = ""

    @property
    def clue_event(self): return f"route:clue:{self.id}"
    @property
    def key_event(self): return f"route:key:{self.id}"
    @property
    def mechanism(self): return f"route:mechanism:{self.id}"
    @property
    def discovery(self): return f"secret:{self.id}:discovery"

    def known(self,c):
        return not self.site or c.inventory.claimed(self.stage,self.clue_event)

    def explored(self,c):
        return c.inventory.claimed(self.stage,self.discovery)

    def requirement(self,c):
        if not self.source:return True
        if self.record:return "record:1" in c.journal.facts[self.source]
        return c.inventory.claimed(self.source,self.key_event)

    def hint(self,c,hero=None):
        if self.hero:
            if self.hero=="happidoh":return "R • Entrada no alto, além do alcance de um salto comum"
            if not c.inventory.claimed(self.stage,self.mechanism):
                return ("Selo de ferro • cede a uma investida de escudo (secundário)" if self.hero=="forty"
                        else "Trava estreita • requer um dardo perfurante (secundário)")
        if not self.requirement(c):
            return f"Falta registro da fase {self.source}" if self.record else f"Falta chave da fase {self.source}"
        return "R • "+self.title

    def ready(self,c,hero):
        return (self.known(c) and self.requirement(c) and
                (not self.hero or self.hero=="happidoh" or c.inventory.claimed(self.stage,self.mechanism)))


SECRETS=(
    Secret("roots_archive",1,"Arquivo das Raízes","tocas_bosque","rima",
           "Na fase 1, em uma clareira adiante, há uma entrada entre raízes marcada por um círculo. Volte e procure a marca."),
    Secret("tidal_store",6,"Depósito da Maré","patio_leste","fisher",
           "Na fase 6, mais adiante, sob os patamares, há um depósito fechado. A chave está na primeira galeria da fase 9.",9),
    Secret("southern_archive",11,"Arquivo das Caravanas","refugio_sul","refuge",
           "O arquivo da fase 11 fica ao longo dos terraços. A segunda anotação da fase 14 contém a senha.",14,True),
    Secret("shipyard_cache",16,"Reserva dos Estaleiros","aldeia_ponta","carpenter",
           "Nos baixios da fase 16 há uma reserva antiga. A chave está na primeira galeria da fase 19.",19),
    Secret("scout_canopy",2,"Mirante do Batedor",hero="happidoh"),
    Secret("scout_wind",12,"Vigia do Batedor",hero="happidoh"),
    Secret("shield_vault",4,"Cofre do Defensor",hero="forty"),
    Secret("shield_gate",14,"Reserva do Defensor",hero="forty"),
    Secret("dart_archive",5,"Arquivo do Verificador",hero="form"),
    Secret("dart_lock",15,"Câmara de Contrapesos",hero="form"),
)
BY_ID={s.id:s for s in SECRETS}
BY_CONTACT={(s.site,s.npc):s for s in SECRETS if s.site}


@dataclass(frozen=True)
class HiddenDoor(Portal):
    @property
    def secret(self): return BY_ID[self.id]

    @property
    def target(self): return pygame.Rect(self.x-18,self.feet-65,36,60)

    def draw(self,surf,cam_x,cam_y,c):
        s=self.secret
        if not s.known(c):return
        x,y=self.x-round(cam_x),self.feet-round(cam_y)
        if not -50<x<surf.get_width()+50 or not -50<y<surf.get_height()+100:return
        color={"happidoh":(98,190,155),"forty":(193,146,88),"form":(115,181,217),"":(213,180,100)}[s.hero]
        if s.hero=="happidoh":
            # Estrutura leve de vigília: apoio visual, sem colisão extra.
            for dx in (-53,53):
                pygame.draw.line(surf,(85,63,43),(x+dx,y+22),(x+dx,y+202),7)
                pygame.draw.line(surf,(127,97,60),(x+dx,y+22),(x+dx//2,y+80),4)
        from field_houses import draw_facade
        from stage_catalog import STAGE_BY_ID
        draw_facade(surf,x,y,STAGE_BY_ID[s.stage].theme)
        r=pygame.Rect(x-27,y-72,54,72)
        pygame.draw.rect(surf,(55,53,48),r,border_radius=20)
        pygame.draw.rect(surf,color,r,3,border_radius=20)
        opened=s.requirement(c) and (not s.hero or s.hero=="happidoh" or c.inventory.claimed(s.stage,s.mechanism))
        pygame.draw.rect(surf,(24,31,35) if opened else (89,70,49),r.inflate(-12,-10),border_radius=14)
        pygame.draw.circle(surf,color,(x,y-38),10,2)
        if not opened:pygame.draw.line(surf,color,(x-9,y-38),(x+9,y-38),3)
        if s.explored(c):pygame.draw.circle(surf,(125,202,151),(x,y-58),4)


def install(level):
    from entities import Pickup
    stage=level["stage_id"]
    base=level["ground"][0]
    doors=[]
    for s in SECRETS:
        if s.stage==stage:
            if level.get("legacy_layout"):
                x,feet=base.right-46,base.top
                if s.hero:
                    x=390
                    if s.hero=="happidoh":
                        r=pygame.Rect(365,base.top-202,140,22)
                        level["platforms"].append(r)
                        level["ledges"].append((r,base.top,"mirante"))
                        x,feet=r.centerx,r.top
            elif s.hero=="happidoh":
                # Exclusividade vem da geometria: sem escada, cipó ou degrau
                # que alcance este mirante, 202 px acima do chão.
                candidates=[]
                for g in level["ground"][1:-1]:
                    if g.height<=36 or g.width<440:continue
                    for px in range(g.left+150,g.right-290+1,40):
                        r=pygame.Rect(px,g.top-202,140,22)
                        clearance=pygame.Rect(px-130,g.top-280,400,280)
                        if any(clearance.colliderect(p) for p in level["platforms"]):continue
                        if any(abs(v.x-r.centerx)<280 for v in level["vines"]):continue
                        if clearance.colliderect(level["camp"]):continue
                        candidates.append((abs(r.centerx-level["width"]*(.48 if stage==2 else .76)),r))
                if not candidates:
                    # Clareira inicial é reservada e continua sendo a última
                    # alternativa segura em sementes excepcionalmente apertadas.
                    g=level["ground"][0]
                    r=pygame.Rect(g.centerx-70,g.top-202,140,22)
                    candidates=[(0,r)]
                _,r=min(candidates,key=lambda pair:pair[0])
                base=next(g for g in level["ground"] if g.left<=r.left and r.right<=g.right)
                level["platforms"].append(r)
                level["ledges"].append((r,base.top,"mirante"))
                x,feet=r.centerx,r.top
            else:
                fraction={1:.38,4:.62,5:.72,6:.70,11:.56,14:.34,15:.65,16:.82}.get(stage,.55)
                kinds=("lower","ground") if stage in (4,6,14,16) else ("ground","lower") if stage in (5,15) else ("upper","ground") if stage==11 else ("ground","upper")
                x,feet=choose_access(level,fraction,kinds,doors)
            doors.append(HiddenDoor(s.id,x,feet,s.title))
        if s.source==stage and not s.record:
            t=level["tunnels"][0]
            x=t["deck"].left+int(t["deck"].width*.80)
            p=Pickup(x,t["floor"].top-35,"key")
            p.route="lower";p.xp_key=s.key_event;p.t=0
            level["pickups"].append(p)
    level["secret_doors"]=doors


def build_secret_room(stage,door,seed,theme):
    room=build_room(stage,door,seed,theme)
    s=door.secret
    loot=(("coin",30),("relic" if not s.hero else "amber",1),("tonic" if s.hero else "bandage",1))
    room["chests"]=[Chest(f"chest:{door.id}",1050,550,loot)]
    return room


def learn(c,site,resident,hero):
    c.inventory.mark(site.anchor,f"site:{site.id}:voice:{hero}:{resident.key}")
    s=BY_CONTACT.get((site.id,resident.key))
    if s and not s.known(c):
        c.inventory.mark(s.stage,s.clue_event)
        return s


def clear_count(c,hero):
    return sum(event=="clear" for _,event in c.progress._claimed[hero])


def mastery_awards(c):
    awards=[]
    for hero in c.story.party:
        for n,amount in ((3,30),(6,50),(10,75)):
            if clear_count(c,hero)>=n and c.inventory.collect(1,f"mastery:{hero}:{n}","coin",amount):
                awards.append((f"{hero.capitalize()}: {n} fases distintas",amount))
    if len(c.story.party)==3:
        for n,amount in ((1,45),(3,90)):
            if all(clear_count(c,h)>=n for h in c.story.party) and c.inventory.collect(1,f"mastery:party:{n}","coin",amount):
                awards.append((f"Grupo: {n} fases por herói",amount))
    return awards
