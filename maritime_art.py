"""Arte original dos conveses e mar aberto. Colisões permanecem determinísticas."""
import math
from functools import lru_cache
import pygame
from world_art import vessel

@lru_cache(maxsize=4)
def sky(width,height,blockade):
    s=pygame.Surface((width,height))
    top=(43,62,88) if blockade else (63,111,150)
    bottom=(172,174,165) if blockade else (191,211,207)
    for y in range(height):
        f=y/height
        pygame.draw.line(s,tuple(round(a+(b-a)*f) for a,b in zip(top,bottom)),(0,y),(width,y))
    return s

def draw_sea(s,cam,t,stage):
    w,h=s.get_size()
    s.blit(sky(w,h,stage==23),(0,0))
    horizon=340
    pygame.draw.rect(s,(40,91,112) if stage==22 else (39,69,95),(0,horizon,w,h-horizon))
    for i in range(6):
        sx=int((i*285-cam*.16+t*3)%(w+300))-145
        sy=horizon+45+int(math.sin(t*1.7+i)*4)
        vessel(s,sx,sy,110+(i%3)*20,(104,99,89) if stage==22 else (81,81,96))
    for j in range(12):
        y=horizon+55+j*30
        for i in range(10):
            x=int((i*166+j*53-cam*(.12+j*.015)+t*(8+j))%(w+170))-85
            pygame.draw.arc(s,(89+j*3,143+j*2,154+j),(x,y,73+j*3,12),.15,2.9,2)

def draw_ship(s,deck,cam_x,cam_y,t,stage,tunnel=False):
    """Deck is static for collision; only flags/foam and rigging move."""
    x=deck.left-round(cam_x); y=deck.top-round(cam_y); w=deck.width
    if x+w < -50 or x > s.get_width()+50:return
    d=pygame.draw
    wood=(91,60,43) if stage==22 else (74,52,47)
    trim=(179,135,76) if stage==22 else (130,153,151)
    depth=190 if tunnel else 124
    hull=[(x,y),(x+w,y),(x+w-48,y+depth-28),(x+w-105,y+depth),(x+95,y+depth),(x+38,y+depth-29)]
    # Separate temporary clipping to keep render cost proportional to visible hull.
    d.polygon(s,wood,hull)
    for j in range(22,depth-12,18):
        inset=int(j*.48)
        d.line(s,(56,43,35),(x+inset,y+j),(x+w-inset,y+j),2)
    d.lines(s,trim,False,[(x,y+3),(x+w,y+3),(x+w-16,y+39)],4)
    for m in (x+w//3,x+w*2//3):
        if -380<m<s.get_width()+380:
            d.line(s,(58,41,31),(m,y),(m,y-265),10)
            d.line(s,trim,(m-2,y),(m-2,y-265),2)
            d.line(s,(65,48,38),(m-135,y-223),(m+135,y-223),5)
            billow=round(math.sin(t*2+m*.008)*8)
            sail=(205,190,151) if stage==22 else (145,170,169)
            d.polygon(s,sail,[(m-124,y-219),(m+124,y-219),(m+96+billow,y-96),(m-90+billow,y-96)])
            d.line(s,(111,100,80),(m,y-219),(m+billow,y-96),2)
            d.line(s,(73,57,42),(m-128,y-223),(x+25,y),2)
            d.line(s,(73,57,42),(m+128,y-223),(x+w-25,y),2)
            d.polygon(s,trim,[(m,y-265),(m+45,y-255+billow),(m,y-240)])
    # animated wash, away from the collision surface
    for i in range(6):
        px=x+round(w*(i+.5)/6)
        py=y+depth-5+round(math.sin(t*3+i)*4)
        d.arc(s,(150,190,185),(px-27,py,55,10),0,math.pi,2)
