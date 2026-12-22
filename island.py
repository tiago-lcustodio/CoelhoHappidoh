"""Travessias locais da ilha: não impõem pressão temporal ao restante da fase."""
import pygame

def install(level):
    stage=level["stage_id"]
    if stage==27:
        # Água apenas na porção terminal de uma galeria ampla. O restante do
        # mesmo piso é seco e permite recuperar o fôlego sem usar uma escada.
        choices=[]
        for c in level.get("caverns",()):
            for y,lo,hi in c["floors"]:
                if hi-lo<440:continue
                a,b=sorted((c["face"]+c["sign"]*(lo+100),c["face"]+c["sign"]*(hi-60)))
                if b-a<280:continue
                r=pygame.Rect((a+b)//2-100,y-90,200,90)
                if any(r.colliderect(p) for p in level["platforms"]):continue
                if any(r.collidepoint(o.x,o.feet-20) for k in ("quest_actions","gear_caches","cavern_links","cavern_exits","springs") for o in level.get(k,())):continue
                choices.append((abs(r.centerx-level["width"]*.63),r))
        if choices:
            water=min(choices,key=lambda p:p[0])[1]
            level["island_water"]=water;level["island_breath"]=5.
            from entities import Pickup
            p=Pickup(water.centerx-11,water.bottom-35,"relic")
            p.xp_key="island:nascente:relic";p.route="cavern";p.t=0
            level["pickups"].append(p)
    if stage==29:
        # Correntes de vento marcadas em setores, com duração e alcance da
        # planagem já homologada. A rota a pé continua disponível.
        ground=level["ground"]
        zones=[]
        for fraction in (.33,.73):
            a=min(ground[1:-2],key=lambda r:abs(r.centerx-level["width"]*fraction))
            b=ground[ground.index(a)+1]
            zones.append(pygame.Rect(a.left,min(a.top,b.top)-650,b.right-a.left,max(a.top,b.top)-min(a.top,b.top)+650))
        level["island_glide"]=zones

def prepare(level,p):
    if any(r.collidepoint(p.rect.centerx,p.rect.centery) for r in level.get("island_glide",())):p.glide_allowed=True

def aftermath(level,p,sounds,dt):
    water=level.get("island_water")
    if water is None:return
    submerged=water.collidepoint(p.rect.centerx,p.rect.top)
    level["island_breath"]=max(0.,level["island_breath"]-dt) if submerged else min(5.,level["island_breath"]+dt*2)
    if submerged and not level["island_breath"]:p.take_damage(20,sounds,blockable=False)

def draw(screen,level,cam_x,cam_y):
    ox,oy=round(cam_x),round(cam_y)
    water=level.get("island_water")
    if water is not None:
        r=water.move(-ox,-oy)
        if screen.get_rect().colliderect(r):
            screen.blit(water_surface(r.size),r)
            pygame.draw.line(screen,(133,205,216),r.topleft,r.topright,3)
    for zone in level.get("island_glide",()):
        r=zone.move(-ox,-oy)
        if not screen.get_rect().colliderect(r):continue
        for x in range(r.left+80,r.right,170):
            if -20<x<screen.get_width()+20:
                y=max(80,min(screen.get_height()-70,r.bottom-110))
                for n in range(3):
                    pygame.draw.lines(screen,(176,216,206),False,[(x-12,y-n*17),(x,y-10-n*17),(x+12,y-n*17)],2)

from functools import lru_cache
@lru_cache(maxsize=4)
def water_surface(size):
    s=pygame.Surface(size,pygame.SRCALPHA);s.fill((44,125,150,100));return s

def hint(level,p):
    water=level.get("island_water")
    if water is not None and water.inflate(120,100).colliderect(p.rect):
        return f"Água profunda • fôlego {level['island_breath']:.1f}s"
    if getattr(p,"glide_allowed",False) and level.get("island_glide"):
        return f"ESPAÇO no ar • planagem {getattr(p,'glide_meter',8.):.1f}s"
    return ""
