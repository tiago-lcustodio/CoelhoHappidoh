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
    elif style=="staff":
        line([(0,-27),(0,22)],(54,38,29),5);line([(0,-27),(0,22)],(147,109,68),2.5)
        poly([(-5,-25),(0,-33),(6,-25),(0,-19)],(139,188,215))
        line([(-5,-25),(0,-33),(6,-25),(0,-19),(-5,-25)],(219,213,151),1.2)
    elif style=="fireball":
        pygame.draw.circle(surf,(190,81,39),p(0,0),round(9*scale))
        pygame.draw.circle(surf,(247,158,64),p(0,0),round(7*scale))
        pygame.draw.circle(surf,(255,224,139),p(1,-1),round(3.5*scale))
