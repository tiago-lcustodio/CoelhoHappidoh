"""Arte vetorial original de NPCs (formas preenchidas em alta resolução/cache)."""
import pygame

# pelagem clara, escura, traje, faixa; feições e acessórios por profissão
PALETTES = {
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
_CACHE = {}


def npc_sprite(key,size):
    cache_key=(key,tuple(size))
    if cache_key in _CACHE:return _CACHE[cache_key]
    fur,dark,coat,accent=PALETTES[key]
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
        d.ellipse(s,ink,(x,108,18,40))
        d.ellipse(s,coat,(x+3,111,12,24))
        d.ellipse(s,fur,(x+3,133,12,12))
    d.rect(s,(76,53,40),(36,132,72,7),border_radius=2)
    d.rect(s,accent,(67,130,12,11),border_radius=2)
    # asymmetric ears, face and cheek highlights
    for x,y,w,h in ((43,7,22,66),(80,3,22,70)):
        d.ellipse(s,ink,(x,y,w,h))
        d.ellipse(s,fur,(x+2,y+2,w-4,h-4))
        d.ellipse(s,(171,112,99),(x+7,y+8,w-14,h-25))
        if key=="tima":d.ellipse(s,dark,(x+3,y+3,w-6,14))
    d.ellipse(s,ink,(38,48,68,64))
    d.ellipse(s,fur,(41,51,62,57))
    d.ellipse(s,cream,(54,83,38,22))
    for x in (56,80):
        d.ellipse(s,(239,226,199),(x,68,12,14))
        d.ellipse(s,ink,(x+4,70,5,9))
        d.line(s,dark,(x,65),(x+11,63),2)
    d.polygon(s,dark,[(67,86),(77,86),(72,91)])
    d.line(s,ink,(72,92),(72,96),1)
    d.arc(s,ink,(66,92,13,8),3.2,6.1,1)
    d.polygon(s,accent,[(46,103),(70,111),(97,104),(92,119),(72,124),(48,119)])
    if key=="tima":
        d.rect(s,(213,191,147),(86,122,20,25),border_radius=3)
        for y in (127,133,139):d.line(s,dark,(90,y),(102,y),1)
        d.line(s,(115,82,51),(125,96),(125,180),4)
    elif key=="fisher":
        d.arc(s,(201,188,150),(96,110,37,47),0,6.28,3)
        d.arc(s,(201,188,150),(102,116,24,34),0,6.28,2)
    elif key=="rima":
        d.rect(s,(186,150,112),(54,125,37,24),border_radius=4)
        d.line(s,accent,(55,128),(89,128),2)
    else:
        d.ellipse(s,(222,176,94),(103,139,18,25))
        d.rect(s,ink,(104,142,16,20),2,border_radius=2)
    result=pygame.transform.smoothscale(s,size)
    _CACHE[cache_key]=result
    return result
