"""Pequenos ícones vetoriais originais, desenhados e guardados em cache."""
import pygame

_CACHE = {}


def item_symbol(kind, size=32):
    key = kind, size
    if key in _CACHE:
        return _CACHE[key]
    s = pygame.Surface((48,48), pygame.SRCALPHA)
    d = pygame.draw
    ink = (53,43,35)
    gold = (228,184,83)
    if kind == "coin":
        d.ellipse(s,ink,(5,14,38,29))
        d.ellipse(s,(128,83,32),(7,11,34,29))
        d.ellipse(s,gold,(7,8,34,29))
        d.ellipse(s,(247,215,135),(11,11,26,23),2)
        d.polygon(s,(156,103,40),[(24,15),(30,22),(24,28),(18,22)])
    elif kind == "bandage":
        d.rect(s,ink,(5,13,38,25),border_radius=6)
        d.rect(s,(193,151,102),(7,15,34,21),border_radius=5)
        d.rect(s,(231,216,181),(14,16,20,19),border_radius=3)
        d.rect(s,(164,72,57),(21,19,6,13))
        d.rect(s,(164,72,57),(17,23,14,5))
    elif kind == "tonic":
        d.rect(s,ink,(19,4,10,12),border_radius=2)
        d.rect(s,(174,130,77),(18,4,12,7),border_radius=2)
        d.polygon(s,ink,[(18,13),(30,13),(38,26),(36,40),(12,40),(10,26)])
        d.polygon(s,(67,156,143),[(20,15),(28,15),(35,27),(33,37),(15,37),(13,27)])
        d.line(s,(196,235,209),(17,27),(19,20),3)
    elif kind == "weapon":
        d.polygon(s,ink,[(7,37),(30,8),(43,5),(39,18),(15,42)])
        d.polygon(s,(177,202,209),[(12,32),(32,9),(40,8),(36,17),(16,36)])
        d.line(s,(231,239,227),(18,30),(36,12),2)
        d.line(s,gold,(9,26),(23,39),5)
        d.line(s,(130,83,45),(15,34),(7,43),5)
    elif kind == "armor":
        d.polygon(s,ink,[(10,9),(19,6),(24,12),(29,6),(38,9),(43,21),(35,22),(37,42),(11,42),(13,22),(5,21)])
        d.polygon(s,(126,100,67),[(12,12),(19,9),(24,15),(29,9),(36,12),(39,19),(32,20),(34,39),(14,39),(16,20),(9,19)])
        for y in (20,28,35):d.line(s,(205,180,132),(17,y),(31,y),2)
    elif kind == "charm":
        d.arc(s,gold,(8,4,32,30),0,3.14159*2,3)
        d.polygon(s,ink,[(24,17),(35,29),(24,44),(13,29)])
        d.polygon(s,(73,151,141),[(24,21),(31,29),(24,39),(17,29)])
        d.polygon(s,(169,219,185),[(24,21),(24,30),(17,29)])
    else:
        d.rect(s,(216,196,147),(8,7,32,34),border_radius=4)
        for y in (15,21,27):d.line(s,(119,87,51),(15,y),(32,y),2)
    result = pygame.transform.smoothscale(s,(size,size))
    _CACHE[key] = result
    return result
