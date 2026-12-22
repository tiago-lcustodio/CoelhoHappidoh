"""Galerias sob terrenos comuns: poços, atalhos bidirecionais e impulsão."""
from dataclasses import dataclass
import math
import random
import pygame
from exploration import Ladder, Portal, position
from caverns import subtract
from constants import GRAVITY, STAGE_INFO
from treasure import Chest
from enemy_design import PROFILES

@dataclass(frozen=True)
class CaveLink(Portal):
    target: str
    dest_x: int
    dest_y: int
    symbol: int

@dataclass(frozen=True)
class Spring:
    x: int
    feet: int
    surface: int
    def nearby(self,p):
        return p.on_ground and abs(p.rect.centerx-self.x)<=38 and abs(p.rect.bottom-self.feet)<=12
    def launch(self,p,platforms):
        if not self.nearby(p) or p.hp<=0:return False
        test=pygame.Rect(0,0,p.rect.width,p.STAND_H);test.midbottom=(self.x,self.feet)
        if any(test.colliderect(r) for r in platforms):return False
        position(p,self.x,self.feet)
        p.attachment=None;p.on_ground=False;p.blocking=False
        p.vx=p.knockback_vx=0.0
        p.vy=-math.sqrt(2*GRAVITY*(self.feet-self.surface+180))-1
        p.jumps_left=max(0,p.cfg["max_jumps"]-1)
        p.spring_exit_y=self.surface-5
        p.traversal_cd=.85;p.state="jump";p.state_t=0.0
        return True

def install(level,theme):
    level["cavern_links"]=[];level["springs"]=[];level["surface_shafts"]=[]
    from difficulty_curve import soil_limit
    if level.get("maritime") or level.get("legacy_layout") or not soil_limit(level["stage_id"],level["seed"]):return
    from entities import Pickup,Enemy
    sid=level["stage_id"];rng=random.Random(level["seed"]^0x51847)
    platforms=level["platforms"];ground=level["ground"]
    old=list(level["caverns"]);used={id(g["host"]) for g in old}
    candidates=[(i,g) for i,g in enumerate(ground[:-1]) if id(g) not in used and g.w>=480 and g.h>=300]
    rng.shuffle(candidates)
    # Uma primeira oportunidade perto do início; outras espalhadas pelo mapa.
    candidates.sort(key=lambda t:(t[0]!=0 if sid<=5 else abs(t[0]/max(1,len(ground)-1)-(.18,.48,.76)[sid%3]), t[1].w<620))
    desired=soil_limit(sid,level["seed"])
    made=[];gap_used=set()
    def existing_objects():
        return (*level["portals"],*level.get("secret_doors",()),*level.get("hatches",()),
                *level["chests"],*level["cavern_exits"])
    def shaft_safe(host,x):
        r=pygame.Rect(x-55,host.top-170,110,170)
        if x-55<host.left+130 or x+55>host.right-130:return False
        if any(r.colliderect(p) for p in platforms if p is not host):return False
        if any(r.inflate(30,20).colliderect(p.rect) for p in level["pickups"]):return False
        if any(abs(o.x-x)<114 and abs(o.feet-host.top)<170 for o in existing_objects()):return False
        if any(abs(l.x-x)<105 and l.top<=host.top+5 and l.bottom>=host.top-170 or
               abs(l.landing_x-x)<105 and abs(l.top-host.top)<170 for l in level["ladders"]):return False
        if any(r.inflate(48,0).colliderect(p) for p in (level["checkpoint"],level["camp"],level["npc"]["rect"] if level["npc"] else pygame.Rect(-500,0,1,1))):return False
        for e in level["enemies"]:
            if abs(e.rect.bottom-host.top)<=2 and e.patrol_left<host.right and e.patrol_right>host.left:
                if e.kind=="nogard_cavalry":return False
                if e.rect.right>x-72 and e.rect.left<x+72:return False
                if e.rect.centerx<x and x-56-e.patrol_left<e.rect.width+20:return False
                if e.rect.centerx>x and e.patrol_right-(x+56)<e.rect.width+20:return False
        return True

    for i,host in candidates:
        if len(made)>=desired and level["surface_shafts"]:break
        if not any(p is host for p in platforms):continue
        left=host.left+32;right=host.right-32
        # Variar comprimento, posição e profundidade, preservando rocha nas bordas.
        w=min(right-left,rng.randint(510,890));x0=rng.randint(left,right-w);x1=x0+w
        depth=min(host.h-48,rng.choice((220,260,310,345)))
        y=host.top+depth;head=min(depth-38,rng.choice((135,155,180)))
        shaft=None;edge=None;spring=None;ladder=None
        options=list(range(max(x0+120,host.left+185),min(x1-120,host.right-185)+1,37))
        rng.shuffle(options)
        # Quedas internas opcionais; uma saída na borda quando existe um vão
        # aberto sem elevador, escarpa nem galeria anterior.
        if len(made)%3!=2 or not level["surface_shafts"]:
            for j,sign in ((i-1,1),(i,-1)):
                if j<0 or j>=len(ground)-1 or j in gap_used:continue
                a,b=ground[j:j+2]
                if abs(a.top-b.top)>76 or min(a.h,b.h)<300 or level["segments"][j].lift:continue
                if any(r.left==a.right for r in level["transition_steps"]):continue
                gap=b.left-a.right
                if gap<64:continue
                face=host.left if sign==1 else host.right
                # O vão permanece aberto em cima, mas ganha um piso oculto.
                y=max(a.top,b.top)+depth
                if y>host.bottom-40:continue
                x0=host.left if sign==1 else host.right-w
                x1=x0+w
                edge=(j,pygame.Rect(a.right,min(a.top,b.top),gap,y-min(a.top,b.top)),(a.right+b.left)//2)
                break
            if edge is None:
                center=next((x for x in options if shaft_safe(host,x)),None)
                if center is not None:shaft=pygame.Rect(center-55,host.top,110,y-host.top)
        hall=pygame.Rect(x0,y-head,x1-x0,head)
        holes=[hall]
        if shaft:holes.append(shaft)
        if edge:
            j,gap_rect,center=edge
            # Não atravessar nenhum elemento pré-existente no vão.
            if any(gap_rect.colliderect(p) for p in platforms if p is not host):
                edge=None
                # O corredor sem abertura deve manter uma parede sólida.
                x0=max(host.left+32,x0);x1=min(host.right-32,x1)
                hall=pygame.Rect(x0,y-head,x1-x0,head);holes=[hall]
            else:
                gap_used.add(j)
                holes.append(pygame.Rect(gap_rect.x,y-head,gap_rect.w,head))
                platforms.append(pygame.Rect(gap_rect.x,y,gap_rect.w,42))
        if not edge and not shaft:
            # Nicho interno conectado por bocas de caverna, sem buraco na superfície.
            x0=max(host.left+32,x0);x1=min(host.right-32,x1)
            hall=pygame.Rect(x0,y-head,x1-x0,head);holes=[hall]
        if (len(made)>=desired or sid<5) and not (edge or shaft):continue
        pieces=[host]
        for h in holes:pieces=[p for r in pieces for p in subtract(r,h)]
        platforms[:]=[p for p in platforms if p is not host]+pieces
        if shaft or edge:
            center=shaft.centerx if shaft else edge[2]
            surface=host.top if shaft else min(ground[edge[0]].top,ground[edge[0]+1].top)
            # A primeira descida e parte das demais usam mola; outras escadas.
            if sid>=5 and len(level["surface_shafts"])%2==0:
                spring=Spring(center,y,surface);level["springs"].append(spring)
            else:
                if shaft:
                    landing=shaft.left-28 if shaft.left-host.left>host.right-shaft.right else shaft.right+28
                else:
                    landing=host.left+28 if center<host.left else host.right-28
                    surface=host.top
                ladder=Ladder(center,surface,y,landing);level["ladders"].append(ladder)
            level["surface_shafts"].append((center,surface,y))
            if shaft:
                level["props"][:]=[p for p in level["props"] if not (shaft.left<=p[1]<=shaft.right and p[2]==host.top)]
                # Inimigos de superfície não caminham no ar sobre o poço.
                for e in level["enemies"]:
                    if abs(e.rect.bottom-host.top)<=2 and e.patrol_left<host.right and e.patrol_right>host.left:
                        if e.rect.centerx<center:e.patrol_right=min(e.patrol_right,shaft.left)
                        else:e.patrol_left=max(e.patrol_left,shaft.right)
        ident="soil-"+str(i)
        gallery=dict(id=ident,holes=holes,host=host,pieces=pieces,faces=[],floors=[(y,0,x1-x0)],
                     ladder=None,sign=1,face=x0,length=x1-x0,entry=y,guard="",soil=True,
                     surface_ladder=ladder,spring=spring)
        level["caverns"].append(gallery);made.append(gallery)
        # Locais de chegada e interação nunca coincidem com a mola ou escada.
        exclude=(shaft.centerx if shaft else edge[2] if edge else None)
        slots=[x for x in range(x0+52,x1-45,102) if exclude is None or abs(x-exclude)>=90]
        if len(slots)<2:slots=[x for x in (x0+48,x1-48) if exclude is None or abs(x-exclude)>=55]
        gallery["slots"]=slots
        if len(slots)>2:
            x=slots.pop(1)
            level["chests"].append(Chest("chest:rock:"+ident,x,y,(("coin",10+sid), (rng.choice(("herbs","ore","lore","map")),1))))
        else:
            x=x0+max(30,min(w-30,w//2+65))
            p=Pickup(x-11,y-35,rng.choice(("coin","ore","bandage","herbs")));p.xp_key="cavern:soil:loot:"+ident;p.route="cavern";p.t=0
            level["pickups"].append(p)
        if x1-x0>=560 and rng.random()<.48:
            # Mantém o centro do poço desimpedido.
            lo=x0+40;hi=x1-40
            if exclude is not None:
                if exclude-lo>hi-exclude:hi=exclude-50
                else:lo=exclude+50
            kind="scorpion" if theme=="desert" else "wolf" if sid<4 else "nogard_scout"
            if hi-lo>PROFILES[kind].width+60:
                e=Enemy(kind,(lo+hi-PROFILES[kind].width)//2,y-PROFILES[kind].height,lo,hi,diff=STAGE_INFO[sid-1]["diff"])
                e.xp_key="cavern:soil:guard:"+ident;level["enemies"].append(e)
    # Conectar as galerias novas em rede bidirecional; rota com volta real.
    # Priorizar uma boca já acessível para que nunca haja câmara isolada.
    made.sort(key=lambda g:g["face"])
    def connect(a,b):
        if not a["slots"] or not b["slots"]:return False
        ax=a["slots"].pop(0);bx=b["slots"].pop(0)
        ay=a["floors"][0][0];by=b["floors"][0][0]
        sym=len(level["cavern_links"])//2
        aid="link:"+a["id"]+":"+b["id"];bid="link:"+b["id"]+":"+a["id"]
        level["cavern_links"].extend((CaveLink(aid,ax,ay,"Passagem entre galerias",bid,bx,by,sym),
                                     CaveLink(bid,bx,by,"Passagem entre galerias",aid,ax,ay,sym)))
        return True
    # Caso algum poço tenha duas bocas próximas, a cadeia ainda exige apenas
    # um ou dois encaixes por galeria.
    for a,b in zip(made,made[1:]):connect(a,b)
    # Uma boca na rede anterior, quando há espaço livre e não se sobrepõe a NPC/baú.
    if made:
        for g in old:
            y,lo,hi=g["floors"][0]
            slots=[]
            for d in range(lo+50,hi-45,32):
                x=g["face"]+g["sign"]*d
                if any(abs(o.x-x)<100 and abs(o.feet-y)<50 for o in existing_objects()):continue
                if any(abs(q.rect.centerx-x)<110 and abs(q.rect.bottom-y)<50 for q in level["cavern_contacts"]):continue
                if any(abs(l.x-x)<65 and l.top-10<=y<=l.bottom+10 for l in level["ladders"]):continue
                slots.append(x)
            endpoint=next((a for a in (made[0],made[-1]) if a["slots"]),None)
            if slots and endpoint:
                g["slots"]=[slots[0]]
                connect(g,endpoint);break
    level["fall_limit"]=max(level["fall_limit"],max(p.top for p in platforms)+180)

def draw(screen,level,theme,cam_x,cam_y):
    d=pygame.draw;ox=round(cam_x);oy=round(cam_y)
    colors={"deep_forest":((91,70,43),(139,179,93)), "meadow":((110,76,44),(200,169,90)),
            "wetland":((66,85,66),(134,174,126)), "desert":((133,90,51),(219,170,102)),
            "dark_castle":((76,77,87),(180,157,100)), "ships":((99,68,46),(197,161,94))}
    base,accent=colors.get(theme,colors["meadow"])
    for spring in level.get("springs",()):
        x,y=spring.x-ox,spring.feet-oy
        if not screen.get_rect().inflate(100,100).collidepoint(x,y):continue
        d.rect(screen,base,(x-31,y-8,62,8),border_radius=3)
        pts=[(x+(-15 if i%2 else 15),y-8-i*4) for i in range(7)]
        d.lines(screen,(38,35,29),False,pts,6);d.lines(screen,accent,False,pts,3)
        d.rect(screen,base,(x-30,y-36,60,10),border_radius=4)
        d.rect(screen,accent,(x-27,y-36,54,4),border_radius=2)
        d.polygon(screen,accent,[(x-8,y-45),(x+8,y-45),(x,y-54)])
    for link in level.get("cavern_links",()):
        x,y=link.x-ox,link.feet-oy
        if not screen.get_rect().inflate(100,180).collidepoint(x,y):continue
        d.rect(screen,base,(x-32,y-84,64,84),border_radius=23)
        d.rect(screen,(23,25,25),(x-25,y-77,50,77),border_radius=18)
        for k in range(3):
            d.line(screen,accent,(x-12+k*12,y-67),(x-12+k*12,y-62-(link.symbol%3)*3),2)
        d.line(screen,accent,(x-30,y-3),(x+30,y-3),3)
