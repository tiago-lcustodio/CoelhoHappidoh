"""Fisionomias originais inspiradas nas duas morfologias descritas em Virtude."""
from functools import lru_cache
import pygame

PALETTES=((135,149,99),(154,105,76),(99,139,127),(151,146,130))

@lru_cache(maxsize=64)
def head(size,variant,boss_stage=None):
    s=pygame.Surface((64,64),pygame.SRCALPHA);d=pygame.draw
    skin=PALETTES[variant%4];dark=tuple(int(v*.62) for v in skin);light=tuple(min(255,v+45) for v in skin);ink=(40,38,32)
    reptile=variant%2==1
    shape=[(12,21),(22,11),(37,13),(44,22),(49,33),(61,39),(60,48),(44,52),(35,59),(20,54),(13,42)] if reptile else [(13,23),(23,12),(37,13),(45,23),(45,31),(52,39),(43,43),(44,49),(35,57),(22,55),(13,44)]
    d.polygon(s,ink,[(10,28),(5,14),(19,19),(18,3),(29,13),(35,4),(40,17),(46,13),(44,29)])
    d.polygon(s,(184,151,99),[(12,23),(8,10),(22,18),(20,4),(30,16),(36,5),(39,21),(45,16),(41,31)])
    d.polygon(s,skin,shape);d.lines(s,ink,True,shape,2)
    d.polygon(s,dark,[(14,29),(22,21),(27,29),(22,43),(31,54),(22,55),(14,43)])
    d.polygon(s,light,[(30,19),(39,21),(44,31),(35,28),(29,31)])
    d.line(s,ink,(32,32),(43,31),3);d.circle(s,(232,192,91),(39,33),3);d.line(s,ink,(40,31),(40,35),2)
    d.line(s,ink,(43,46),(57 if reptile else 43,45),2);d.circle(s,ink,(55 if reptile else 47,40),2)
    for x,y in ((21,34),(25,39),(19,44),(30,46),(25,49),(32,40)):
        d.lines(s,dark,False,[(x-2,y),(x,y+2),(x+3,y)],2)
    if boss_stage:
        d.line(s,(212,169,83),(16,22),(40,19),4);d.circle(s,(126,54,52),(28,20),3)
    return pygame.transform.smoothscale(s,size)

ROLES={"nogard_fisher":(1,(66,104,116)), "nogard_carpenter":(0,(126,87,57)), "nogard_keeper":(2,(91,104,82)), "nogard_sailor":(3,(77,85,113))}
@lru_cache(maxsize=64)
def civil_sprite(key,size,identity=""):
    variant,coat=ROLES[key]
    if identity:
        from hashlib import sha256
        digest=sha256(identity.encode()).digest()
        variant=digest[0]%4
        coat=tuple(max(30,min(180,v+digest[i+1]%41-20)) for i,v in enumerate(coat))
    s=pygame.Surface((80,116),pygame.SRCALPHA);d=pygame.draw;ink=(47,41,35)
    d.polygon(s,ink,[(23,58),(55,58),(61,89),(52,110),(42,110),(39,90),(35,110),(22,110),(17,89)])
    d.rect(s,(83,69,53),(23,77,14,34),border_radius=3);d.rect(s,(83,69,53),(43,77,14,34),border_radius=3)
    d.rect(s,ink,(20,105,19,8),border_radius=3);d.rect(s,ink,(42,105,19,8),border_radius=3)
    d.polygon(s,coat,[(22,45),(53,45),(62,78),(50,87),(27,87),(17,78)])
    d.line(s,(190,157,103),(20,74),(59,74),5)
    d.line(s,coat,(22,52),(11,76),11);d.line(s,coat,(54,52),(67,76),11)
    for x in (11,67):d.circle(s,PALETTES[variant],(x,79),6)
    if key=="nogard_fisher":
        d.ellipse(s,(152,123,81),(1,76,24,27),2)
        for x in range(4,22,5):d.line(s,(152,123,81),(x,81),(x,98))
    elif key=="nogard_carpenter":d.line(s,(188,142,85),(67,76),(68,98),4);d.rect(s,(96,99,97),(61,74,15,7))
    else:d.rect(s,(181,155,106),(63,77,12,15),border_radius=3)
    s.blit(head((50,50),variant),(14,4))
    return pygame.transform.smoothscale(s,size if key!="nogard_sailor" else (round(size[0]*1.1),round(size[1]*1.16)))
