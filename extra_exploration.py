"""Rotas extras aditivas: mirantes ligados por corda e poços subterrâneos."""
from dataclasses import dataclass
import random
import pygame
from exploration import Portal,Ladder,Vine,choose_access
from treasure import Chest

@dataclass(frozen=True)
class Hatch(Portal):
    def revealed(self,c,stage):
        return c.inventory.claimed(stage,"hatch:"+self.id)
    def draw(self,surf,cam_x,cam_y,revealed):
        x=self.x-round(cam_x);y=self.feet-round(cam_y)
        if not -50<x<surf.get_width()+50 or not -50<y<surf.get_height()+50:return
        d=pygame.draw
        # Ranhura discreta, legível quando o jogador olha para baixo.
        d.line(surf,(72,57,43),(x-22,y-1),(x+22,y-1),3)
        d.line(surf,(153,124,77),(x-9,y-6),(x+9,y-6),2)
        if revealed:
            d.rect(surf,(78,59,45),(x-25,y-16,50,16),border_radius=3)
            d.rect(surf,(208,171,102),(x-25,y-16,50,16),2,border_radius=3)
            d.polygon(surf,(231,192,108),[(x-8,y-30),(x+8,y-30),(x,y-20)])

def install(level,theme):
    sid=level["stage_id"];rng=random.Random(level["seed"] ^ (sid*0x83F1))
    level["hatches"]=[]
    level["sky_vines"]=[]
    # Porta discreta com acesso real a outro nível, localizada fora da clareira inicial.
    x,y=choose_access(level,rng.uniform(.20,.76),("ground","lower"))
    name="Escotilha inferior" if theme=="ships" else "Fenda sob o terreno"
    level["hatches"].append(Hatch("depth",x,y,name))
    if level.get("maritime") or level.get("legacy_layout") or sid<2:return
    # Procura setor amplo completamente desobstruído para adicionar uma rota
    # vertical sem modificar as superfícies principais da v0.43.
    candidates=[]
    for base in level["ground"][1:-1]+level["ground"][:1]:
        if base.height<=36 or base.width<780:continue
        for start in range(base.left+150,base.right-150-480+1,50):
            y=base.top-330
            a=pygame.Rect(start,y,130,22)
            b=pygame.Rect(a.right+220,y,130,22)
            clearance=pygame.Rect(start-65,y-230,b.right-start+100,305)
            shaft=pygame.Rect(a.left-49,a.top-72,40,base.top-a.top+72)
            if any(clearance.colliderect(p) or shaft.colliderect(p) for p in level["platforms"]):continue
            if clearance.colliderect(level["camp"]):continue
            if any(abs(o.x-a.left)<120 and abs(o.feet-base.top)<80 for o in level["hatches"]+level["portals"]+level["secret_doors"]):continue
            candidates.append((base,a,b))
    if not candidates:return
    inland=[c for c in candidates if c[0].left>0]
    base,a,b=rng.choice(inland or candidates)
    level["platforms"].extend((a,b))
    level["ledges"].extend(((a,base.top,"mirante"),(b,base.top,"mirante")))
    level["ladders"].append(Ladder(a.left-29,a.top,base.top,a.left+25))
    rope=Vine(a.right+110,a.top-210,165,a.top,theme in ("deep_forest","meadow","wetland"))
    level["sky_vines"].append(rope)
    level["sky_route"]=(a,b)
    # A recompensa exige atravessar o vão, não apenas subir a escada.
    loot=(("coin",18+sid),("ore" if sid%2 else "herbs",1),("lore",1)) if sid%3==0 else (("coin",18+sid),("amber",1),("map",1))
    level["chests"].append(Chest("chest:sky",b.centerx,b.top,loot))

def build_depth(stage,portal,seed,theme):
    from entities import Pickup
    # O jogador entra no alto e desce 500 px por uma escada real.
    top=pygame.Rect(0,430,320,24);floor=pygame.Rect(0,930,1280,200)
    platforms=[top,floor,pygame.Rect(480,755,170,22),pygame.Rect(720,645,170,22)]
    items=[]
    for n,(kind,x,y) in enumerate((("herbs",575,755),("ore",800,645),("coin",700,930))):
        p=Pickup(x,y-35,kind);p.route="secret";p.t=0;p.xp_key=f"secret:depth:item:{n}";items.append(p)
    loot=[("coin",25+stage*2),("herbs" if stage%2 else "ore",2),("lore",1)]
    if stage%2==0:loot.append(("map",1))
    if stage>=12:loot.append(("relic",1))
    if stage in (14,18,20,24,25,27,29,30):loot.append(("artifact",1))
    return dict(stage_id=stage,width=1280,ground_y=430,seed=seed,fall_limit=1110,
        segments=(),tunnels=[],lookouts=[],discovered_tunnels=set(),platforms=platforms,ground=[top,floor],
        ledges=[(p,930,"apoio") for p in platforms[2:]],transition_steps=[],moving_plats=[],crumble_plats=[],
        hazards=[],props=[],enemies=[],pickups=items,npc=None,checkpoint=pygame.Rect(-200,0,0,0),
        checkpoint_active=False,goal=pygame.Rect(-200,0,0,0),spawn=(145,358),
        ladders=[Ladder(349,430,930,295),Ladder(451,755,930,505)],vines=[],sky_vines=[],
        portals=[Portal("exit",90,430,"Voltar à passagem"),Portal("inner",770,930,"Galeria mais profunda")],chests=[Chest("chest:depth",1100,930,tuple(loot))],
        room_id="depth",room_name=portal.name)
