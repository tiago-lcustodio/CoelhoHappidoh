"""Morfologias originais de Nogard: rostos, escamas, cabelos e cristas.
Civis usam as mesmas anatomias que combatentes, com expressões e vestes próprias.
"""
from functools import lru_cache
from hashlib import sha256
import pygame

PALETTES=((139,136,99),(175,121,80),(111,117,125),(164,143,116))
HAIRS=((57,48,38),(64,44,33),(49,47,46),(116,106,88))
INK=(42,35,31)

def tone(c,n):return tuple(max(0,min(255,v+n)) for v in c)

@lru_cache(maxsize=192)
def head(size,variant,boss_stage=None,skin_override=None,hair_override=None,gentle=False):
    # Desenho a 2x: silhueta de rosto humanoide ou dracônica, sem dentes de
    # monstro nem crista caricatural. As orelhas são membranas laterais.
    s=pygame.Surface((128,128),pygame.SRCALPHA);d=pygame.draw
    skin=skin_override or PALETTES[variant%4]
    dark=tone(skin,-40);light=tone(skin,32);hair=hair_override or HAIRS[variant%4]
    reptile=variant%2==1
    # Cabeleira, nuca e orelha em leque, com nervuras.
    d.ellipse(s,INK,(19,11,82,109))
    d.ellipse(s,hair,(22,12,76,104))
    for x,y in ((31,30),(28,45),(25,61),(30,76)):
        d.arc(s,tone(hair,24),(x-8,y-10,40,45),1.1,4.1,3)
    fin=[(39,43),(8,21),(18,45),(1,48),(19,62),(8,81),(34,75),(38,92),(49,69)]
    d.polygon(s,INK,fin);d.polygon(s,tone(skin,-12),[(39,45),(12,27),(22,47),(6,49),(23,62),(14,77),(36,71),(39,86),(46,68)])
    for p in ((12,27),(6,49),(14,77),(39,86)):d.line(s,light,p,(42,60),2)
    # Chifres/crista integrados ao couro cabeludo, voltados para trás.
    for a,b,c in (((44,25),(29,1),(59,18)),((59,23),(57,0),(73,16)),((76,24),(84,8),(90,29))):
        d.polygon(s,INK,(a,b,c));d.polygon(s,dark,((a[0]+2,a[1]),(b[0]+2,b[1]+4),(c[0]-2,c[1]+1)))
        d.line(s,light,(b[0]+2,b[1]+4),(a[0]+3,a[1]-2),2)
    # Pescoço escamado, proeminência facial variável, maxilar arredondado.
    d.polygon(s,INK,[(43,76),(79,79),(88,117),(38,117)])
    d.polygon(s,dark,[(47,77),(76,78),(83,116),(42,116)])
    for y in range(91,116,7):d.arc(s,light,(47,y-4,30,12),3.2,6.1,2)
    face=([(34,43),(43,27),(62,20),(81,24),(96,42),(104,58),(123,70),(123,82),(112,95),(85,101),(66,97),(47,85),(36,65)]
          if reptile else [(35,42),(46,25),(65,20),(84,27),(97,47),(100,61),(109,70),(100,76),(99,88),(85,100),(66,100),(48,88),(38,68)])
    d.polygon(s,INK,face);d.polygon(s,skin,[(x-1 if x>65 else x+1,y+2 if y<56 else y-2) for x,y in face])
    d.polygon(s,dark,[(37,44),(48,33),(55,43),(51,64),(57,82),(71,96),(57,91),(42,78)])
    d.ellipse(s,light,(67,31,27,27))
    # Nariz, pálpebras, íris dourada e lábio (expressão neutra/civil).
    d.ellipse(s,tone(skin,-22),(75,50,25,16))
    d.ellipse(s,(225,185,100),(79,53,15,10))
    d.ellipse(s,INK,(86,53,4,10));d.circle(s,(247,229,185),(84,55),2)
    d.line(s,INK,(76,52),(95,50 if gentle else 47),3)
    d.polygon(s,light,[(91,47),(98,60),(111 if reptile else 105,69),(94,72),(86,60)])
    d.ellipse(s,dark,(110 if reptile else 99,70,7,4))
    d.lines(s,INK,False,[(75,82),(90,85),(108 if reptile else 98,82)],2)
    d.line(s,light,(83,88),(101 if reptile else 95,87),2)
    # Escamas pequenas em vez de manchas aleatórias.
    for x,y in ((57,37),(66,29),(70,39),(53,52),(59,61),(55,73),(64,82),(71,70),(65,51),(80,34),(95,75),(75,92)):
        d.lines(s,tone(skin,-27),False,[(x-4,y),(x,y+3),(x+5,y),(x+5,y-3)],2)
        d.line(s,tone(skin,19),(x-3,y-2),(x+2,y-4),1)
    # Mechas sobre a testa, sem esconder o olho.
    d.polygon(s,hair,[(29,38),(32,23),(44,14),(65,13),(77,22),(58,25),(46,41),(40,52)])
    d.arc(s,tone(hair,28),(34,16,56,38),.8,2.8,3)
    if gentle:
        d.circle(s,(190,150,87),(33,76),4,1)
    if boss_stage:
        d.line(s,(212,169,83),(42,37),(81,27),4);d.circle(s,(126,54,52),(65,30),4)
    return pygame.transform.smoothscale(s,size)

ROLES={"nogard_fisher":(1,(66,104,116)), "nogard_carpenter":(0,(126,87,57)), "nogard_keeper":(2,(91,104,82)), "nogard_sailor":(3,(77,85,113))}
# Ajustado aos retratos de cada célula do atlas, não a uma escolha aleatória.
# variant, skin, hair, coat: inclui a pescadora Thessari (ardósia/dourado,
# cabelo verde trançado, tecido terracota), e as duas morfologias do povo.
LOOKS={
 "npc_h06_0":(0,(174,145,108),(93,76,53),(69,85,99)),
 "npc_h06_1":(1,(146,105,71),(70,48,33),(78,89,60)),
 "npc_h06_2":(0,(164,112,78),(98,65,45),(119,61,56)),
 "npc_h07_0":(1,(164,132,91),(84,63,43),(100,84,69)),
 "npc_h07_1":(2,(118,121,122),(42,44,44),(64,94,86)),
 "npc_h07_2":(0,(166,146,109),(116,99,65),(125,91,60)),
 "npc_h11_0":(1,(160,112,86),(67,49,39),(79,89,105)),
 "npc_h11_1":(0,(130,139,95),(109,105,90),(67,104,91)),
 "npc_h11_2":(2,(111,116,128),(45,44,46),(69,87,108)),
 "npc_h16_0":(2,(115,121,132),(50,47,53),(69,86,111)),
 "npc_h16_1":(1,(116,136,91),(45,49,38),(106,93,65)),
 "npc_h16_2":(0,(165,112,75),(139,125,105),(116,61,53)),
 "npc_c13":(0,(166,113,82),(54,38,30),(121,67,55)),
 "npc_c21":(2,(131,121,119),(56,44,42),(117,59,55)),
 "npc_c22":(3,(107,113,122),(39,41,43),(87,92,64)),
 "npc_c26":(1,(179,151,110),(140,132,110),(112,62,55)),
 "npc_c27":(0,(131,132,83),(49,44,34),(115,63,51)),
 "npc_c29":(3,(136,125,100),(47,70,49),(143,79,58)),
}
@lru_cache(maxsize=96)
def civil_sprite(key,size,identity=""):
    variant,coat=ROLES[key]
    digest=sha256((identity or key).encode()).digest()
    skin,hair=PALETTES[variant],HAIRS[variant]
    if identity in LOOKS:variant,skin,hair,coat=LOOKS[identity]
    elif identity:
        variant=digest[0]%4;skin=PALETTES[variant];hair=HAIRS[variant]
        coat=tone(coat,digest[1]%21-10)
    import npc_cast
    person=npc_cast.person(identity or key)
    feminine=key=="nogard_fisher" or (person and person.gender=="female")
    s=pygame.Surface((144,208),pygame.SRCALPHA);d=pygame.draw
    # Tall, weighted two-legged silhouette, long neck, clothing folds.
    d.ellipse(s,(36,32,29,60),(32,195,86,10))
    for x in (48,78):
        d.rect(s,INK,(x-2,144,23,53),border_radius=7)
        d.rect(s,(87,73,57),(x,145,19,42),border_radius=5)
        d.line(s,(122,105,78),(x+4,149),(x+5,179),3)
        d.ellipse(s,INK,(x-3,184,28,17));d.ellipse(s,(82,61,46),(x-1,185,23,12))
    waist=53 if feminine else 48
    d.polygon(s,INK,[(44,86),(99,86),(111,113),(92,139),(105,164),(40,164),(waist,137),(31,108)])
    d.polygon(s,coat,[(46,89),(97,89),(107,111),(90,138),(101,161),(43,161),(waist+3,137),(35,109)])
    d.polygon(s,tone(coat,21),[(47,91),(69,101),(68,139),(50,157),(45,154),(57,133)])
    d.polygon(s,tone(coat,-24),[(99,92),(85,112),(88,138),(98,158),(84,160),(78,136),(79,107)])
    # Braids and swept hair partly overlap the cloak; scaled hands at ends of sleeves.
    for left,x in ((True,36),(False,103)):
        hand=(x-8 if left else x+8,142 if left else 136)
        d.line(s,INK,(x,102),hand,19);d.line(s,coat,(x,102),hand,15)
        d.line(s,tone(coat,25),(x-2,106),(hand[0]-2,hand[1]-5),3)
        d.ellipse(s,skin,(hand[0]-7,hand[1]-4,14,15))
        d.line(s,tone(skin,-29),(hand[0]-3,hand[1]+1),(hand[0]-2,hand[1]+7),1)
    d.polygon(s,(180,154,114),[(46,87),(64,102),(76,113),(96,87),(88,111),(72,125),(54,111)])
    d.polygon(s,tone(coat,9),[(44,91),(67,110),(98,92),(92,105),(71,120),(52,109)])
    d.line(s,(93,64,46),(46,137),(99,137),7);d.rect(s,(200,167,100),(68,133,11,10),2,border_radius=2)
    d.line(s,tone(coat,27),(51,156),(94,156),2)
    d.ellipse(s,hair,(37,45,35,83))
    s.blit(head((77,98),variant,skin_override=skin,hair_override=hair,gentle=True),(36,0))
    if feminine or identity=="npc_c29":
        for i in range(7):
            x=49-i//3*2;y=61+i*8
            d.ellipse(s,hair,(x-5,y,13,12));d.arc(s,tone(hair,30),(x-4,y+1,11,10),.3,3.0,2)
        d.rect(s,(188,152,95),(42,112,12,4),border_radius=2)
    if key=="nogard_fisher":
        # Hand-knotted net, cork floats and cross-body rope.
        d.line(s,(183,154,110),(88,93),(112,139),4)
        for j in range(4):
            a=101+j*7;d.line(s,(174,145,103),(a,127),(a-13,168),2)
            d.line(s,(174,145,103),(92,130+j*8),(123,143+j*8),2)
        d.ellipse(s,(188,153,94),(108,151,13,11))
    elif key=="nogard_carpenter":
        d.polygon(s,(135,95,62),[(52,110),(91,110),(97,153),(47,153)])
        d.line(s,(196,151,92),(113,135),(116,163),4);d.rect(s,(97,104,103),(108,132,18,8),border_radius=2)
    elif key=="nogard_keeper":
        d.rect(s,(152,117,77),(95,140,17,23),border_radius=4);d.rect(s,(210,183,130),(97,143,13,4))
    else:
        d.line(s,(174,157,120),(51,100),(91,144),4)
        d.rect(s,(142,105,64),(95,141,18,19),border_radius=4)
    return pygame.transform.smoothscale(s,size)
