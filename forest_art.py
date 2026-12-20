"""Aurenval: renderização vetorial modular, sem alterar a geometria de gameplay."""
from functools import lru_cache
import math
import pygame
from assets import get_assets


def available():
    a = get_assets()
    return a.scenery is not None and all(k in a.scenery_regions for k in
        ("oak","distant","ground","ledge","fern","bush","rock","mushroom","flower","grass"))


@lru_cache(maxsize=3)
def sky(width,height):
    # A luz difusa da manhã é desenhada uma só vez por resolução.
    gradient = pygame.Surface((1,height))
    for y in range(height):
        t = y/max(1,height-1)
        top, middle, bottom = (39,66,64),(144,170,137),(69,100,80)
        a,b,u = (top,middle,t*2) if t < .5 else (middle,bottom,(t-.5)*2)
        gradient.set_at((0,y),tuple(round(x+(z-x)*u) for x,z in zip(a,b)))
    return pygame.transform.smoothscale(gradient,(width,height))


@lru_cache(maxsize=8)
def mist_band(width,height,color):
    # Perfil gaussiano suave, sem retângulos ou faixas abruptas.
    s=pygame.Surface((1,height),pygame.SRCALPHA)
    for y in range(height):
        t=y/max(1,height-1)
        alpha=round(62*math.sin(math.pi*t)**2)
        s.set_at((0,y),(*color,alpha))
    return pygame.transform.smoothscale(s,(width,height))


def _tree_layer(surf,region,cam,ratio,spacing, sizes,base):
    width=surf.get_width()
    offset=cam*ratio
    left=math.floor(offset/spacing)-2
    right=math.ceil((offset+width)/spacing)+2
    for i in range(left,right):
        w,h=sizes[i%len(sizes)]
        jitter=(i*37%55)-27
        img=get_assets().scenery_region(region,(w,h))
        x=round(i*spacing-offset+jitter-w/2)
        surf.blit(img,(x,base-h+(i*17%22)))


@lru_cache(maxsize=1)
def _ray_surface(w,h):
    return pygame.Surface((w,h),pygame.SRCALPHA)


def draw_background(surf,cam_x,time_s):
    if not available():
        return False
    w,h=surf.get_size()
    surf.blit(sky(w,h),(0,0))
    # Três profundidades de árvores e bancos de bruma entre elas.
    _tree_layer(surf,"distant",cam_x,.08,78,((105,375),(125,430),(96,342)),h-90)
    veil=mist_band(w,255,(168,192,168))
    surf.blit(veil,(0,h-320+round(math.sin(time_s*.24)*16)))
    _tree_layer(surf,"distant",cam_x,.21,126,((150,520),(147,490),(176,550)),h-60)
    _tree_layer(surf,"oak",cam_x,.39,245,((270,590),(300,640),(235,540)),h-24)
    # Feixes largos e translúcidos, discretos e inclinados.
    rays=_ray_surface(w,h)
    rays.fill((0,0,0,0))
    for i in range(3):
        x=round((i*485-cam_x*.10+time_s*5)%(w+400))-200
        pygame.draw.polygon(rays,(238,231,174,16),[(x,0),(x+28,0),(x+270,h),(x+125,h)])
        pygame.draw.polygon(rays,(238,231,174,9),[(x-20,0),(x+49,0),(x+345,h),(x+75,h)])
    surf.blit(rays,(0,0))
    surf.blit(mist_band(w,170,(151,176,151)),(0,h-250+round(math.sin(time_s*.35)*9)))
    return True


def draw_platform(surf,rect):
    if not available():
        return False
    if rect.width <= 0 or rect.height <= 0:
        return True
    floating=rect.height<=36
    tile=get_assets().scenery_region("ledge" if floating else "ground",
                                    (128,min(240,rect.height)))
    # Repetir apenas o subsolo, sem esticar a vegetação da superfície.
    lower=tile.subsurface((0,64,128,176)) if rect.height>240 else None
    # Corte visual coincide rigorosamente com o retângulo de colisão.
    previous=surf.get_clip()
    surf.set_clip(previous.clip(rect))
    first=max(rect.left,rect.left+((previous.left-rect.left)//128)*128)
    for x in range(first,min(rect.right,previous.right),128):
        surf.blit(tile,(x,rect.top))
        if lower is not None:
            for y in range(rect.top+240,min(rect.bottom,previous.bottom),176):
                surf.blit(lower,(x,y))
    surf.set_clip(previous)
    return True


def draw_props(surf,props,cam_x,cam_y=0):
    if not available():
        return False
    a=get_assets()
    sizes={"bush":(58,36),"rock":(43,24),"tuft":(36,27),
           "mushroom":(29,24),"flower":(29,24)}
    mapping={"tuft":"fern"}
    for kind,px,py,seed in props:
        py-=round(cam_y)
        x=round(px-cam_x)
        if x < -80 or x > surf.get_width()+80:
            continue
        w,h=sizes.get(kind,(32,24))
        # Variações discretas e determinísticas; sem mexer na semente de fases.
        variant=seed%3
        size=(round(w*(.85+.15*variant)),round(h*(.85+.15*variant)))
        img=a.scenery_region(mapping.get(kind,kind),size)
        if img is not None:
            surf.blit(img,(x-size[0]//2,py-size[1]+2))
    return True


def draw_foreground(surf,cam_x,sheltered=()):
    if not available():
        return
    h=surf.get_height()
    grass=get_assets().scenery_region("grass",(135,63))
    for i in range(-1,surf.get_width()//154+3):
        x=round(i*154-(cam_x*.72%154))
        if any(x < room.right and x+grass.get_width() > room.left for room in sheltered):
            continue
        surf.blit(grass,(x,h-34))


def draw_weather_fog(surf,intensity,time_s):
    w,h=surf.get_size()
    # Separar as camadas móveis do HUD; intensidade não mexe na física.
    for i in range(2):
        band=mist_band(w,220+i*50,(187,209,197))
        band.set_alpha(round(115*intensity))
        y=h-240-i*55+round(math.sin(time_s*.28+i*1.9)*17)
        surf.blit(band,(0,y))
        band.set_alpha(255)
