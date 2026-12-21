"""Baús opcionais, localizados em superfícies reais; IDs estáveis por fase."""
from dataclasses import dataclass
import random
import pygame
from item_art import item_symbol

KEY_EVENT = "treasure:key"
UPPER_CHEST = "chest:upper"
LOCKED_CHEST = "chest:surface"
CHART_EVENT = UPPER_CHEST + ":chart"


@dataclass(frozen=True)
class Chest:
    id: str
    x: int
    feet: int
    loot: tuple
    locked: bool = False
    key_event: str = ""

    def nearby(self, player):
        return abs(player.rect.centerx-self.x)<=48 and abs(player.rect.bottom-self.feet)<=23

    def draw(self, screen, cam_x, cam_y, opened):
        x,y=self.x-round(cam_x),self.feet-round(cam_y)
        if x<-50 or x>screen.get_width()+50 or y<-50 or y>screen.get_height()+50:
            return
        # Madeira escura, rebites e ferragens (latão em cofres trancados).
        d=pygame.draw
        metal=(182,143,73) if self.locked else (116,123,119)
        d.ellipse(screen,(40,36,30),(x-29,y-8,58,10))
        body=pygame.Rect(x-25,y-25,50,25)
        d.rect(screen,(54,39,31),body,border_radius=4)
        d.rect(screen,(118,78,46),body.inflate(-4,-4),border_radius=3)
        for yy in (y-18,y-8):
            d.line(screen,(77,51,35),(x-21,yy),(x+21,yy),2)
        if opened:
            d.polygon(screen,(43,32,26),[(x-24,y-25),(x-21,y-43),(x+23,y-43),(x+25,y-25)])
            d.line(screen,metal,(x-22,y-43),(x+22,y-43),4)
            d.ellipse(screen,(27,25,25),(x-21,y-29,42,9))
        else:
            lid=pygame.Rect(x-27,y-37,54,17)
            d.rect(screen,(52,37,28),lid,border_radius=6)
            d.rect(screen,(151,104,58),lid.inflate(-4,-4),border_radius=5)
            d.line(screen,(193,136,77),(x-19,y-32),(x+19,y-32),2)
        for xx in (x-18,x+14):
            d.rect(screen,metal,(xx,y-24,5,23),border_radius=1)
            d.circle(screen,(223,205,159),(xx+2,y-5),1)
        if not opened:
            d.rect(screen,metal,(x-5,y-24,10,10),border_radius=2)
            d.circle(screen,(35,29,23),(x,y-20),2)
            if self.locked:
                screen.blit(item_symbol("key",19),(x+17,y-48))


def install_chests(level):
    from entities import Pickup
    sid=level["stage_id"]
    seed=level["seed"]
    rng=random.Random(seed ^ 0xC4E57)
    # A primeira passarela é estável, ligada pela escada da v0.22.
    ledge=level["ledges"][0][0]
    loot=[("bandage" if sid%2 else "tonic",1)] if sid<3 else [(rng.choice(("amber","dispatch")),1)]
    if sid>=4:
        loot.append(("chart",1))
    if level.get("legacy_layout"):
        x,y=ledge.right-24,ledge.top
    else:
        from exploration import choose_access
        x,y=choose_access(level,rng.uniform(.24,.82),("upper","ground"))
    level["chests"]=[Chest(UPPER_CHEST,x,y,tuple(loot))]
    if sid>=4:
        # Chave sempre na primeira galeria, antes do fim obrigatório; pode
        # ser recuperada sem abandonar a fase e fica na bolsa entre visitas.
        tunnel=level["tunnels"][0]
        deck=tunnel["deck"]
        item=Pickup(deck.left+int(deck.width*.88)-11,tunnel["floor"].top-35,"key")
        item.route="lower"
        item.t=0
        item.xp_key=KEY_EVENT
        level["pickups"].append(item)


def room_chests(stage_id, portal, seed):
    rng=random.Random(seed ^ 0xC4E57 ^ (1 if portal.id=="surface" else 2))
    is_locked=portal.id=="surface" and stage_id>=4
    kind=rng.choice(("amber","dispatch","relic")) if stage_id>=6 else "amber"
    loot=((kind,1),("coin",8+stage_id//2),("tonic" if stage_id%2 else "bandage",1))
    if (stage_id+sum(map(ord,portal.id)))%3==0:loot+= (("lore",1),)
    if stage_id%4==0:loot+= (("map",1),)
    return [Chest("chest:"+portal.id,1100,550,loot,is_locked)]
