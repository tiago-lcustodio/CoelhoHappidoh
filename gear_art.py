"""Peças vetoriais próprias que acompanham a mão articulada do herói."""
import pygame
import math

def draw(surf,style,x,y,angle,scale):
    def p(a,b):
        r=math.radians(angle);c,s=math.cos(r),math.sin(r)
        return (round((x+a*c+b*s)*scale),round((y-a*s+b*c)*scale))
    def line(points,color,width=1):pygame.draw.lines(surf,color,False,[p(*q) for q in points],max(1,round(width*scale)))
    def poly(points,color):pygame.draw.polygon(surf,color,[p(*q) for q in points])
    if style=="bow":
        shape=[(-4,-22),(5,-17),(9,-8),(10,0),(9,8),(5,17),(-4,22)]
        line(shape,(54,40,28),4);line(shape,(178,132,73),2.3)
        line([(-4,-22),(-4,22)],(226,215,175),.8)
        line([(8,-3),(8,3)],(88,60,40),4)
    elif style=="sword":
        poly([(-3,0),(-3,-30),(0,-35),(4,-30),(4,0)],(48,48,47))
        poly([(-2,-1),(-2,-29),(0,-33),(3,-29),(3,-1)],(188,202,202))
        line([(0,-31),(0,-1)],(236,237,217),.7)
        line([(-7,0),(7,0)],(196,158,88),3);line([(0,1),(0,10)],(99,69,42),4)
    elif style in ("staff_melee","staff_spin"):
        # Bastão de trilha de Néria: madeira, ponteiras e empunhadura.
        # Diferente do cajado arcano de Form. O pivô continua na mão.
        line([(0,-29),(0,21)],(53,37,25),5)
        line([(0,-28),(0,20)],(156,113,65),3)
        line([(-.7,-25),(-.7,17)],(209,163,100),.8)
        for yy in (-26,-23,-2,1,17,20):
            line([(-1.6,yy),(1.6,yy)],(91,66,42),1.5)
    elif style=="staff":
        line([(0,-27),(0,22)],(54,38,29),5);line([(0,-27),(0,22)],(147,109,68),2.5)
        poly([(-5,-25),(0,-33),(6,-25),(0,-19)],(139,188,215))
        line([(-5,-25),(0,-33),(6,-25),(0,-19),(-5,-25)],(219,213,151),1.2)
    elif style=="fireball":
        pygame.draw.circle(surf,(190,81,39),p(0,0),round(9*scale))
        pygame.draw.circle(surf,(247,158,64),p(0,0),round(7*scale))
        pygame.draw.circle(surf,(255,224,139),p(1,-1),round(3.5*scale))


def archer_bow(surf,grip,nock,tilt,tension,loaded,scale):
    """Arco recurvo centrado na mão, com corda física e flecha encaixada."""
    from animation import rotate_offset
    def point(x,y):
        a,b=rotate_offset(x,y,tilt)
        return grip[0]+a,grip[1]+b
    def px(p):return tuple(round(v*scale) for v in p)
    def line(points,color,width):
        pygame.draw.lines(surf,color,False,[px(p) for p in points],max(1,round(width*scale)))
    bend=2.2*tension
    shape=[(-12-bend,-22),(-5-bend,-18),(0,-9),(0,0),(0,9),(-5-bend,18),(-12-bend,22)]
    top,bottom=point(*shape[0]),point(*shape[-1])
    neutral=((top[0]+bottom[0])/2,(top[1]+bottom[1])/2)
    knot=tuple(a+(b-a)*tension for a,b in zip(neutral,nock))
    line([top,knot,bottom],(224,212,176),.9)
    line([point(*v) for v in shape],(53,37,25),4)
    line([point(*v) for v in shape],(177,133,77),2.1)
    line([point(0,-4),point(0,4)],(76,52,35),4)
    if loaded:
        # Haste passa pelo apoio do arco; o encaixe traseiro está na corda.
        dx,dy=grip[0]-knot[0],grip[1]-knot[1]
        length=max(1,math.hypot(dx,dy));dx,dy=dx/length,dy/length
        tip=(grip[0]+dx*12,grip[1]+dy*12)
        line([knot,tip],(124,92,52),1.8)
        pygame.draw.polygon(surf,(215,222,210),[px(tip),px((tip[0]-dx*6-dy*2.5,tip[1]-dy*6+dx*2.5)),px((tip[0]-dx*6+dy*2.5,tip[1]-dy*6-dx*2.5))])
        line([knot,(knot[0]+dx*5-dy*2,knot[1]+dy*5+dx*2)],(177,147,85),1.4)
