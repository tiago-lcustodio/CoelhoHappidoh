"""Desafios navais e de fortaleza com aviso antes de cada disparo.
Nenhum inimigo ou prêmio anterior é substituído; área segura permanece livre.
"""
from dataclasses import dataclass
import math
import pygame
from entities import Projectile
from world_art import vessel

@dataclass
class Battery:
    x:int
    y:int
    naval:bool
    damage:int
    timer:float=0.
    target:int|None=None
    phase:str="idle"
    def update(self,p,dt,shots,sounds,naval_y=None):
        if abs(p.rect.centerx-self.x)>620 or abs(p.rect.bottom-self.y)>125 or p.safe_camp:
            self.timer=0.;self.target=None;self.phase="idle"
            return
        self.timer+=dt
        if self.phase=="idle" and self.timer>=1.2:
            self.target=max(self.x-155,min(self.x+155,p.rect.centerx))
            self.phase="warning";self.timer=0.
        elif self.phase=="warning" and self.timer>=1.1:
            sx=self.x-(90 if self.naval else 130)
            sy=(naval_y if naval_y is not None else self.y-147) if self.naval else self.y-56
            tx=self.target;ty=self.y-43
            dist=math.hypot(tx-sx,ty-sy);v=7.0 if self.naval else 8.0
            shots.append(Projectile(sx,sy,(tx-sx)*v/dist,(ty-sy)*v/dist,self.damage,False,(240,161,82),dist/v/60+.6,9))
            sounds.play("dart")
            self.phase="cooldown";self.timer=0.;self.target=None
        elif self.phase=="cooldown" and self.timer>=2.8:
            self.phase="idle";self.timer=0.

def install(level,theme,diff):
    sid=level["stage_id"]
    level["batteries"]=[];level["interiors"]=[];level["interior_zones"]=[]
    if theme not in ("dark_castle","ships"):return
    naval=theme=="ships"
    if naval and sid<13:return
    ps=level["platforms"]
    objects=[o for k in ("portals","hatches","secret_doors","chests","gear_caches","quest_actions","cavern_exits","cavern_links","springs") for o in level.get(k,())]
    def safe(r):
        return (not any(r.colliderect(p) for p in ps)
                and not r.colliderect(level["camp"].inflate(240,100))
                and not any(r.inflate(60,40).collidepoint(o.x,o.feet-25) for o in objects)
                and not any(r.left-45<l.x<r.right+45 and l.top<r.bottom and l.bottom>r.top for l in level["ladders"])
                and not any(r.left-70<v.x<r.right+70 and v.y<r.bottom and v.base_y>r.top for v in (*level["vines"],*level.get("sky_vines",())))
                and not any(r.colliderect(p.rect) for p in level["pickups"]))
    candidates=[]
    for g in level["ground"][1:-1]:
        for x in range(g.left+180,g.right-180,130):
            r=pygame.Rect(x-150,g.top-265,300,265)
            if safe(r):candidates.append((r,g))
    for fraction in ((.27,.68) if sid<20 else (.24,.54,.81)):
        options=[(r,g) for r,g in candidates if all(abs(b.x-r.centerx)>950 for b in level["batteries"])]
        if not options:break
        r,g=min(options,key=lambda a:abs(a[0].centerx-level["width"]*fraction))
        level["batteries"].append(Battery(r.centerx,g.top,naval,round((12 if sid<20 else 16)*diff["dmg"])))
        if not naval:
            # Um teto real delimita um salão, com entradas abertas dos dois lados.
            # Mantém 190px de passagem: suficiente para saltar e usar as habilidades.
            roof=pygame.Rect(r.x,g.top-220,r.w,24)
            level["interiors"].append(pygame.Rect(r.x,roof.y,r.w,220))
            ps.append(roof)
    # Alas internas de maior extensão. Teto sólido apenas nos salões
    # validados; as demais alas têm fundo arquitetônico sem bloquear rotas.
    if not naval:
        windows={5:((.35,.60),),10:((.15,.43),(.62,.78)),15:((.22,.65),),
                 20:((.08,.36),(.48,.80)),25:((.18,.72),),28:((.12,.45),(.53,.86)),30:((.1,.78),)}
        for g in level["ground"][1:-1]:
            f=g.centerx/level["width"]
            if any(a<=f<=b for a,b in windows.get(sid,())):
                level["interior_zones"].append(pygame.Rect(g.x,g.top-760,g.w,760))
    # Baterias são colocadas apenas em corredores sem objetos e fora do acampamento.

def naval_waterline(stage,height):
    return 385 if stage in (22,23) else height-258

def update(level,p,dt,shots,sounds,cam_y=None,height=720):
    muzzle_y=None if cam_y is None else cam_y+naval_waterline(level["stage_id"],height)-12
    for b in level.get("batteries",()):b.update(p,dt,shots,sounds,muzzle_y)

def draw_background(surf,level,cx,cy):
    d=pygame.draw;view=surf.get_rect()
    for zone in level.get("interior_zones",()):
        r=zone.move(-round(cx),-round(cy))
        if not r.colliderect(view):continue
        d.rect(surf,(46,48,53),r)
        clip=r.clip(view)
        for y in range(r.y+((clip.top-r.y)//42)*42,clip.bottom,42):
            d.line(surf,(62,62,66),(clip.left,y),(clip.right,y),1)
            start=r.left+((y-r.top)//42%2)*40
            for x in range(start+((clip.left-start)//80)*80,clip.right,80):
                if r.left<=x<r.right:d.line(surf,(62,62,66),(x,y),(x,min(r.bottom,y+42)),1)
        for x in range(r.left+95,r.right-55,210):
            if not -100<x<surf.get_width()+100:continue
            wy=r.bottom-275
            d.ellipse(surf,(85,87,93),(x-40,wy-40,80,80))
            d.rect(surf,(85,87,93),(x-40,wy,80,140))
            d.ellipse(surf,(28,32,41),(x-30,wy-30,60,60))
            d.rect(surf,(28,32,41),(x-30,wy,60,130))
            d.line(surf,(96,92,80),(x,wy-20),(x,wy+130),5)
            d.line(surf,(96,92,80),(x-30,wy+48),(x+30,wy+48),5)
            d.line(surf,(137,106,71),(x+70,wy+83),(x+70,wy+108),5)
            d.circle(surf,(223,149,70),(x+70,wy+77),7)
        for x in (r.left,r.right-16):
            d.rect(surf,(79,77,75),(x,r.top,16,r.h))
    for interior in level.get("interiors",()):
        r=interior.move(-round(cx),-round(cy))
        if not r.colliderect(view):continue
        d.rect(surf,(57,58,62),r)
        for yy in range(r.top,r.bottom,26):
            d.line(surf,(77,74,72),(r.left,yy),(r.right,yy),1)
            for xx in range(r.left+(30 if (yy-r.top)//26%2 else 0),r.right,60):
                d.line(surf,(75,71,69),(xx,yy),(xx,min(r.bottom,yy+26)),1)
        for x in (r.left+12,r.right-36):
            d.rect(surf,(98,91,77),(x,r.top,24,r.h))
        for x in (r.left+73,r.right-73):
            d.ellipse(surf,(32,35,40),(x-18,r.top+45,36,62))
            d.rect(surf,(32,35,40),(x-18,r.top+76,36,30))
            d.line(surf,(163,124,72),(x,r.top+132),(x,r.top+153),4)
            d.circle(surf,(238,162,74),(x,r.top+128),7)
    for b in level.get("batteries",()):
        x,y=b.x-round(cx),b.y-round(cy)
        if b.naval and -260<x<surf.get_width()+260:
            from world_art import COLORS,tone
            stage=level["stage_id"];water=naval_waterline(stage,surf.get_height())
            color=(81,81,96) if stage==23 else (104,99,89) if stage==22 else COLORS["ships"][3]
            vessel(surf,x-125,water,145,color)
            # Water wash hugs the hull; the cannon belongs to the deck.
            for offset,width in ((-135,60),(-68,85),(-14,44)):
                d.arc(surf,tone(color,26),(x+offset,water+8,width,9),0,math.pi,2)
            d.line(surf,tone(color,-29),(x-101,water-17),(x-90,water-12),6)
            if b.phase=="warning":d.circle(surf,(240,177,74),(x-90,water-12),5)

def draw(surf,level,cx,cy):
    d=pygame.draw
    for b in level.get("batteries",()):
        x=b.x-round(cx);y=b.y-round(cy)
        if not -220<x<surf.get_width()+220:continue
        if not b.naval:
            d.rect(surf,(83,76,66),(x-158,y-79,34,32),border_radius=4)
            d.line(surf,(158,132,86),(x-151,y-63),(x-111,y-55),7)
        if b.phase=="warning":
            tx=b.target-round(cx)
            d.line(surf,(236,167,70),(tx-28,y-5),(tx+28,y-5),4)
            d.line(surf,(236,167,70),(tx,y-65),(tx,y-15),2)
            d.polygon(surf,(248,192,91),[(tx-8,y-23),(tx+8,y-23),(tx,y-10)])
            d.circle(surf,(250,207,113),(tx,y-75),8,2)
