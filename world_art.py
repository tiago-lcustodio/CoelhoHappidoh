"""Arte vetorial modular e parallax em camadas; cache limitado e sem geometria de jogo."""
from functools import lru_cache
import math
import random
import pygame
import forest_art

# céu superior/inferior, horizonte, primeiro relevo, segundo relevo, terreno, cobertura
COLORS = {
    "meadow": ((82,133,164),(221,222,182),(137,161,151),(106,143,109),(66,105,79),(108,82,58),(112,151,79)),
    "wetland": ((76,113,123),(184,201,181),(116,148,141),(83,126,116),(57,96,90),(76,72,54),(94,128,83)),
    "desert": ((83,139,163),(234,209,162),(155,178,172),(195,159,107),(155,112,77),(156,111,76),(224,183,119)),
    "ships": ((56,91,122),(186,198,185),(110,140,146),(58,107,125),(39,78,91),(87,61,43),(158,115,73)),
    "dark_castle": ((30,38,58),(126,127,142),(77,83,102),(60,65,81),(43,49,65),(61,62,72),(118,117,128)),
}

def tone(c,v):return tuple(max(0,min(255,x+v)) for x in c)

@lru_cache(maxsize=4)
def sky(theme,w,h):
    a,b,*_=COLORS[theme]
    s=pygame.Surface((1,h))
    for y in range(h):
        t=min(1,y/max(1,h*.78))
        s.set_at((0,y),tuple(round(x+(z-x)*t) for x,z in zip(a,b)))
    return pygame.transform.smoothscale(s,(w,h))

def hill(s,x,y,w,h,c,seed):
    rng=random.Random(seed)
    pts=[(x,y)]
    for i in range(11):
        t=i/10
        pts.append((x+int(t*w),y-int(math.sin(t*math.pi)*h*(.78+rng.random()*.22))))
    pts.extend(((x+w,y+180),(x,y+180)))
    pygame.draw.polygon(s,c,pts)

def tree(s,x,y,h,c):
    d=pygame.draw; w=h//5
    d.polygon(s,tone(c,-21),[(x-4,y),(x+5,y),(x+4,y-h+16),(x-2,y-h+16)])
    for side in (-1,1):
        d.line(s,tone(c,-21),(x,y-h//3),(x+side*w//2,y-h*2//3),max(2,h//45))
    for dx,dy,rx,ry in ((0,0,w*2,h//3),(-w//2,h//7,w*3//2,h//3),(w//2,h//6,w*3//2,h//3)):
        r=(x+dx-rx//2,y-h+dy,rx,ry)
        d.ellipse(s,c,r)
        d.ellipse(s,tone(c,12),(r[0]+rx//8,r[1]+4,max(1,rx*2//3),max(1,ry//2)))

def building(s,x,y,w,h,c,fort=False,variant=0):
    d=pygame.draw
    d.rect(s,tone(c,-14),(x,y-h,w,h))
    d.polygon(s,c,[(x,y-h),(x+w//2,y-h-23),(x+w,y-h),(x+w,y-h+8),(x,y-h+8)]) if not fort else d.rect(s,c,(x-5,y-h-8,w+10,12))
    if fort:
        for j in range(0,w,19):d.rect(s,c,(x+j,y-h-19,11,17))
        for j in range(14,h,26):
            d.line(s,tone(c,-21),(x,y-j),(x+w,y-j),1)
            for k in range(10+(j%3)*5,w,30):d.line(s,tone(c,-20),(x+k,y-j),(x+k,y-j+24))
        d.rect(s,tone(c,-32),(x+w//2-8,y-h+31,16,39))
        d.arc(s,tone(c,-32),(x+w//2-8,y-h+22,16,18),0,math.pi,6)
        banner=((119,143,90),(75,133,165),(167,96,66),(142,107,163),(87,169,154),(183,86,92))[variant%6]
        d.polygon(s,banner,[(x+w//2-9,y-h+80),(x+w//2+9,y-h+80),(x+w//2+9,y-h+114),(x+w//2,y-h+106),(x+w//2-9,y-h+114)])
        d.line(s,tone(banner,42),(x+w//2,y-h+83),(x+w//2,y-h+100),2)
    else:
        for k in range(10,w-6,21):d.rect(s,tone(c,-40),(x+k,y-h+14,8,12))
        d.rect(s,tone(c,-33),(x+w//2-5,y-24,10,24))

def vessel(s,x,y,w,c):
    d=pygame.draw
    d.polygon(s,c,[(x,y-12),(x+w,y-12),(x+w-20,y+12),(x+18,y+8)])
    for i in range(3):d.line(s,tone(c,-18),(x+18,y-8+i*5),(x+w-18,y-8+i*5),1)
    mast=x+w//2
    d.line(s,tone(c,-27),(mast,y-10),(mast,y-w*.77),3)
    sail=tone(c,75)
    d.polygon(s,sail,[(mast-5,y-w*.74),(mast-w*.35,y-26),(mast-5,y-23)])
    d.polygon(s,tone(sail,-14),[(mast+4,y-w*.65),(mast+w*.37,y-31),(mast+4,y-25)])
    d.line(s,tone(sail,20),(mast+4,y-w*.62),(mast+w*.30,y-33),1)
    d.polygon(s,tone(c,30),[(mast,y-w*.78),(mast+21,y-w*.72),(mast,y-w*.68)])

@lru_cache(maxsize=9)
def layer(theme,depth,variant=0):
    """Tiles transparentes: os elementos cruzam as bordas sem costura."""
    w,h=960,560
    s=pygame.Surface((w,h),pygame.SRCALPHA)
    c=COLORS[theme][2+depth]
    d=pygame.draw
    rng=random.Random(304+depth*11)
    # Layout repetível, independente do RNG de combate.
    if depth==0:
        if theme in ("ships","desert","wetland"):
            d.rect(s,c,(0,355,w,205))
            for i in range(55):
                x=rng.randrange(w); y=rng.randrange(364,550);ln=rng.randrange(18,78)
                for off in (-w,0,w): d.line(s,tone(c,16),(x+off,y),(x+off+ln,y),1)
        else:
            for i in range(-1,5):
                x=i*320; hill(s,x,440,580,150+(i%3)*27,c,i%3)
    elif depth==1:
        for i in range(-1,5):
            x=i*320
            if theme=="ships":
                vessel(s,x+40,432,135,c)
                building(s,x+180,432,70,85,tone(c,-5))
            elif theme=="dark_castle":
                d.rect(s,tone(c,-10),(x,355,320,205))
                building(s,x+34,488,104,220+(i%3)*16,c,True,variant)
                building(s,x+207,464,65,150,c,True,variant)
            elif theme=="wetland":
                hill(s,x,480,470,55,c,i%3)
                for dx,th in ((20,100),(75,132),(255,90)):tree(s,x+dx,474,th,tone(c,-5))
            elif theme=="desert":
                hill(s,x,496,530,158,c,i%3)
                d.polygon(s,tone(c,-16),[(x+136,474),(x+148,391),(x+220,390),(x+228,445),(x+273,451),(x+290,474)])
                for j in range(0,50,12):d.line(s,tone(c,6),(x+150,400+j),(x+220,400+j),2)
            else:
                hill(s,x,500,490,114,c,i%3)
                building(s,x+100,467,68,56,tone(c,-10))
                for dx in (30,212,285):tree(s,x+dx,490,105+(dx%3)*12,tone(c,-6))
    else:
        for i in range(-1,5):
            x=i*320
            if theme=="ships":
                d.rect(s,c,(x,496,320,64))
                for j in (10,110,220):
                    d.rect(s,tone(c,-18),(x+j,460,12,100))
                    d.line(s,tone(c,18),(x+j,463),(x+j+10,463),3)
                d.line(s,tone(c,18),(x,496),(x+320,496),4)
            elif theme=="dark_castle":
                d.rect(s,c,(x,511,320,49))
                building(s,x+125,550,78,129,c,True,variant)
            elif theme=="wetland":
                d.rect(s,c,(x,516,320,44))
                for dx in range(10,310,35):
                    for k in range(3):
                        xx=x+dx+k*5
                        d.line(s,tone(c,17),(xx,531),(xx+k*4,487-(dx%23)),2)
                        d.ellipse(s,tone(c,30),(xx+k*4-2,483-(dx%23),4,13))
            elif theme=="desert":
                hill(s,x,550,480,88,c,i%3)
                d.polygon(s,tone(c,-15),[(x+120,550),(x+132,518),(x+167,506),(x+180,550)])
            else:
                hill(s,x,550,480,90,c,i%3)
                tree(s,x+165,540,166,c)
    return s

def _repeat(surf,img,offset,y):
    w=img.get_width();x=-round(offset)%w-w
    while x<surf.get_width():
        surf.blit(img,(x,y));x+=w

@lru_cache(maxsize=12)
def cloud(theme,variant):
    # Soft irregular silhouettes drawn at twice the displayed resolution.
    s=pygame.Surface((340,100),pygame.SRCALPHA)
    c=COLORS[theme][1]
    for i,(x,y,w,h) in enumerate(((10,50,290,34),(43,28,110,53),(105,15,108,68),(179,32,100,52),(240,45,85,37))):
        pygame.draw.ellipse(s,(*tone(c,6-i*2),105+variant*15),(x,y,w,h))
    return pygame.transform.smoothscale(s,(170,50))

@lru_cache(maxsize=6)
def sun_glow(theme):
    s=pygame.Surface((170,170),pygame.SRCALPHA)
    c=(238,224,173) if theme!="dark_castle" else (180,192,215)
    for r in range(84,34,-1):
        pygame.draw.circle(s,(*c,round(50*(1-r/85)**2)),(85,85),r)
    pygame.draw.circle(s,(*c,245),(85,85),34)
    return s

@lru_cache(maxsize=6)
def atmosphere_grade(w,h,band):
    s=pygame.Surface((w,h),pygame.SRCALPHA)
    s.fill(((242,218,165,12),(109,101,110,26),(36,43,68,50))[band])
    return s

def draw_background(surf,theme,cam,t,stage=1):
    if theme not in COLORS:return False
    w,h=surf.get_size()
    surf.blit(sky(theme,w,h),(0,0))
    # Um disco celeste difuso por bioma, atrás de nuvens horizontais.
    col=(231,219,178) if theme!="dark_castle" else (190,197,215)
    x=int(w*.77-cam*.014);y=int(h*.20)
    surf.blit(sun_glow(theme),(x-85,y-85))
    for i in range(6):
        xx=int((i*255-cam*.045+t*5)%(w+220))-110
        yy=75+(i%3)*45
        surf.blit(cloud(theme,i%2),(xx,yy))
    pygame.draw.rect(surf,COLORS[theme][4],(0,h-140,w,140))
    variant=(stage//5-1)%6 if theme=="dark_castle" else 0
    for depth,ratio in enumerate((.09,.22,.43)):
        _repeat(surf,layer(theme,depth,variant),cam*ratio,h-690)
        if depth==0:
            surf.blit(forest_art.mist_band(w,146,COLORS[theme][1]),(0,h-382+int(math.sin(t*.2)*9)))
    if theme in ("ships","wetland","desert"):
        for i in range(15):
            x=int((i*111-cam*.13+t*9)%(w+100))-50;y=h-340+i%4*12
            pygame.draw.line(surf,tone(COLORS[theme][2],18),(x,y),(x+26+i%4*8,y))
    surf.blit(atmosphere_grade(w,h,min(2,(stage-1)//10)),(0,0))
    return True

@lru_cache(maxsize=24)
def terrain(theme,h,floating,top=True):
    w=192;c,cap=COLORS[theme][-2:]
    s=pygame.Surface((w,h));s.fill(c);d=pygame.draw
    rng=random.Random(721)
    for y in range(0,h):
        d.line(s,tone(c,-int(23*min(128,y+(0 if top else 128))/128)),(0,y),(w,y))
    if theme=="ships":
        for y in range(13,h,23):
            d.line(s,tone(c,-29),(0,y),(w,y),2)
            for x in range((y%2)*32,w,64):d.line(s,tone(c,-25),(x,y),(x,y+23),1)
        for i in range(20):
            x=rng.randrange(0,w-15);y=rng.randrange(h);d.line(s,tone(c,15),(x,y),(x+11,y))
    elif theme in ("dark_castle","desert"):
        for y in range(10,h,20):
            d.line(s,tone(c,-28),(0,y),(w,y),2)
            for x in range((y//20%2)*24,w,48):d.line(s,tone(c,-20),(x,y),(x,y+20),1)
        for i in range(16):
            x=rng.randrange(w-10);y=rng.randrange(h);d.line(s,tone(c,17),(x,y),(x+8,y))
    else:
        for i in range(23):
            x=rng.randrange(w-12);y=rng.randrange(h)
            d.ellipse(s,tone(c,-15),(x,y,10,4));d.line(s,tone(c,13),(x,y),(x+6,y))
    if not top:return s
    d.rect(s,cap,(0,0,w,min(7,h)))
    d.line(s,tone(cap,26),(0,0),(w,0),2)
    if theme in ("meadow","wetland"):
        for x in range(2,w,7):d.polygon(s,tone(cap,x%19-9),[(x,4),(x+4,7),(x+3,11+(x%4))])
    return s

def draw_platform(surf,r,theme,top=True):
    if theme not in COLORS:return False
    if r.w<=0 or r.h<=0:return True
    previous=surf.get_clip();surf.set_clip(previous.clip(r))
    tile=terrain(theme,min(r.h,128),r.h<=36,top)
    x=max(r.left,r.left+((previous.left-r.left)//192)*192)
    while x<min(r.right,previous.right):
        for y in range(max(r.top,r.top+((previous.top-r.top)//128)*128),min(r.bottom,previous.bottom),128):
            surf.blit(tile if y==r.top else terrain(theme,min(r.h,128),False,False),(x,y))
        x+=192
    surf.set_clip(previous)
    return True

def foreground(surf,theme,cam,t,sheltered):
    if theme not in COLORS:return
    h=surf.get_height(); c=tone(COLORS[theme][4],-19)
    for i in range(-1,surf.get_width()//175+3):
        x=round(i*175-cam*.72%175)
        if any(x<r.right and x+44>r.left for r in sheltered):continue
        if theme in ("wetland","meadow","desert"):
            for j in range(5):
                xx=x+j*8; dx=round(math.sin(t*.9+i+j)*4)
                pygame.draw.polygon(surf,c,[(xx,h),(xx+3,h-18-j%3*4),(xx+dx+6,h-24-j%3*3),(xx+7,h)])
        elif theme=="ships":
            pygame.draw.polygon(surf,c,[(x,h),(x+4,h-24),(x+17,h-24),(x+20,h)])
        else:
            pygame.draw.polygon(surf,c,[(x,h),(x+7,h-18),(x+37,h-18),(x+43,h)])


def draw_props(surf,props,theme,cam,cam_y=0):
    if theme not in COLORS:return False
    d=pygame.draw
    for kind,px,py,seed in props:
        py-=round(cam_y)
        x=round(px-cam)
        if x<-60 or x>surf.get_width()+60:continue
        base=COLORS[theme][-2]; cap=COLORS[theme][-1]
        if theme=="ships":
            if seed%3==0:
                d.rect(surf,tone(base,18),(x-12,py-18,24,18),border_radius=2)
                d.rect(surf,tone(base,-20),(x-12,py-18,24,18),2)
                d.line(surf,tone(base,40),(x-11,py-17),(x+11,py-1),2)
            elif kind=="rock":
                d.ellipse(surf,tone(base,-19),(x-13,py-6,26,6),2)
        elif theme=="dark_castle" and seed%3==0:
            d.rect(surf,(84,68,49),(x-3,py-25,6,25))
            d.polygon(surf,(193,132,65),[(x-6,py-25),(x+6,py-25),(x,py-35)])
            d.polygon(surf,(245,205,109),[(x-2,py-26),(x+3,py-26),(x+1,py-32)])
        elif kind=="rock" or theme=="dark_castle":
            d.polygon(surf,tone(base,-14),[(x-14,py),(x-11,py-7),(x-3,py-13),(x+8,py-11),(x+16,py)])
            d.polygon(surf,tone(base,28),[(x-11,py-7),(x-3,py-13),(x+8,py-11),(x+2,py-7)])
        elif kind=="bush":
            for j in (-1,0,1):
                d.ellipse(surf,tone(cap,-27+j*4),(x+j*11-11,py-19-abs(j)*-6,22,19))
                d.ellipse(surf,tone(cap,9),(x+j*11-6,py-16+abs(j)*6,12,8))
        elif kind=="mushroom":
            d.rect(surf,(202,185,146),(x-2,py-10,4,10))
            d.ellipse(surf,(158,93,67),(x-9,py-16,18,9))
            d.ellipse(surf,(198,145,101),(x-6,py-15,11,4))
        else:
            for j in range(-2,3):
                y=py-11-((seed+j*7)%13)
                d.line(surf,tone(cap,-25),(x+j*3,py),(x+j*5,y),2)
                if kind=="flower":d.circle(surf,(216,176,103) if seed%2 else (202,151,157),(x+j*5,y),3)
                elif theme=="wetland":d.ellipse(surf,(117,95,57),(x+j*5-2,y-4,4,8))
    return True


def flag(surf,x,y,height,color,t,goal=False):
    """Poste com tecido ondulante; âncoras e colisões permanecem intactas."""
    d=pygame.draw; length=48 if goal else 30
    d.rect(surf,(89,63,40),(x,y,6,height))
    d.line(surf,(169,136,89),(x+1,y),(x+1,y+height),2)
    d.circle(surf,(213,180,98),(x+3,y),4)
    top=[];bottom=[]
    for i in range(0,length+1,4):
        dy=round(math.sin(t*4+i*.17)*i*.07)
        top.append((x+6+i,y+7+dy+i//7))
        bottom.append((x+6+i,y+29+dy-i//4))
    d.polygon(surf,tone(color,-28),top+bottom[::-1])
    d.lines(surf,tone(color,25),False,top,2)
    if goal: d.circle(surf,tone(color,32),(x+17,y+18),4,1)
