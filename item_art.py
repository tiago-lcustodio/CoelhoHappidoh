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
    if kind=="shield":
        d.polygon(s,ink,[(7,6),(41,6),(39,29),(24,44),(9,29)])
        d.polygon(s,(125,149,134),[(11,10),(37,10),(35,28),(24,39),(13,28)])
        d.line(s,gold,(24,12),(24,34),4)
        d.line(s,gold,(15,22),(33,22),4)
    elif kind=="dart":
        for ox in (0,10):
            d.line(s,ink,(8+ox,39),(34+ox,7),6)
            d.line(s,(181,205,217),(8+ox,39),(34+ox,7),3)
            d.polygon(s,gold,[(33+ox,5),(29+ox,17),(40+ox,10)])
    elif kind in ("technique","keepsake"):
        d.polygon(s,ink,[(8,6),(40,6),(36,34),(24,43),(12,34)])
        d.polygon(s,(116,166,155),[(12,10),(36,10),(32,32),(24,37),(16,32)])
        d.circle(s,gold,(24,21),7,3)
    elif kind in ("armor_coastal","charm_deep","weapon_fine","weapon_master","weapon_personal"):
        base={"armor_coastal":"armor","charm_deep":"charm","weapon_fine":"weapon","weapon_master":"weapon","weapon_personal":"weapon"}[kind]
        s.blit(item_symbol(base,48),(0,0))
        d.circle(s,(58,45,31),(39,8),8)
        d.circle(s,gold,(39,8),6)
        d.line(s,ink,(36,8),(42,8),2)
        d.line(s,ink,(39,5),(39,11),2)
    elif kind == "coin":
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
    elif kind == "key":
        d.circle(s,ink,(14,14),11)
        d.circle(s,gold,(14,14),9,4)
        d.line(s,ink,(21,21),(40,40),8)
        d.line(s,gold,(21,21),(39,39),5)
        d.line(s,gold,(31,31),(39,23),5)
        d.line(s,gold,(36,36),(44,28),5)
    elif kind=="herbs":
        for dx,dy in ((-10,-9),(9,-4),(0,8)):
            d.ellipse(s,(45,80,44),(13+dx,10+dy,21,28))
            d.line(s,(157,189,96),(22+dx,16+dy),(25+dx,32+dy),2)
        d.line(s,(143,98,53),(24,23),(24,43),4)
    elif kind=="ore":
        d.polygon(s,ink,[(5,30),(15,8),(34,6),(44,27),(34,42),(12,40)])
        d.polygon(s,(125,156,175),[(9,29),(18,12),(32,10),(39,25),(31,38),(14,36)])
        d.polygon(s,(188,217,223),[(18,12),(32,10),(29,26),(14,30)])
    elif kind in ("dispatch","chart","map","lore"):
        d.rect(s,ink,(5,6,38,35),border_radius=5)
        d.rect(s,(213,190,145),(8,8,32,30),border_radius=3)
        if kind in ("dispatch","lore"):
            for yy in (14,20,26):d.line(s,(103,75,55),(13,yy),(34,yy),2)
            d.circle(s,(158,52,48),(32,32),7)
            d.circle(s,(220,116,81),(32,32),4,1)
        else:
            d.lines(s,(67,109,97),False,[(12,13),(19,21),(28,17),(34,31)],3)
            d.line(s,(159,63,53),(28,25),(38,35),3)
            d.line(s,(159,63,53),(38,25),(28,35),3)
    elif kind == "amber":
        d.polygon(s,ink,[(6,29),(13,8),(34,5),(43,24),(32,41),(12,39)])
        d.polygon(s,(194,115,44),[(9,28),(16,11),(32,8),(39,24),(30,38),(14,36)])
        d.polygon(s,(247,182,78),[(16,11),(32,8),(28,22),(9,28)])
        d.line(s,(255,222,146),(16,15),(13,23),3)
    elif kind == "relic":
        d.ellipse(s,ink,(7,4,34,40))
        d.ellipse(s,(118,110,83),(9,6,30,36))
        d.ellipse(s,(202,175,109),(13,10,22,28),3)
        d.polygon(s,(76,129,125),[(24,12),(33,24),(24,36),(15,24)])
        d.line(s,(184,226,197),(24,15),(18,24),2)
    else:
        d.rect(s,(216,196,147),(8,7,32,34),border_radius=4)
        for y in (15,21,27):d.line(s,(119,87,51),(15,y),(32,y),2)
    result = pygame.transform.smoothscale(s,(size,size))
    _CACHE[key] = result
    return result
