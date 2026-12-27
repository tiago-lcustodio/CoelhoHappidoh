"""Arte vetorial original de NPCs (formas preenchidas em alta resolução/cache)."""
import pygame
from functools import lru_cache
import math
import npc_cast
from hashlib import sha256

# pelagem clara, escura, traje, faixa; feições e acessórios por profissão
PALETTES = {
    "merchant_forest": ((173,133,97),(98,64,47),(64,110,80),(215,172,97)),
    "merchant_east": ((171,153,137),(84,71,65),(52,83,109),(220,188,125)),
    "merchant_south": ((210,183,142),(127,92,64),(135,82,58),(210,163,92)),
    "merchant_tip": ((135,114,94),(73,57,47),(91,75,114),(190,170,125)),
    "ima": ((183,155,123),(94,72,50),(69,88,92),(222,184,111)),
    "rima": ((126,85,58),(82,51,38),(123,79,65),(193,113,67)),
    "tima": ((211,186,147),(129,92,66),(73,104,70),(190,168,113)),
    "fisher": ((165,141,115),(90,75,61),(51,85,103),(174,157,114)),
    "lookout": ((160,151,137),(96,85,76),(73,91,77),(161,133,80)),
    "carrier": ((154,113,83),(92,59,44),(107,91,58),(192,147,95)),
    "healer": ((205,192,168),(135,118,96),(65,115,111),(184,202,162)),
    "dockworker": ((123,111,98),(70,65,60),(79,95,112),(172,146,103)),
    "tracker": ((163,119,79),(91,61,40),(73,101,63),(153,158,103)),
    "farmer": ((197,163,117),(117,79,51),(133,101,58),(202,177,116)),
    "carpenter": ((178,157,126),(95,76,53),(103,76,66),(174,131,80)),
    "refuge": ((187,152,110),(110,71,46),(103,89,77),(156,107,73)),
}
def npc_sprite(key,size,time_s=0.0,attentive=False):
    role=npc_cast.role_of(key)
    # Desfasamento fixo por personagem, sem consumir RNG da fase.
    t=(max(0,time_s)+sum(map(ord,key))*.13)%12
    if attentive:
        gaze=0
        gesture=0
    else:
        gaze=1 if 2<t<4.8 else -1 if 6<t<8.6 else 0
        gesture=round(3*math.sin(math.pi*(t-9)/2)) if 9<t<11 else 0
    blink = int(t*5)%37==0
    breath = round((1-math.cos(t*math.pi/2))/2)
    from character_art import civilian
    painted=civilian(key,role,tuple(size),gaze,gesture,blink,breath)
    if painted is not None:return painted
    if role.startswith("nogard_"):
        from nogard_art import civil_sprite
        return civil_sprite(role,tuple(size),key if key!=role else "")
    return _npc(key,tuple(size),gaze,gesture,blink,breath)


@lru_cache(maxsize=96)
def _npc(key,size,gaze,gesture,blink,breath):
    role=npc_cast.role_of(key)
    fur,dark,coat,accent=PALETTES[role]
    digest=sha256(key.encode()).digest()
    individual=npc_cast.person(key) if key!=role else None
    if individual:
        fur=dict(zip(npc_cast.FURS,((173,133,97),(167,164,155),(220,205,168),(155,96,66),(93,85,80),(194,162,129),(130,84,53),(153,138,125))))[individual.fur]
        dark=tuple(round(v*.59) for v in fur)
        coat=dict(zip(npc_cast.COATS,((75,99,69),(66,86,111),(139,101,61),(112,67,73),(58,105,101),(104,88,76))))[individual.coat]
    s=pygame.Surface((144,192),pygame.SRCALPHA)
    d=pygame.draw
    ink=(43,36,32)
    cream=tuple(min(255,v+42) for v in fur)
    # boots, legs, tunic and separate forearms
    for x in (48,78):
        d.rect(s,ink,(x,143,23,39),border_radius=6)
        d.rect(s,(76,64,51),(x+3,145,17,25),border_radius=4)
        d.ellipse(s,(96,72,49),(x-3,169,28,12))
    d.polygon(s,ink,[(45,105),(99,105),(117,151),(27,151)])
    d.polygon(s,coat,[(47,108),(97,108),(111,147),(33,147)])
    d.line(s,accent,(45,145),(98,145),3)
    for x in (31,102):
        lift = gesture*5 if x==31 else 0
        hand=(x+9+lift//2,139-lift)
        d.line(s,ink,(x+9,116),hand,18)
        d.line(s,coat,(x+9,116),hand,12)
        d.ellipse(s,fur,(hand[0]-6,hand[1]-6,12,12))
    d.rect(s,(76,53,40),(36,132,72,7),border_radius=2)
    d.rect(s,accent,(67,130,12,11),border_radius=2)
    # asymmetric ears, face and cheek highlights
    torso=s
    s=pygame.Surface((144,192),pygame.SRCALPHA)
    dx=gaze*5
    for x,y,w,h in ((43,7,22,66),(80,3,22,70)):
        x+=dx
        if individual:
            h-=digest[5 if x<72 else 6]%13
            y+=digest[7]%5
        d.ellipse(s,ink,(x,y,w,h))
        d.ellipse(s,fur,(x+2,y+2,w-4,h-4))
        d.ellipse(s,(171,112,99),(x+7,y+8,w-14,h-25))
        if role=="tima":d.ellipse(s,dark,(x+3,y+3,w-6,14))
    d.ellipse(s,ink,(38+dx,48,68,64))
    d.ellipse(s,fur,(41+dx,51,62,57))
    d.ellipse(s,cream,(51+dx,83,42,22))
    d.polygon(s,dark,[(43+dx,63),(48+dx,54),(63+dx,50),(57+dx,60),(70+dx,53),(65+dx,65),(77+dx,57),(75+dx,63)])
    if individual:
        if individual.detail in ("wavy hair","long swept hair","small braid"):
            d.ellipse(s,dark,(40+dx,52,18,36))
            d.ellipse(s,dark,(91+dx,57,10,31))
            if individual.detail=="small braid":
                for yy in range(84,115,7):d.ellipse(s,dark,(43+dx,yy,9,10))
        elif individual.detail=="short cropped hair":
            d.arc(s,dark,(46+dx,50,52,24),0,3.14,5)
        if individual.age=="older adult":
            for xx in (49+dx,91+dx):
                d.line(s,dark,(xx,83),(xx+4,86),1)
                d.line(s,cream,(xx,87),(xx+4,90),1)
    for x in (56+dx,80+dx):
        if not blink:
            d.ellipse(s,(239,226,199),(x,69,11,10))
            d.ellipse(s,ink,(x+3+gaze*2,70,5,7))
        else:
            d.line(s,ink,(x,75),(x+11,75),2)
        d.line(s,dark,(x,65),(x+11,63),2)
    d.polygon(s,dark,[(67+dx,86),(77+dx,86),(72+dx,91)])
    d.line(s,ink,(72+dx,92),(72+dx,96),1)
    d.arc(s,ink,(66+dx,92,13,8),3.2,6.1,1)
    torso.blit(s,(0,breath))
    s=torso
    d.line(s,ink,(51,116),(60,129),2)
    d.line(s,ink,(92,116),(83,129),2)
    d.polygon(s,accent,[(46,103),(70,111),(97,104),(92,119),(72,124),(48,119)])
    if role=="tima":
        d.rect(s,(213,191,147),(86,122,20,25),border_radius=3)
        for y in (127,133,139):d.line(s,dark,(90,y),(102,y),1)
        d.line(s,(115,82,51),(125,96),(125,180),4)
    elif role=="fisher":
        d.arc(s,(201,188,150),(96,110,37,47),0,6.28,3)
        d.arc(s,(201,188,150),(102,116,24,34),0,6.28,2)
    elif role=="rima":
        d.rect(s,(186,150,112),(54,125,37,24),border_radius=4)
        d.line(s,accent,(55,128),(89,128),2)
    else:
        d.ellipse(s,(222,176,94),(103,139,18,25))
        d.rect(s,ink,(104,142,16,20),2,border_radius=2)
    result=pygame.transform.smoothscale(s,size)
    return result

def world_size(key):
    """Altura em pixels no mesmo espaço do herói (ground_y ~ 100)."""
    role=npc_cast.role_of(key)
    if role.startswith("nogard_"):
        from enemy_design import nogard_height
        h=nogard_height(key)+4  # margem transparente da arte civil
        return round(h*.85),h
    h={"ima":91,"rima":86,"tima":90,"healer":87,"carrier":96,"refuge":79,
       "tracker":91,"farmer":89,"carpenter":94,"fisher":91}.get(role,90)
    if key!=role:h+=sha256(key.encode()).digest()[8]%15-7
    return round(h*.75),h
