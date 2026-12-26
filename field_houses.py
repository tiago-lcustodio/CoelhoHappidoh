"""Occasional residences reuse existing safe portals and room reward IDs."""
from dataclasses import replace
import pygame
from stage_catalog import STAGE_BY_ID

HOUSES={4:"Casa da guardatrilha",7:"Casa de ancoradouro",11:"Casa de passagem",14:"Casa de arenito",
        16:"Casa dos brejos",19:"Casa de pescadores",26:"Casa das ravinas",29:"Casa das cristas"}

def install(level):
    sid=level["stage_id"]
    if sid not in HOUSES:return
    # Preserve the exact portal ID and position; only convert an existing surface
    # entrance with enough material clearance for a façade.
    for i,p in enumerate(level["portals"]):
        if p.id!="surface":continue
        body=pygame.Rect(p.x-68,p.feet-116,136,116)
        if any(r.top==p.feet and r.left<=body.left and r.right>=body.right for r in level["ground"]) and not any(body.colliderect(r) for r in level["platforms"]):
            level["portals"][i]=replace(p,name=HOUSES[sid]);return

def is_house(portal):return portal.name.startswith("Casa ")

def draw_facade(screen,x,y,theme,house=False):
    """Backdrop only: the original walkable geometry and collision stay intact."""
    d=pygame.draw
    stone=theme in ("desert","dark_castle")
    wall=(142,120,85) if stone else (100,78,53)
    edge=(66,52,38)
    if house:
        d.rect(screen,edge,(x-70,y-112,140,112),border_radius=4)
        d.rect(screen,wall,(x-66,y-108,132,108),border_radius=3)
        d.polygon(screen,edge,[(x-80,y-105),(x,y-146),(x+80,y-105)])
        d.polygon(screen,(125,86,56),[(x-71,y-108),(x,y-139),(x+71,y-108)])
        for xx in (x-50,x+50):
            d.rect(screen,edge,(xx-9,y-78,18,26),border_radius=3)
            d.rect(screen,(176,152,91),(xx-6,y-74,12,18))
            d.line(screen,edge,(xx,y-74),(xx,y-56),2)
    else:
        d.rect(screen,edge,(x-44,y-103,88,103),border_radius=21)
        d.rect(screen,wall,(x-40,y-99,80,99),border_radius=19)
        for yy in (y-86,y-62,y-38,y-14):
            d.line(screen,edge,(x-39,yy),(x-23,yy),2)
            d.line(screen,edge,(x+23,yy),(x+39,yy),2)
        d.rect(screen,edge,(x-49,y-5,98,5),border_radius=2)

def room_decor(screen,cam_y):
    d=pygame.draw;y=550-round(cam_y)
    screen.fill((68,52,41))
    for xx in range(0,screen.get_width(),96):
        d.rect(screen,(83,64,47),(xx+2,0,92,max(0,y)),border_radius=2)
        d.line(screen,(111,84,56),(xx+5,0),(xx+5,y),2)
    for yy in (y-450,y-210,y-8):d.rect(screen,(48,37,30),(0,yy,screen.get_width(),9))
    d.rect(screen,(47,57,57),(505,y-370,210,112),border_radius=14)
    d.rect(screen,(158,119,72),(505,y-370,210,112),6,border_radius=14)
    d.line(screen,(158,119,72),(610,y-366),(610,y-262),5)
    # Bookshelf, desk and a lit window distinct from a rock chamber.
    for x in (325,960):
        d.rect(screen,(93,65,42),(x-54,y-150,108,150),border_radius=4)
        for h in (42,85,128):
            d.rect(screen,(160,122,75),(x-50,y-h,100,5))
            for j in range(5):d.rect(screen,(99+12*j,88+6*j,68),(x-43+j*18,y-h-24,13,22))
    d.rect(screen,(102,72,48),(875,y-38,90,9))
    d.rect(screen,(100,70,42),(886,y-32,8,32));d.rect(screen,(100,70,42),(946,y-32,8,32))
    d.polygon(screen,(222,201,156),[(899,y-42),(920,y-48),(941,y-42),(941,y-35),(920,y-40),(899,y-35)])
