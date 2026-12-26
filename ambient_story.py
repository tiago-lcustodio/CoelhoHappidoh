"""Sinalização e objetos narrativos puramente visuais, sem alterar colisão/RNG."""
from dataclasses import dataclass
from functools import lru_cache
import pygame
from stage_catalog import STAGE_BY_ID

@dataclass(frozen=True)
class Landmark:
    x:int
    feet:int
    kind:str
    label:str=""
    theme:str=""

def install(level):
    stage=STAGE_BY_ID[level["stage_id"]]
    marks=[]
    grounds=level.get("ground",())
    solids=level["platforms"]
    obstacles=[level[k] for k in ("camp","goal","checkpoint") if isinstance(level.get(k),pygame.Rect)]
    if level.get("npc"):obstacles.append(level["npc"]["rect"])
    for ladder in level.get("ladders",()):
        obstacles.append(pygame.Rect(ladder.x-24,ladder.top,48,ladder.bottom-ladder.top))
    for key in ("portals","quest_actions","gear_caches"):
        for item in level.get(key,()):
            if hasattr(item,"x") and hasattr(item,"feet"):
                obstacles.append(pygame.Rect(item.x-30,item.feet-80,60,80))
    def place(floor,target,kind,label="",width=120,height=80):
        if floor.w<width+16:return False
        for delta in (0,75,-75,150,-150,225,-225,300,-300):
            x=max(floor.left+width//2+8,min(floor.right-width//2-8,round(target+delta)))
            rect=pygame.Rect(x-width//2,floor.top-height,width,height)
            if not any(p.top==floor.top and p.left<=rect.left and p.right>=rect.right for p in solids):continue
            if any(rect.colliderect(p) for p in solids) or any(rect.colliderect(r) for r in obstacles):continue
            if any(abs(m.x-x)<(width//2+100) and abs(m.feet-floor.top)<height for m in marks):continue
            marks.append(Landmark(x,floor.top,kind,label,stage.theme))
            return True
        return False

    if not grounds:return
    if level.get("room_id"):
        place(grounds[0],grounds[0].left+420,"sign",level.get("room_name","Câmara de passagem"),240,83)
        place(grounds[-1],grounds[-1].centerx+200,"shelter","",100,47)
        level["landmarks"]=tuple(marks);return
    first=grounds[0]
    # O nome vem do atlas, sem revelar destinos secretos antes da descoberta.
    for floor in grounds:
        if place(floor, floor.left+430,"sign",stage.name,240,83):break
    else:
        # Uma pequena placa elevada cabe onde não há espaço para o painel completo.
        for floor in grounds:
            if place(floor,floor.centerx,"sign",stage.name,130,83):break
    for fraction,label in ((.38,"← Retorno   Travessia →"),(.72,"← Retorno   Caminho →")):
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*fraction))[:4]:
            if place(floor,floor.centerx,"trail",label,195,70):break
    if stage.id==1:
        for floor in grounds[:4]:
            if place(floor,floor.left+210,"sign","S • Olhar abaixo",180,75):break
        for ladder in level.get("ladders",()):
            floor=next((r for r in grounds if r.left<=ladder.x<=r.right and abs(r.top-ladder.bottom)<12),None)
            if floor is not None and place(floor,ladder.x+115,"sign","W/S • Escada",160,75):break
    # As pequenas reservas aparecem em câmaras reais e nos pisos inferiores.
    for tunnel in level.get("tunnels",())[:3]:
        floor=tunnel.get("floor")
        if floor is not None:place(floor,floor.centerx,"shelter","",105,48)
    for gallery in level.get("caverns",())[:4]:
        for piece in gallery["pieces"]:
            if any(y==piece.top for y,_,_ in gallery["floors"]):
                if place(piece,piece.centerx,"shelter","",100,48):break
    # Mesmo fases sem câmaras extensas têm pequenas reservas nas superfícies.
    for fraction in (.24,.61):
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*fraction))[:4]:
            if place(floor,floor.centerx,"shelter","",105,48):break
    level["landmarks"]=tuple(marks)

@lru_cache(maxsize=128)
def board(label,theme,kind):
    size=17
    font=pygame.font.SysFont("georgia",size,bold=True)
    w=min(240,max(124,font.size(label)[0]+22))
    while font.size(label)[0]>w-16 and size>10:
        size-=1
        font=pygame.font.SysFont("georgia",size,bold=True)
    img=pygame.Surface((w,37),pygame.SRCALPHA)
    base=(73,49,35) if theme!="dark_castle" else (62,60,56)
    pygame.draw.rect(img,(34,29,24),(0,1,w,35),border_radius=4)
    pygame.draw.rect(img,base,(2,3,w-4,31),border_radius=3)
    pygame.draw.rect(img,(166,131,79),(2,3,w-4,31),1,border_radius=3)
    pygame.draw.line(img,(116,83,51),(8,29),(w-8,29),1)
    for x in (6,w-7):pygame.draw.circle(img,(179,153,99),(x,9),2)
    t=font.render(label,True,(247,221,163))
    img.blit(t,t.get_rect(center=(w//2,18)))
    return img

def draw(screen,level,cam_x,cam_y):
    ox,oy=round(cam_x),round(cam_y)
    visible=screen.get_rect().inflate(250,150)
    for mark in level.get("landmarks",()):
        x,y=mark.x-ox,mark.feet-oy
        if not visible.collidepoint(x,y):continue
        d=pygame.draw
        if mark.kind in ("sign","trail"):
            d.rect(screen,(50,40,30),(x-7,y-74,14,74),border_radius=2)
            d.line(screen,(130,96,57),(x-4,y-70),(x-4,y),3)
            b=board(mark.label,mark.theme,mark.kind)
            screen.blit(b,b.get_rect(midbottom=(x,y-40)))
        else:
            # Caixotes, manta dobrada e lanterna: abrigo/depósito, não itens coletáveis.
            d.rect(screen,(48,37,28),(x-49,y-28,37,28),border_radius=2)
            d.rect(screen,(130,91,51),(x-46,y-25,31,22))
            d.line(screen,(181,142,81),(x-44,y-23),(x-17,y-5),3)
            d.rect(screen,(73,66,48),(x-5,y-13,46,13),border_radius=5)
            d.rect(screen,(145,121,76),(x-3,y-12,17,10),border_radius=4)
            d.line(screen,(53,45,33),(x+27,y-12),(x+27,y),2)
            d.rect(screen,(56,48,34),(x+15,y-37,14,23),border_radius=3)
            d.rect(screen,(224,170,74),(x+18,y-32,8,14),border_radius=2)
            d.rect(screen,(101,80,49),(x+14,y-40,16,5),border_radius=2)
