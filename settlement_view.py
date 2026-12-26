"""Rua pacífica lateral, com cenários originais e personagens interativos."""
from dataclasses import dataclass
import math
import pygame
from constants import WIDTH, HEIGHT, GOLD, WHITE, UI_BG, UI_BORDER
from assets import make_oleake_sprite, get_assets
from levels import draw_background, draw_platform
from npc_art import npc_sprite,world_size
import npc_cast
from quests import NPC_NAMES
from animation import resting_pose

STREET_WIDTH=1660
FLOOR=550
ACTOR_X=(490,1180,835)


@dataclass
class Street:
    site: object
    x: float=125
    facing: int=1
    time: float=0
    state: str="idle"
    state_t: float=0
    inside: bool=False
    outside_x: float=125
    house_x: int=0

    def door(self):
        return next((x+100 for x in (210,740,1390) if abs(self.x-(x+124))<95),None)

    def toggle_house(self):
        if self.inside:
            self.inside=False;self.x=self.outside_x;return True
        x=self.door()
        if x is None:return False
        self.outside_x=self.x;self.house_x=x;self.x=200;self.inside=True;return True

    def house_resident(self):
        from house_culture import resident
        return resident(self.site,self.house_x)

    def near_book(self):
        return self.inside and abs(self.x-407)<=75

    @property
    def camera(self):
        return 0 if self.inside else max(0,min(STREET_WIDTH-WIDTH,self.x-WIDTH*.42))

    def update(self,dt,keys):
        direction=int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]))-int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        self.time+=dt
        state="walk" if direction else "idle"
        self.state_t=self.state_t+dt if state==self.state else 0
        self.state=state
        if direction:
            self.facing=direction
            self.x=max(42,min((WIDTH if self.inside else STREET_WIDTH)-42,self.x+direction*265*dt))

    def nearby(self):
        if self.inside:return self.house_resident() if abs(self.x-795)<=105 else None
        for x,resident in zip(ACTOR_X,self.site.residents):
            if abs(self.x-x)<=80:return resident
        return None


class SettlementView:
    def __init__(self):
        self.title=pygame.font.SysFont("georgia",29,bold=True)
        self.body=pygame.font.SysFont("georgia",19)
        self.small=pygame.font.SysFont("georgia",16)
        self.exit_rect=pygame.Rect(1075,22,180,42)

    def label(self,screen,value,pos,font=None,color=WHITE):
        screen.blit((font or self.body).render(value,True,color),pos)

    def building(self,s,x,y,theme,style):
        # Fachadas do bosque em madeira, do sul em arenito, dos cais em tábuas.
        d=pygame.draw
        stone=theme=="desert"
        coastal=theme=="ships"
        wall=(166,129,86) if stone else (133,111,77) if coastal else (117,92,66)
        dark=(57,46,37)
        roof=(110,76,49) if stone else (50,78,84) if coastal else (82,73,43)
        # Variações arquitetônicas entre residências da mesma rua.
        if style==1:
            wall=tuple(min(255,v+16) for v in wall)
            roof=tuple(max(0,v-9) for v in roof)
        elif style==2:
            wall=tuple(max(0,v-13) for v in wall)
            roof=tuple(min(255,v+12) for v in roof)
        w=248;h=175+(-22,12,0)[style%3]
        d.rect(s,dark,(x-4,y-h,w+8,h+2),border_radius=4)
        d.rect(s,wall,(x,y-h,w,h))
        for yy in range(y-h+22,y-8,24):
            d.line(s,tuple(max(0,v-24) for v in wall),(x+5,yy),(x+w-5,yy),2)
            if stone:
                for xx in range(x+25+(yy%3)*10,x+w-12,54):
                    d.line(s,dark,(xx,yy),(xx,yy+21),1)
        for xx in (x+8,x+w-12):
            d.rect(s,dark,(xx,y-h,8,h))
        d.polygon(s,dark,[(x-22,y-h+5),(x+w//2,y-h-83),(x+w+22,y-h+5)])
        d.polygon(s,roof,[(x-17,y-h),(x+w//2,y-h-74),(x+w+17,y-h)])
        for i in range(1,5):
            yy=y-h-74+i*14
            span=(w//2+17)*i/5
            d.line(s,tuple(min(255,v+25) for v in roof),(round(x+w//2-span),yy),(round(x+w//2+span),yy),2)
        d.rect(s,dark,(x+95,y-90,57,90),border_radius=6)
        d.rect(s,(86,65,46),(x+101,y-84,45,84),border_radius=4)
        for xx in (x+111,x+126,x+139):d.line(s,dark,(xx,y-80),(xx,y-3),2)
        d.circle(s,(224,180,85),(x+138,y-42),4)
        for wx in (x+25,x+174):
            d.rect(s,dark,(wx-4,y-123,49,48),border_radius=4)
            d.rect(s,(212,168,93),(wx,y-119,41,40))
            d.line(s,dark,(wx+20,y-119),(wx+20,y-79),3)
            d.line(s,dark,(wx,y-100),(wx+41,y-100),3)
        # Placa, saliência e pequena lanterna junto à porta.
        d.rect(s,(76,54,36),(x+98,y-150,52,25),border_radius=3)
        d.rect(s,(180,139,77),(x+101,y-147,46,19),2,border_radius=2)
        if style%2:d.circle(s,GOLD,(x+124,y-137),6,2)
        else:d.line(s,GOLD,(x+113,y-137),(x+135,y-137),3)
        d.line(s,dark,(x+160,y-92),(x+177,y-92),3)
        d.rect(s,(53,43,32),(x+168,y-91,15,24),border_radius=3)
        d.rect(s,(240,190,92),(x+171,y-88,9,17),border_radius=2)

    def stall(self,s,x,y,site):
        d=pygame.draw
        dark=(61,43,32)
        cloth={"deep_forest":(84,128,88),"meadow":(66,111,137),"ships":(108,90,140)}.get(site.theme,(145,103,68))
        for xx in (x-110,x+110):
            d.rect(s,dark,(xx-5,y-176,11,176))
            d.line(s,(172,130,79),(xx,y-170),(xx,y),3)
        d.polygon(s,dark,[(x-133,y-145),(x-100,y-182),(x+100,y-182),(x+133,y-145)])
        d.polygon(s,cloth,[(x-128,y-147),(x-96,y-178),(x+96,y-178),(x+128,y-147)])
        for xx in range(x-118,x+110,44):
            d.polygon(s,(219,192,144),[(xx,y-148),(xx+22,y-148),(xx+20,y-133),(xx+2,y-133)])
        d.rect(s,dark,(x-101,y-55,202,55),border_radius=4)
        d.rect(s,(127,88,49),(x-96,y-50,192,45))
        d.rect(s,(183,141,84),(x-107,y-60,214,11),border_radius=3)
        for xx in range(x-89,x+90,32):d.line(s,dark,(xx,y-49),(xx,y-7),2)
        for i,xx in enumerate(range(x-85,x+90,35)):
            d.ellipse(s,(87,63,44),(xx,y-83,25,23))
            d.ellipse(s,(205,170,112) if i%2 else (112,155,128),(xx+4,y-79,17,16))

    def draw(self,screen,street,hero,campaign,time_s):
        site=street.site;cam=street.camera
        if street.inside:
            self.draw_house(screen,street,hero,campaign,time_s);return
        draw_background(screen,site.theme,cam,WIDTH,HEIGHT,STREET_WIDTH,time_s,site.anchor)
        # Casas e posto no fundo, não obstruem a rua.
        for i,x in enumerate((210,740,1390)):
            vx=round(x-cam)
            if -270<vx<WIDTH+20:self.building(screen,vx,FLOOR,site.theme,i)
        if site.market:self.stall(screen,round(ACTOR_X[0]-cam),FLOOR,site)
        # Caixotes, bancos e sinal de retorno.
        d=pygame.draw
        for x in (690,970,1500):
            vx=round(x-cam)
            if -60<vx<WIDTH+60:
                d.rect(screen,(83,59,40),(vx,FLOOR-38,45,38),border_radius=3)
                d.rect(screen,(143,101,59),(vx+3,FLOOR-35,39,32))
                d.line(screen,(79,56,37),(vx+4,FLOOR-34),(vx+41,FLOOR-5),4)
        # Objetos de trabalho situam cada comunidade no seu ambiente.
        for x in (150,960,1580):
            vx=round(x-cam)
            if not -80<vx<WIDTH+80:continue
            if site.theme=="ships":
                d.ellipse(screen,(61,44,34),(vx-19,FLOOR-48,38,49))
                d.rect(screen,(123,90,54),(vx-17,FLOOR-43,34,40),border_radius=7)
                for yy in (FLOOR-35,FLOOR-13):d.rect(screen,(67,77,77),(vx-18,yy,36,5),border_radius=2)
                d.ellipse(screen,(173,125,70),(vx-17,FLOOR-47,34,10))
            elif site.theme=="desert":
                d.ellipse(screen,(59,44,35),(vx-16,FLOOR-34,32,34))
                d.ellipse(screen,(171,111,69),(vx-13,FLOOR-31,26,28))
                d.rect(screen,(132,80,49),(vx-8,FLOOR-39,16,10),border_radius=4)
                d.ellipse(screen,(63,48,36),(vx-7,FLOOR-40,14,5))
            else:
                d.rect(screen,(95,66,39),(vx-29,FLOOR-18,58,18),border_radius=3)
                for i in range(5):
                    xx=vx-23+i*11
                    d.line(screen,(67,99,62),(xx,FLOOR-18),(xx+2,FLOOR-37),3)
                    d.ellipse(screen,(99,142,83),(xx-6,FLOOR-39,12,9))
                    d.circle(screen,(209,170,87),(xx+2,FLOOR-38),3)
        draw_platform(screen,pygame.Rect(0,FLOOR,STREET_WIDTH,220),site.theme,cam)
        ex=round(82-cam)
        d.rect(screen,(70,51,34),(ex-4,FLOOR-91,9,91))
        d.polygon(screen,(110,79,44),[(ex-45,FLOOR-85),(ex+35,FLOOR-85),(ex+35,FLOOR-55),(ex-45,FLOOR-55),(ex-62,FLOOR-70)])
        self.label(screen,"MAPA",(ex-35,FLOOR-80),self.small,GOLD)
        nearby=street.nearby()
        for x,res in zip(ACTOR_X,site.residents):
            vx=round(x-cam)
            if not -110<vx<WIDTH+110:continue
            identity=npc_cast.street(site.id,res.key)
            img=npc_sprite(identity,world_size(identity),time_s,res==nearby)
            d.ellipse(screen,(52,44,35),(vx-28,FLOOR-7,56,12))
            screen.blit(img,img.get_rect(midbottom=(vx,FLOOR+4)))
            from personal_quests import contact
            mission=next((q for h in campaign.story.party if (q:=contact(campaign,site,res,h))),None)
            from field_quests import contact as community_contact
            side=community_contact(campaign,site,res)
            from expeditions import contact as expedition_contact
            expedition=expedition_contact(campaign,site,res)
            if expedition or side or mission and mission.status(campaign) in ("open","ready"):
                d.circle(screen,GOLD,(vx,FLOOR-142),9)
                self.label(screen,"!",(vx-3,FLOOR-152),self.small,(43,43,40))
            name=npc_cast.name(identity)
            label=self.small.render(name,True,WHITE)
            box=label.get_rect(midbottom=(vx,FLOOR-img.get_height()-12)).inflate(16,8)
            d.rect(screen,UI_BG,box,border_radius=5)
            screen.blit(label,label.get_rect(center=box.center))
        px=round(street.x-cam)
        facing,state,t=street.facing,street.state,street.state_t
        if state=="idle":facing,state,t=resting_pose(hero,street.state_t,facing)
        sprite=make_oleake_sprite(hero,facing,state,street.time,t)
        screen.blit(sprite,(px-sprite.get_width()//2,FLOOR-get_assets().hero_ground_y(hero)))
        # HUD restrito ao necessário, sem XP/vida de combate.
        d.rect(screen,UI_BG,(20,17,690,84),border_radius=10)
        d.rect(screen,UI_BORDER,(20,17,690,84),1,border_radius=10)
        self.label(screen,site.name,(37,28),self.title,GOLD)
        self.label(screen,"A/D caminhar • TAB herói • G conversar com grupo",(38,70),self.small)
        d.rect(screen,UI_BG,self.exit_rect,border_radius=7)
        d.rect(screen,UI_BORDER,self.exit_rect,1,border_radius=7)
        self.label(screen,"ESC • Mapa",(1094,33),self.body,GOLD)
        self.label(screen,f"Bolsa: {campaign.inventory.coins} moedas",(1030,78),self.small,WHITE)
        if street.door() is not None:
            self.label(screen,"H • Entrar na casa",(WIDTH//2-90,HEIGHT-110),self.body,GOLD)
        if nearby or street.x<145:
            hint=("R • Voltar ao mapa" if not nearby else
                  "R • Negociar  |  V • Conversar com "+npc_cast.name(npc_cast.street(site.id,nearby.key)) if nearby.key==site.merchant else
                  "R • Conversar com "+npc_cast.name(npc_cast.street(site.id,nearby.key)))
            if nearby:
                from expeditions import contact as expedition_contact
                if expedition_contact(campaign,site,nearby):hint+=" • B: Expedição"
            text=self.body.render(hint,True,GOLD)
            box=text.get_rect(center=(WIDTH//2,HEIGHT-54)).inflate(24,15)
            d.rect(screen,UI_BG,box,border_radius=8)
            d.rect(screen,UI_BORDER,box,1,border_radius=8)
            screen.blit(text,text.get_rect(center=box.center))

    def draw_house(self,screen,street,hero,campaign,t):
        d=pygame.draw;screen.fill((55,43,37))
        for x in range(0,WIDTH,145):d.rect(screen,(76,59,46),(x+3,115,137,440),border_radius=5)
        d.rect(screen,(48,36,29),(0,530,WIDTH,190))
        for x in range(0,WIDTH,160):d.line(screen,(100,74,49),(x,530),(x-110,720),3)
        d.rect(screen,(35,35,31),(70,290,125,240),border_radius=45);d.rect(screen,(145,109,66),(70,290,125,240),7,border_radius=45)
        for x in (300,600,1050):
            d.rect(screen,(105,75,46),(x,465,135,65),border_radius=4)
            for j in range(4):d.rect(screen,(161,119,66),(x+12+j*28,438,20,28),border_radius=2)
        d.rect(screen,(39,58,62),(500,160,260,150),border_radius=40)
        d.rect(screen,(164,128,75),(500,160,260,150),9,border_radius=40)
        d.line(screen,(164,128,75),(630,163),(630,306),8)
        d.line(screen,(164,128,75),(503,235),(757,235),8)
        resident=street.house_resident()
        recruit=npc_cast.recruit_at(campaign,street.site.id,street.house_x)
        identity=recruit or npc_cast.house(street.site.id,street.house_x) or resident.key
        if recruit:
            img=get_assets().hero(recruit,-1,"idle",t)
            screen.blit(img,(795-img.get_width()//2,530-get_assets().hero_ground_y(recruit)))
        else:
            img=npc_sprite(identity,world_size(identity),t,street.nearby() is not None)
            screen.blit(img,img.get_rect(midbottom=(795,533)))
        self.label(screen,npc_cast.name(identity),(740,365),self.body,GOLD)
        from constants import CHARACTERS
        role=CHARACTERS[recruit]["role"] if recruit else npc_cast.ROLE_LABELS.get(resident.key,"Morador")
        self.label(screen,role,(740,388),self.small)
        sprite=get_assets().hero(hero,street.facing,street.state,t,street.state_t)
        screen.blit(sprite,(round(street.x)-sprite.get_width()//2,530-get_assets().hero_ground_y(hero)))
        from house_culture import details
        title,key,book,_=details(street.site,street.house_x)
        # Acervo interativo e decoração de acordo com o uso da casa.
        d.rect(screen,(65,44,31),(375,421,66,15),border_radius=3)
        d.polygon(screen,(219,197,147),[(380,417),(406,409),(432,417),(432,428),(406,423),(380,428)])
        d.line(screen,(99,73,48),(406,410),(406,423),2)
        if "Oficina" in title:
            for x in (618,650,682):d.line(screen,(180,153,100),(x,430),(x+10,452),5)
        elif "redes" in title:
            for x in range(1055,1180,12):d.line(screen,(154,134,94),(x,390),(x,470))
            for y in range(390,470,12):d.line(screen,(154,134,94),(1055,y),(1175,y))
        self.label(screen,street.site.name+" • "+title,(35,32),self.title,GOLD)
        if street.x<=225:self.label(screen,"R • Sair pela porta",(WIDTH//2-95,650),self.body,GOLD)
        elif street.near_book():self.label(screen,"R • Ler "+book,(WIDTH//2-110,650),self.body,GOLD)
        self.label(screen,"A/D caminhar • R na porta / H / ESC sair • G grupo",(35,75),self.body)
        if street.nearby():self.label(screen,"R • Conversar com "+npc_cast.name(identity),(WIDTH//2-70,650),self.body,GOLD)
