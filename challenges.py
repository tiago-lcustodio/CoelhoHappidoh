"""Desafios clássicos de plataforma, aditivos e determinísticos a partir da fase 11."""
import math
import random
from dataclasses import dataclass
from functools import lru_cache
import pygame
from entities import Enemy, MovingPlatform, CrumblePlatform, Pickup, FallingHazard
from exploration import Vine
from enemy_design import PROFILES

@dataclass
class Terrain:
    kind:str
    rect:pygame.Rect
    phase:float=0.
    def update(self,dt):self.phase=(self.phase+dt)%4.4
    @property
    def active(self):
        return self.kind=="spikes" or self.kind=="lava" or self.kind in ("fire","crusher") and 1.35<=self.phase<2.75
    @property
    def danger(self):
        if self.kind=="crusher":
            progress=max(0.,min(1.,(self.phase-1.35)/.42,(2.75-self.phase)/.42))
            return pygame.Rect(self.rect.x,self.rect.y, self.rect.w,round(self.rect.h*progress))
        return self.rect
    @property
    def damage(self):return {"spikes":22,"fire":26,"lava":34,"crusher":38}.get(self.kind,0)

class TrialDeck(MovingPlatform):
    def __init__(self,x,y,mode,sign=1):
        super().__init__(x,y,90,20,0,0,1.0)
        self.mode=mode;self.sign=sign;self.phase=0.;self.load=0.;self.balance=0.;self.amplitude=34
        self.context="mecanismo";self.challenge=True
    def update(self,dt):
        old=self.rect.topleft
        self.phase+=dt
        if self.mode=="orbit":
            self.rect.topleft=(round(self.start_x+52*math.sin(self.phase*1.15)),round(self.start_y+self.amplitude*math.cos(self.phase*1.15)))
        elif self.mode=="seesaw":
            self.balance+=(self.load-self.balance)*min(1.,dt*2.5)
            self.rect.y=round(self.start_y+self.sign*self.amplitude*self.balance)
        else:
            self.rect.x=round(self.start_x+58*math.sin(self.phase*1.25))
        self.move_x=self.rect.x-old[0];self.move_y=self.rect.y-old[1]

class TimedDeck(CrumblePlatform):
    """Passarela intermitente, com tremor antes de sumir e reaparecimento."""
    def __init__(self,x,y):
        super().__init__(x,y,90,20);self.challenge=True;self.context="passarela temporária";self.phase=0.
    def trigger(self,sounds):pass
    def update(self,dt):
        self.phase=(self.phase+dt)%4.6
        self.state="idle" if self.phase<2.5 else "shake" if self.phase<3.2 else "gone"
        self.shake_x=round(2*math.sin(self.phase*45)) if self.state=="shake" else 0

class FieldEnemy(Enemy):
    """Fauna aérea, toca e patrulha dissimulada; janelas vulneráveis previsíveis."""
    def __init__(self,kind,x,feet,left,right,diff):
        super().__init__(kind,x,feet-PROFILES[kind].height,left,right,diff)
        self.floor=feet;self.clock=0.;self.ai_state="patrol";self.targetable=kind=="cliff_bird"
        self.home_x=x;self.attack_claimed=False
    def update(self,dt,p,projectiles,sounds):
        self.hit_flash=max(0,self.hit_flash-dt);self.anim_t+=dt*6
        dx=p.rect.centerx-self.rect.centerx
        near=abs(dx)<320 and abs(p.rect.bottom-self.floor)<170
        self.clock+=dt
        if self.ai_state=="patrol":
            self.targetable=self.kind=="cliff_bird"
            if self.kind=="cliff_bird":
                self.pos_x+=self.facing*self.speed*dt*60
                self.rect.bottom=round(self.floor-105-20*math.sin(self.clock*3))
                if self.pos_x<=self.patrol_left or self.pos_x+self.rect.w>=self.patrol_right:self.facing*=-1
            if near and self.clock>=.7:
                self.ai_state="windup";self.clock=0.;self.facing=1 if dx>=0 else -1
                self.targetable=True;self.attack_claimed=False
                if self.kind=="camouflage_guard":self.alert_pending=True
        elif self.ai_state=="windup":
            if self.kind=="cliff_bird":self.rect.bottom=round(self.floor-105)
            if self.clock>=.65:
                self.ai_state="attack";self.clock=0.
        elif self.ai_state=="attack":
            self.pos_x+=self.facing*self.speed*2.05*dt*60
            if self.kind=="cliff_bird":
                self.rect.bottom=round(self.floor-105*(1-min(1,self.clock/.32)))
            if self.clock>=.62:
                self.ai_state="recover";self.clock=0.
        elif self.ai_state=="recover":
            self.targetable=True
            if self.clock>=1.05:
                self.ai_state="patrol";self.clock=0.
        self.pos_x=max(self.patrol_left,min(self.patrol_right-self.rect.w,self.pos_x))
        self.rect.x=round(self.pos_x)
    def claim_player_hit(self,p):
        if self.attack_claimed:return False
        if super().claim_player_hit(p):
            self.attack_claimed=True;return True
        return False
    def take_damage(self,dmg,knock_dir=0,knock_strength=4.5):
        if not self.targetable:return False
        return super().take_damage(dmg,knock_dir,knock_strength)
    def draw(self,surf,cam_x,cam_y=0):
        r=self.rect.move(-round(cam_x),-round(cam_y));d=pygame.draw
        x,y=r.center
        if not self.targetable:
            # Pó, folhas e silhueta discreta denunciam a presença.
            d.ellipse(surf,(105,102,78),(r.x,r.bottom-8,r.w,8),2)
            if self.kind=="camouflage_guard":d.rect(surf,(102,125,101),r,1,border_radius=7)
            return
        if self.kind=="camouflage_guard":
            super().draw(surf,cam_x,cam_y)
            return
        if self.kind=="cliff_bird":
            wing=round(12*math.sin(self.anim_t*2.4))
            d.polygon(surf,(49,43,42),[(x-25,y+wing),(x-10,y-7),(x,y+4),(x+10,y-7),(x+25,y+wing),(x,y+12)])
            d.ellipse(surf,(126,105,79),(x-12,y-11,24,23))
            d.circle(surf,(159,142,112),(x+self.facing*10,y-6),7)
            d.polygon(surf,(215,167,77),[(x+self.facing*14,y-9),(x+self.facing*23,y-5),(x+self.facing*13,y-2)])
        elif self.kind=="burrower":
            d.ellipse(surf,(69,54,42),r);d.ellipse(surf,(147,112,77),r.inflate(-8,-9))
            for i in range(4):d.line(surf,(77,65,48),(r.x+8+i*7,r.y+8),(r.x+8+i*7,r.bottom-6),2)
            d.circle(surf,(232,183,86),(x+self.facing*14,y-3),3)
        else:
            d.ellipse(surf,(51,62,51),(r.x+5,r.bottom-18,r.w-10,17))
            stride=round(5*math.sin(self.anim_t*2)) if self.ai_state=="attack" else 0
            for leg in (-1,1):
                d.line(surf,(76,63,49),(x+leg*7,r.bottom-20),(x+leg*(8+stride),r.bottom-2),7)
            d.rect(surf,(91,111,78),(r.x+6,r.y+19,r.w-12,r.h-26),border_radius=6)
            d.circle(surf,(108,86,66),(x,r.y+15),13)
            d.polygon(surf,(61,75,59),[(x-18,r.y+16),(x,r.y-4),(x+18,r.y+16)])
            d.line(surf,(196,185,145),(x+self.facing*8,y+7),(x+self.facing*29,y-13),4)
        if self.ai_state=="windup":d.circle(surf,(242,190,82),(x,r.top-10),5)
        if self.hp<self.max_hp:
            d.rect(surf,(40,31,29),(r.x,r.top-8,r.w,4))
            d.rect(surf,(204,79,60),(r.x,r.top-8,round(r.w*self.hp/self.max_hp),4))

def install(level,theme,diff):
    level["terrain_challenges"]=[];level["fatal_pits"]=[];level["trial_decks"]=[]
    sid=level["stage_id"]
    if sid<11 or level.get("legacy_layout") or level.get("maritime"):return
    rng=random.Random(level["seed"]^0x5080A)
    ps=level["platforms"];ground=level["ground"]
    # Não bloquear NPCs, itens, áreas de troca, equipamentos, poços nem escadas.
    objects=[o for k in ("portals","hatches","secret_doors","chests","gear_caches","quest_actions","cavern_exits","cavern_links","springs") for o in level.get(k,())]
    used=[]
    def place(width,height,fraction):
        candidates=[]
        for g in ground[1:-1]:
            for x in range(g.left+105,g.right-width-104,70):
                r=pygame.Rect(x,g.top-height,width,height)
                if any(r.colliderect(p) for p in ps):continue
                if r.colliderect(level["camp"].inflate(180,40)):continue
                if any(r.inflate(120,30).collidepoint(o.x,o.feet-20) for o in objects):continue
                if any(r.inflate(50,50).colliderect(p.rect) for p in level["pickups"]):continue
                if any(r.inflate(65,40).colliderect(u) for u in used):continue
                if any(r.left-35<=l.x<=r.right+35 and l.top<r.bottom and l.bottom>r.top for l in level["ladders"]):continue
                if any(abs(x+width//2-v.x)<width//2+150 and v.y<r.bottom and v.base_y>r.top for v in (*level["vines"],*level.get("sky_vines",()))):continue
                candidates.append((abs(r.centerx-level["width"]*fraction),r,g))
        if not candidates:return None
        _,r,g=min(candidates,key=lambda z:z[0]);used.append(r);return r,g
    island={
        26:[("wind",.48),("spikes",.81)],
        27:[("slippery",.23),("slippery",.65),("wind",.86)],
        28:[("crusher",.29),("fire",.65)],
        29:[("wind",.27),("wind",.72),("spikes",.88)],
        30:[("crusher",.21),("fire",.56),("lava",.82)],
    }
    for kind,fraction in ([("spikes",.27)] + ([("slippery",.52)] if sid in (12,16,18,24) else []) +
                          ([("wind",.68)] if sid in (13,16,18,19,21,24) else []) +
                          ([("fire",.42)] if sid>=17 else []) +
                          ([("crusher",.75)] if sid>=18 else [])+
                          ([("lava",.58)] if sid in (20,25) else [])+island.get(sid,[])):
        w,h={"spikes":(78,92),"slippery":(170,86),"wind":(190,120),"fire":(72,94),"crusher":(86,170),"lava":(76,95)}[kind]
        if not level.get("classic_layout"):fraction=max(.14,min(.88,fraction+((sid*11+len(level["terrain_challenges"])*5)%7-3)*.035))
        option=place(w,h,fraction)
        if option:
            r,g=option
            if kind!="crusher":r=pygame.Rect(r.x,r.bottom-(22 if kind in ("spikes","fire","lava") else 7),r.w,22 if kind in ("spikes","fire","lava") else 7)
            level["terrain_challenges"].append(Terrain(kind,r,0. if kind=="crusher" else rng.uniform(0,1.2)))
    # Abismo real: escolher exclusivamente um vão sem piso, escada, ponte ou galeria inferior.
    pits=[]
    for a,b in zip(ground[:-2],ground[1:-1]):
        gap=b.left-a.right;y=min(a.top,b.top)
        if gap<72 or abs(a.top-b.top)>76:continue
        shaft=pygame.Rect(a.right,y+1,gap,level["fall_limit"]-y)
        air=pygame.Rect(a.right-105,y-250,gap+210,250)
        if any(shaft.colliderect(p) or air.colliderect(p) for p in ps):continue
        if any(shaft.colliderect(c.rect) for c in level["crumble_plats"]):continue
        if any(shaft.left-22<l.x<shaft.right+22 and l.bottom>y for l in level["ladders"]):continue
        if any(abs(v.x-shaft.centerx)<180 and abs(v.base_y-y)<350 for v in (*level["vines"],*level.get("sky_vines",()))):continue
        pits.append((abs(shaft.centerx-level["width"]*.62),shaft,y))
    if pits:
        chosen=sorted(pits,key=lambda a:a[0])
        selected=[chosen[0]]
        if sid>=24 and not level.get("classic_layout"):
            other=next((p for p in chosen[1:] if abs(p[1].centerx-selected[0][1].centerx)>1300),None)
            if other:selected.append(other)
        for _,shaft,y in selected:
            level["fatal_pits"].append(pygame.Rect(shaft.x,y+230,shaft.w,shaft.h-229))
            level["sky_vines"].append(Vine(shaft.centerx,y-250,170,y,theme in ("deep_forest","meadow","wetland"),0.))
    if sid>=14:
        option=place(75,190,.59)
        if option:
            r,_=option
            rock=FallingHazard(r.centerx-14,r.top,round(19*diff["dmg"]))
            rock.context="carga" if theme in ("ships","dark_castle") else "rocha"
            level["hazards"].append(rock)
    # Percursos suspensos opcionais com prêmio e mecanismos legíveis.
    if sid>=13:
        modes={13:"slide",14:"temporary",15:"seesaw",16:"orbit",17:"temporary",18:"seesaw",19:"orbit",26:"slide",27:"seesaw",28:"temporary",29:"orbit",30:"seesaw"}
        mode=modes.get(sid,("slide","orbit","seesaw")[sid%3])
        opt=place(430,235,.32 if sid%2 else .72) or place(370,220,.32 if sid%2 else .72) or place(370,190,.32 if sid%2 else .72)
        if opt:
            r,g=opt;y=g.top-(126 if r.h>=235 else 100)
            edge=100 if r.w>=430 else 75
            a=pygame.Rect(r.x,y,edge,22);b=pygame.Rect(r.right-edge,y,edge,22)
            ps.extend((a,b))
            decks=([TimedDeck(r.centerx-45,y)] if mode=="temporary" else
                   [TrialDeck(r.centerx-100,y,mode,1),TrialDeck(r.centerx+10,y,mode,-1)] if mode=="seesaw" else
                   [TrialDeck(r.centerx-45,y,mode)])
            for m in decks:
                if isinstance(m,TrialDeck):m.amplitude=34 if r.h>=220 else 15
                level["trial_decks"].append(m)
                level["crumble_plats" if isinstance(m,TimedDeck) else "moving_plats"].append(m)
            pk=Pickup(b.centerx-11,b.top-35,"relic");pk.xp_key="challenge:trial:reward";pk.route="upper";pk.t=0
            level["pickups"].append(pk)
    # Fauna/emboscadas em terreno com corredor livre; não substituir IDs de recompensas antigos.
    kinds=["cliff_bird"]+ (["burrower"] if sid>=14 else [])+ (["camouflage_guard"] if sid>=17 else [])
    for i,kind in enumerate(kinds):
        opt=place(250,180,.2+.31*i)
        if opt:
            r,g=opt
            en=FieldEnemy(kind,r.centerx-PROFILES[kind].width//2,g.top,r.left,r.right,diff)
            en.xp_key="challenge:enemy:"+kind;level["enemies"].append(en)

def prepare(level,p,dt):
    for t in level.get("terrain_challenges",()):t.update(dt)
    pair=[m for m in level.get("trial_decks",()) if getattr(m,"mode",None)=="seesaw"]
    if pair:
        load=next((m.sign for m in pair if p.riding_platform is m),0)
        for m in pair:m.load=load
    p.slippery=False;wind=0.
    for t in level.get("terrain_challenges",()):
        if t.kind in ("slippery","wind") and t.rect.left<=p.rect.centerx<=t.rect.right and abs(p.rect.bottom-t.rect.bottom)<30:
            if t.kind=="slippery":p.slippery=True
            else:wind+=1.10*math.sin(t.phase*math.tau/4.4)
    return wind

def coordinate(level,enemy,player):
    if not getattr(enemy,"alert_pending",False):return
    enemy.alert_pending=False
    for other in level["enemies"]:
        if other is enemy or not other.kind.startswith("nogard_") or other.ai_state!="patrol":continue
        if abs(other.rect.centerx-enemy.rect.centerx)<230 and abs(other.rect.bottom-enemy.floor)<50:
            other.facing=1 if player.rect.centerx>=other.rect.centerx else -1
            if getattr(other,"archetype",other.kind) in ("nogard_archer","nogard_mariner"):other.shoot_cd=min(other.shoot_cd,.35)

def damage(level,p,sounds):
    for pit in level.get("fatal_pits",()):
        if pit.collidepoint(p.rect.centerx,p.rect.top):p.hp=0;return True
    return any(t.active and t.damage and t.danger.colliderect(p.rect) and p.take_damage(t.damage,sounds,t.rect.centerx,blockable=False) for t in level.get("terrain_challenges",()))

@lru_cache(maxsize=2)
def warning_label(text="QUEDA"):
    return pygame.font.SysFont("georgia",13,bold=True).render(text,True,(255,215,123))

def pit_has_landing(level,pit):
    shaft=pygame.Rect(pit.left,pit.top-230,pit.width,pit.height+230)
    return any(shaft.colliderect(r) for r in level.get("platforms",())) or any(
        shaft.colliderect(m.rect) for m in (*level.get("moving_plats",()),*level.get("crumble_plats",())))

def validate_pits(level):
    # Uma plataforma adicionada depois da geração inicial não pode ser letal.
    level["fatal_pits"]=[p for p in level.get("fatal_pits",()) if not pit_has_landing(level,p)]

def draw(surf,level,cam_x,cam_y):
    ox,oy=round(cam_x),round(cam_y);d=pygame.draw;view=surf.get_rect().inflate(100,100)
    for pit in level.get("fatal_pits",()):
        x,y=pit.centerx-ox,pit.top-230-oy
        if view.collidepoint(x,y):
            for world_x in (pit.left-19,pit.right+19):
                bank=next((g for g in level["ground"] if g.left<=world_x<g.right),None)
                a=world_x-ox;by=bank.top-oy if bank is not None else y
                d.line(surf,(100,67,42),(a,by),(a,by-45),5)
                label=warning_label("QUEDA")
                d.rect(surf,(80,46,35),(a-28,by-51,56,20),border_radius=3)
                surf.blit(label,(a-label.get_width()//2,by-49))
                direction=1 if world_x<pit.centerx else -1
                d.polygon(surf,(232,168,73),[(a-direction*5,by-27),(a-direction*5,by-15),(a+direction*10,by-21)])
    for t in level.get("terrain_challenges",()):
        r=t.rect.move(-ox,-oy)
        if not view.colliderect(r):continue
        if t.kind=="spikes":
            for x in range(r.x,r.right-10,13):d.polygon(surf,(175,182,172),[(x,r.bottom),(x+6,r.top),(x+12,r.bottom)])
        elif t.kind in ("fire","lava"):
            d.rect(surf,(104,53,34),r,border_radius=4)
            for x in range(r.x+6,r.right-5,14):
                h=18+round(6*math.sin(t.phase*7+x)) if t.active else 5
                d.polygon(surf,(240,116,45) if t.active else (166,91,49),[(x-5,r.bottom),(x,r.bottom-h),(x+6,r.bottom)])
        elif t.kind=="crusher":
            d.line(surf,(106,91,73),r.midtop,(r.centerx,r.bottom),3)
            block=t.danger.move(-ox,-oy)
            if block.h:d.rect(surf,(104,104,98),block,border_radius=3)
            d.rect(surf,(212,163,76),(r.x,r.y,r.w,12),2)
            if .8<=t.phase<1.35:d.rect(surf,(230,178,77),r,2)
        elif t.kind=="slippery":
            d.rect(surf,(109,165,165),r,border_radius=4)
            d.line(surf,(177,205,199),r.topleft,r.topright,2)
        else:
            for x in range(r.x,r.right,36):d.line(surf,(189,208,187),(x,r.y-34),(x+24,r.y-40),2)
    for m in level.get("trial_decks",()):
        if getattr(m,"mode",None) not in ("orbit","slide"):continue
        cx,cy=round(m.start_x+45-ox),round(m.start_y-oy)
        if view.collidepoint(cx,cy):
            if m.mode=="orbit":
                d.ellipse(surf,(129,109,80),(cx-52,cy-m.amplitude,104,m.amplitude*2),2)
                d.line(surf,(137,110,70),(cx,cy),(m.rect.centerx-ox,m.rect.centery-oy),4)
                d.circle(surf,(208,169,94),(cx,cy),5)
            else:d.line(surf,(144,115,75),(cx-58,cy+24),(cx+58,cy+24),4)
    pair=[m for m in level.get("trial_decks",()) if getattr(m,"mode",None)=="seesaw"]
    if len(pair)==2:
        a,b=(m.rect.center for m in pair);a=(a[0]-ox,a[1]-oy);b=(b[0]-ox,b[1]-oy)
        pivot=((a[0]+b[0])//2,(a[1]+b[1])//2)
        if view.collidepoint(pivot):
            d.line(surf,(136,105,66),a,b,6)
            d.polygon(surf,(99,85,64),[(pivot[0]-16,pivot[1]+38),(pivot[0],pivot[1]),(pivot[0]+16,pivot[1]+38)])
