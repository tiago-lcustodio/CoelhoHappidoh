"""Tenda, companheiros de passagem e interface de acampamento em arte própria."""
import math
import pygame
from assets import get_assets
from constants import WIDTH, HEIGHT, GOLD, WHITE, UI_BG, UI_BORDER, GREEN, TEAL, CHARACTERS
from party import SUPPORT, camp_zone

def hero_at(surf,hero,x,feet,state,time,facing=1):
    assets=get_assets()
    sprite=assets.hero(hero,facing,state,time)
    surf.blit(sprite,(round(x-sprite.get_width()/2),round(feet-assets.hero_ground_y(hero))))

def draw_camp(surface,level,party,leader,cam_x,cam_y,t):
    zone=camp_zone(level)
    if not zone:return
    x=zone.centerx-round(cam_x);y=zone.bottom-round(cam_y)
    if x < -165 or x > WIDTH+165:return
    d=pygame.draw
    d.ellipse(surface,(50,47,39),(x-72,y-9,144,12))
    # Lona baixa, cordas, caixas e braseiro: sem hitboxes decorativas.
    d.polygon(surface,(54,49,41),[(x-74,y),(x-43,y-97),(x+26,y-97),(x+67,y)])
    d.polygon(surface,(111,122,89),[(x-72,y-4),(x-38,y-92),(x+21,y-92),(x+63,y-4)])
    d.polygon(surface,(155,157,112),[(x-38,y-92),(x-15,y-5),(x+63,y-4),(x+21,y-92)])
    d.line(surface,(63,54,42),(x-38,y-92),(x-15,y-5),3)
    d.polygon(surface,(45,48,42),[(x-35,y-4),(x-12,y-57),(x+9,y-4)])
    d.line(surface,(192,171,119),(x-38,y-88),(x-75,y),2)
    d.line(surface,(192,171,119),(x+21,y-88),(x+74,y),2)
    d.rect(surface,(102,76,49),(x+44,y-21,25,19),border_radius=2)
    d.line(surface,(159,121,73),(x+44,y-12),(x+69,y-12),2)
    fx=x-33;fy=y-5
    d.ellipse(surface,(55,51,47),(fx-15,fy-5,31,10))
    f=math.sin(t*9)*3
    d.polygon(surface,(222,126,56),[(fx-10,fy),(fx-6,fy-13),(fx,fy-26+f),(fx+7,fy-12),(fx+10,fy)])
    d.polygon(surface,(251,218,120),[(fx-4,fy),(fx+1,fy-16-f),(fx+5,fy)])
    # Companheiros aparecem somente na interface do acampamento.

def draw_appearances(surface,session,cam_x,cam_y,p):
    for effect in session.effects:
        x=effect.x-cam_x
        y=effect.feet-cam_y
        if -100<x<WIDTH+100:
            assets=get_assets()
            state="block" if effect.hero=="forty" else "attack" if effect.elapsed<.48 else "idle"
            style={"liana":"bow","neria":"staff_melee"}.get(effect.hero)
            if style and state=="attack":
                sprite=assets.armed_hero(effect.hero,effect.facing,state,effect.elapsed,effect.elapsed,style)
                surface.blit(sprite,(round(x-sprite.get_width()/2),round(y-assets.hero_ground_y(effect.hero))))
            else:hero_at(surface,effect.hero,x,y,state,effect.elapsed,effect.facing)
    if p.assist_guard>0:
        r=p.rect.move(-round(cam_x),-round(cam_y)).inflate(20,14)
        pygame.draw.ellipse(surface,SUPPORT["forty"].color,r,3)

class CampView:
    def __init__(self):
        self.title=pygame.font.SysFont("georgia",34,bold=True)
        self.name=pygame.font.SysFont("georgia",24,bold=True)
        self.body=pygame.font.SysFont("georgia",18)
        self.small=pygame.font.SysFont("consolas",16)
        self.cards={}
        self.leave_rect=pygame.Rect(979,594,190,45)

    @staticmethod
    def print(surface,font,text,x,y,color=WHITE):
        surface.blit(font.render(text,True,color),(x,y))

    @staticmethod
    def wrap(text,font,width):
        line=""
        for word in text.split():
            test=(line+" "+word).strip()
            if line and font.size(test)[0]>width:
                yield line;line=word
            else:line=test
        if line:yield line

    def draw(self,surface,campaign,player,session,focus,lines):
        outer=pygame.Rect(100,73,1080,574)
        pygame.draw.rect(surface,(20,25,33),outer,border_radius=15)
        pygame.draw.rect(surface,UI_BORDER,outer,2,border_radius=15)
        self.print(surface,self.title,"Acampamento de Oleakia",132,93,GOLD)
        self.print(surface,self.body,"Checkpoint ativo • os companheiros mantêm suas reservas de vida e vigor.",134,145)
        heroes=campaign.story.party
        self.cards={}
        w=min(310,(outer.w-50-20*(len(heroes)-1))//len(heroes)); gap=20
        start=outer.centerx-(len(heroes)*w+(len(heroes)-1)*gap)//2
        for i,hero in enumerate(heroes):
            x=start+i*(w+gap)
            r=pygame.Rect(x,190,w,273);self.cards[hero]=r
            pygame.draw.rect(surface,(34,41,50),r,border_radius=9)
            pygame.draw.rect(surface,GOLD if hero==focus else (98,107,111),r,3 if hero==focus else 1,border_radius=9)
            sprite=get_assets().profile(hero,(120,116),closeup=True)
            surface.blit(sprite,(x+(w-120)//2,197))
            self.print(surface,self.name if len(heroes)<=3 else self.small,CHARACTERS[hero]["name"],x+15,319,GOLD)
            self.print(surface,self.small,"EM CAMPO" if hero==player.char_id else "NA RESERVA",x+15,349,GREEN if hero==player.char_id else WHITE)
            hp,mhp,st,mst=session.resources(hero,campaign,player)
            for y,amount,total,color,label in ((378,hp,mhp,GREEN,"Vida"),(413,st,mst,TEAL,"Stamina")):
                bar=pygame.Rect(x+15,y,w-30,25)
                pygame.draw.rect(surface,(56,61,67),bar,border_radius=4)
                fill=bar.copy();fill.width=round(bar.width*min(1,max(0,amount/total)))
                if fill.width:pygame.draw.rect(surface,color,fill,border_radius=4)
                text=self.small.render(f"{label} {int(amount)}/{int(total)}",True,WHITE)
                surface.blit(text,text.get_rect(center=bar.center))
            self.print(surface,self.small,("Apoio: " if w>=300 else "")+SUPPORT[hero].name,x+15,442,GOLD)
        y=481
        if lines:
            for line in lines:
                for chunk in self.wrap(line,self.body,1000):
                    self.print(surface,self.body,chunk,134,y);y+=24
        else:
            msg="A jornada começa sozinho. Quando encontrar aliados, poderá reuni-los nos próximos acampamentos." if len(heroes)==1 else "Escolha um companheiro para assumir a viagem. T permite conversar antes de seguir."
            for chunk in self.wrap(msg,self.body,1000):
                self.print(surface,self.body,chunk,134,y);y+=24
            if focus!=player.char_id:
                spec=SUPPORT[focus]
                self.print(surface,self.body,f"Apoio: {spec.description} • {spec.cost} stamina • {int(spec.cooldown)} s",134,y,GOLD)
        self.print(surface,self.small,"← / → selecionar  •  ENTER trocar  •  T conversar  •  ESC sair",134,608,GOLD)
        pygame.draw.rect(surface,(67,79,69),self.leave_rect,border_radius=7)
        self.print(surface,self.small,"Continuar viagem",995,607,WHITE)
