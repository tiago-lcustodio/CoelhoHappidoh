"""Travessia opcional e pequenas câmaras de exploração, em coordenadas do mundo."""
from dataclasses import dataclass
import math
import random
from functools import lru_cache
import pygame


@dataclass(frozen=True)
class Ladder:
    x: int
    top: int
    bottom: int
    landing_x: int

    def nearby(self, p):
        return ((abs(p.rect.centerx-self.x)<=42 and self.top-8<=p.rect.bottom<=self.bottom+12)
                or (abs(p.rect.centerx-self.landing_x)<=38 and abs(p.rect.bottom-self.top)<=12))


@dataclass
class Vine:
    x: int
    y: int
    length: int
    base_y: int
    natural: bool
    phase: float = 0

    def tip(self):
        angle=.75*math.sin(self.phase)
        return self.x+math.sin(angle)*self.length,self.y+math.cos(angle)*self.length

    def velocity(self):
        angle=.75*math.sin(self.phase)
        return self.length*math.cos(angle)*.75*math.cos(self.phase)*1.7/60

    def update(self,dt):
        self.phase=(self.phase+dt*1.7)%math.tau

    def nearby(self,p):
        x,y=self.tip()
        return abs(p.rect.centerx-x)<=42 and abs(p.rect.top+12-y)<=42


@dataclass(frozen=True)
class Portal:
    id: str
    x: int
    feet: int
    name: str

    def nearby(self,p):
        return abs(p.rect.centerx-self.x)<=45 and abs(p.rect.bottom-self.feet)<=36


def install(level, theme):
    """Sem alterar a lista original de inimigos, loot, plataformas ou RNG."""
    sid=level["stage_id"]
    ladders=[]
    for r,base_y,_ in level["ledges"]:
        if base_y-r.top!=116:continue
        options=[Ladder(r.left-29,r.top,base_y,r.left+25),
                 Ladder(r.right+29,r.top,base_y,r.right-25)]
        if not level.get("legacy_layout") and (r.left//90+sid+level["seed"])%2:
            options.reverse()
        # Corredor inteiro livre, base e desembarque apoiados em terreno.
        ladder=next((l for l in options if
                     any(g.left+20<=l.x<=g.right-20 and g.top==base_y for g in level["ground"]) and
                     not any(p.colliderect(pygame.Rect(l.x-20,l.top-72,40,l.bottom-l.top+72))
                             for p in level["platforms"])),None)
        if ladder is None:continue
        if ladder not in ladders:
            # Evitar que o segundo extremo de uma ponte vire escada no meio.
            if any(abs(l.x-ladder.x)<350 for l in ladders):continue
            test=pygame.Rect(ladder.x-20,ladder.top-72,40,72)
            if not any(test.colliderect(p) for p in level["platforms"]):
                ladders.append(ladder)
        if level.get("legacy_layout") and len(ladders)>= (1 if sid<7 else 2 if sid<14 else 3):break
    vines=[]
    if sid>=2:
        for r in level["lookouts"][:(1 if sid<12 else 2) if level.get("legacy_layout") else (2 if sid<8 else 3 if sid<15 else 4)]:
            base=next(g for g in level["ground"] if g.left<=r.left and r.right<=g.right)
            vines.append(Vine(r.left-150,base.top-255,165,base.top,
                              theme in ("deep_forest","meadow","wetland")))
    level.update(ladders=ladders,vines=vines)
    portals=[]
    if level.get("legacy_layout"):
        if sid>=3:
            base=level["ground"][0]
            portals.append(Portal("surface",base.left+min(510,base.width-75),base.top,"Antigo abrigo"))
        if sid>=11:
            floor=level["tunnels"][-1]["floor"]
            deck=level["tunnels"][-1]["deck"]
            portals.append(Portal("gallery",deck.left+deck.width*88//100,floor.top,"Câmara oculta"))
    else:
        name={"deep_forest":"Abrigo de raízes","meadow":"Antigo abrigo","wetland":"Refúgio dos baixios",
              "desert":"Depósito soterrado","ships":"Armazém de carga","dark_castle":"Câmara de serviço"}[theme]
        rng=random.Random(level["seed"] ^ (sid*0xD007))
        specs=[]
        if sid>=3:
            specs.append(("surface",name,rng.uniform(.30,.65),("upper","ground") if sid%3==0 else ("ground","upper")))
        specs.append(("gallery" if sid>=11 else "alcove","Câmara oculta",rng.uniform(.63,.86),("lower","ground")))
        if sid>=3 and sid%3!=2 and sid not in (11,22,23):
            specs.append(("alcove" if sid>=11 else "gallery","Passagem lateral",rng.uniform(.16,.36),("upper","lower","ground")))
        for ident,title,fraction,kinds in specs:
            x,y=choose_access(level,fraction,kinds,portals)
            portals.append(Portal(ident,x,y,title))
    level.update(portals=portals)


def choose_access(level,fraction,kinds=("ground",),reserved=()):
    """Escolhe uma superfície transitável com espaço livre para o herói."""
    groups={
        "ground":[r for r in level["ground"][1:-1] if r.height>36],
        "lower":[t["floor"] for t in level["tunnels"]],
        "upper":[r for r,base,_ in level["ledges"] if 90<=base-r.top<=130],
    }
    occupied=[*reserved,*level.get("portals",()),*level.get("chests",()),*level.get("secret_doors",())]
    target=level["width"]*fraction
    for kind in (*kinds,"ground"):
        candidates=[]
        for r in groups[kind]:
            margin=38 if kind=="upper" else 152 if kind=="ground" else 138
            for x in range(r.left+margin,r.right-margin+1,48):
                body=pygame.Rect(x-35,r.top-82,70,82)
                if any(body.colliderect(p) for p in level["platforms"]):continue
                if body.colliderect(level["camp"].inflate(100,20)):continue
                if any(abs(o.x-x)<120 and abs(o.feet-r.top)<100 for o in occupied):continue
                if any(abs(l.x-x)<65 and abs(l.top-r.top)<50 for l in level.get("ladders",())):continue
                if any(abs(v.x-x)<90 and abs(v.base_y-r.top)<50 for v in level.get("vines",())):continue
                candidates.append((abs(target-x),x,r.top))
        if candidates:
            _,x,y=min(candidates)
            return x,y
    raise ValueError("Fase sem superfície livre para passagem")


def position(p,x,feet):
    p.rect.height=p.STAND_H
    p.rect.centerx=round(x)
    p.rect.bottom=round(feet)
    p.pos_x,p.pos_y=map(float,p.rect.topleft)
    p.crouching=False
    p.riding_platform=None


def attach(p, obj, platforms):
    if p.hp<=0 or p.attack_active>0 or p.dash_timer>0 or not obj.nearby(p):
        return False
    if isinstance(obj,Ladder):
        x,feet=obj.x,min(obj.bottom,max(obj.top,p.rect.bottom))
    else:
        x,y=obj.tip()
        feet=y+p.STAND_H-12
    test=pygame.Rect(0,0,p.rect.width,p.STAND_H)
    test.midbottom=(round(x),round(feet))
    if any(test.colliderect(r) for r in platforms):
        return False
    position(p,x,feet)
    p.attachment=obj
    p.on_ground=p.blocking=False
    p.vx=p.vy=p.knockback_vx=0.0
    p._reset_combo()
    p.melee_hitbox=None
    p.state="climb" if isinstance(obj,Ladder) else "hang"
    p.state_t=0
    p.climb_phase=0.0
    return True


def release(p,jump=False,direction=0):
    obj=p.attachment
    if obj is None:return False
    p.attachment=None
    p.traversal_cd=.40
    p.on_ground=False
    p.vy=p.cfg["jump"] if jump else 1.0
    p.jumps_left=max(0,p.cfg["max_jumps"]-1) if jump else 0
    p.knockback_vx=obj.velocity() if isinstance(obj,Vine) else 0.0
    if jump and isinstance(obj,Ladder) and direction:
        p.facing=direction
        p.vx=direction*p.cfg["speed"]
    p.state="jump" if jump else "fall"
    p.state_t=0
    return True


def ladder_landing(p, obj, direction, platforms):
    """Desembarque no lado solicitado, com apoio e passagem livre no topo."""
    if not direction:return None
    half=p.rect.width//2
    reach=max(80,abs(obj.landing_x-obj.x)+20)
    preferred=obj.landing_x if (obj.landing_x-obj.x)*direction>0 else obj.x+direction*(half+24)
    origin=pygame.Rect(0,0,p.rect.width,p.STAND_H)
    origin.midbottom=(obj.x,obj.top)
    lo_limit=obj.x+1 if direction>0 else obj.x-reach
    hi_limit=obj.x+reach if direction>0 else obj.x-1
    # Limitar pelo primeiro obstáculo na altura do corpo. Assim não é
    # possível saltar através de uma parede e o custo é linear em plataformas.
    for r in platforms:
        if r.bottom<=origin.top or r.top>=origin.bottom:continue
        if origin.colliderect(r):return None
        if direction>0 and r.left>=origin.right:
            hi_limit=min(hi_limit,r.left-(p.rect.width-half))
        elif direction<0 and r.right<=origin.left:
            lo_limit=max(lo_limit,r.right+half)
    candidates=[]
    for r in platforms:
        if r.top!=obj.top:continue
        lo=max(r.left+half,lo_limit)
        hi=min(r.right-(p.rect.width-half),hi_limit)
        if lo<=hi:
            x=max(lo,min(hi,preferred))
            candidates.append((abs(x-preferred),x))
    return min(candidates)[1] if candidates else None


def follow(p,dt,keys,platforms,sounds=None):
    obj=p.attachment
    if obj is None:return False
    if isinstance(obj,Vine):
        direction=int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]))-int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        if direction:p.facing=direction
        obj.phase=(obj.phase+direction*math.cos(obj.phase)*dt*.65)%math.tau
        x,y=obj.tip()
        feet=y+p.STAND_H-12
        state="hang"
    else:
        lateral=int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]))-int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        up=bool(keys[pygame.K_w] or keys[pygame.K_UP])
        if lateral:
            if up:
                step=max(6,round(p.cfg["speed"]))
                rise=max(1,round(-p.cfg["jump"]))
                horizontal=p.rect.move(lateral*step,0)
                clearance=p.rect.union(horizontal).union(horizontal.move(0,-rise))
                if clearance.left>=0 and not any(clearance.colliderect(r) for r in platforms):
                    release(p,True,lateral)
                    if sounds is not None:sounds.play("jump")
                    return True
            else:
                landing=ladder_landing(p,obj,lateral,platforms) if p.rect.bottom<=obj.top else None
                test=p.rect.move(lateral*max(6,round(p.cfg["speed"])),0)
                if landing is not None:test.midbottom=(landing,obj.top)
                if test.left>=0 and not any(test.colliderect(r) for r in platforms):
                    release(p)
                    p.facing=lateral
                    p.vx=lateral*p.cfg["speed"]
                    position(p,test.centerx,test.bottom)
                    if landing is not None:p.on_ground=True;p.vy=0;p.jumps_left=p.cfg["max_jumps"]
                    return True
        direction=int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN]))-int(bool(keys[pygame.K_w] or keys[pygame.K_UP]))
        x=obj.x
        feet=max(obj.top,min(obj.bottom,p.rect.bottom+direction*220*dt))
        state="climb"
        top_exit=direction<0 and feet<=obj.top
        if (direction>0 and feet>=obj.bottom) or (top_exit and x!=obj.x):
            test=pygame.Rect(0,0,p.rect.width,p.STAND_H);test.midbottom=(round(x),round(feet))
            if not any(test.colliderect(r) for r in platforms):
                position(p,x,feet)
                p.attachment=None
                p.traversal_cd=.20
                p.on_ground=True
                p.jumps_left=p.cfg["max_jumps"]
                p.state="idle";p.state_t=0
                return True
    test=pygame.Rect(0,0,p.rect.width,p.STAND_H);test.midbottom=(round(x),round(feet))
    if any(test.colliderect(r) for r in platforms):
        if isinstance(obj,Ladder) and feet<=obj.top:
            p.vx=p.vy=0.
            return True
        release(p)
        return True
    old_feet=p.rect.bottom
    position(p,x,feet)
    p.state=state
    if state=="climb":
        # Um ciclo completo acompanha quatro a seis degraus reais; pausa
        # imóvel e descida percorre a animação no sentido inverso.
        stride={"happidoh":90.0,"form":86.0,"forty":82.0,"neria":91.0,"liana":86.0}[p.char_id]
        p.climb_phase=(getattr(p,"climb_phase",0.)+(old_feet-p.rect.bottom)/stride)%1
    else:p.state_t+=dt
    p.vx=p.vy=0
    p.on_ground=False
    return True


def build_room(stage_id,portal,seed,theme):
    if portal.id=="inner":
        from vertical_routes import build_inner
        return build_inner(stage_id,portal,seed,theme)
    if portal.id=="depth":
        from extra_exploration import build_depth
        return build_depth(stage_id,portal,seed,theme)
    from entities import Pickup
    from treasure import room_chests
    width=1280
    ground=pygame.Rect(0,550,width,240)
    platforms=[ground]
    items=[]
    variant=(stage_id+sum(map(ord,portal.id))+seed)%3
    if variant==0:
        platforms.extend((pygame.Rect(400,450,140,22),pygame.Rect(620,354,160,22)))
        second_y,second_x=354,690
    elif variant==1:
        platforms.append(pygame.Rect(770,434,180,22))
        second_y,second_x=434,850
    else:
        second_y,second_x=550,850
    for i,(kind,x,y) in enumerate((("coin",560,550),("tonic" if stage_id%2 else "bandage",second_x,second_y))):
        item=Pickup(x,y-35,kind)
        item.route="secret"
        item.t=0
        item.xp_key=f"secret:{portal.id}:item:{i}"
        items.append(item)
    exit_portal=Portal("exit",90,550,"Voltar à passagem")
    return dict(stage_id=stage_id,width=width,ground_y=550,seed=seed,fall_limit=820,
        segments=(),tunnels=[],lookouts=[],discovered_tunnels=set(),platforms=platforms,
        ground=[ground],ledges=[(r,550,"apoio") for r in platforms[1:]],
        transition_steps=[],moving_plats=[],crumble_plats=[],hazards=[],props=[],enemies=[],
        pickups=items,npc=None,checkpoint=pygame.Rect(-200,0,0,0),checkpoint_active=False,
        goal=pygame.Rect(-200,0,0,0),spawn=(145,478),ladders=[],vines=[],
        portals=[exit_portal],chests=room_chests(stage_id,portal,seed),room_id=portal.id,room_name=portal.name,field_house=portal.name.startswith("Casa "))


@lru_cache(maxsize=1)
def room_pattern(theme,w,h):
    from levels import TUNNEL_PALETTE
    dark,mid,_=TUNNEL_PALETTE[theme]
    surface=pygame.Surface((w,h+86))
    surface.fill(dark)
    for row in range(-1,(h+86)//43+2):
        y=row*43
        pygame.draw.line(surface,mid,(0,y),(w,y),2)
        for x in range(-80+(row%2)*48,w,96):
            pygame.draw.line(surface,mid,(x,y),(x,y+43),2)
    return surface


def draw_room_background(surf,cam_y,theme):
    from levels import TUNNEL_PALETTE
    _,_,light=TUNNEL_PALETTE[theme]
    w,h=surf.get_size()
    surf.blit(room_pattern(theme,w,h),(0,0),(0,round(cam_y)%43,w,h))
    for x in (180,490,810,1110):
        y=340-round(cam_y)
        pygame.draw.polygon(surf,light,[(x-3,y),(x+3,y),(x+3,y+28),(x-3,y+28)])
        pygame.draw.ellipse(surf,(231,178,89),(x-8,y-12,16,20))
        pygame.draw.ellipse(surf,(255,220,137),(x-4,y-7,8,12))


def draw_objects(surf,level,cam_x,cam_y):
    ox,oy=round(cam_x),round(cam_y)
    d=pygame.draw
    for l in level["ladders"]:
        x=l.x-ox;top=l.top-oy;bottom=l.bottom-oy
        if x<-40 or x>surf.get_width()+40:continue
        for xx in (x-17,x+17):
            # Montantes prolongados acima do desembarque: apoios reais
            # para as mãos nos últimos degraus, sem alterar colisão.
            d.line(surf,(52,39,29),(xx,top-30),(xx,bottom),8)
            d.line(surf,(153,117,68),(xx,top-30),(xx,bottom),4)
            d.line(surf,(187,145,84),(xx-1,top-29),(xx-1,top-21),2)
        for y in range(max(top,top+((-20-top)//18)*18),min(bottom,surf.get_height()+20),18):
            d.line(surf,(66,48,32),(x-18,y),(x+18,y),7)
            d.line(surf,(187,145,84),(x-16,y-1),(x+16,y-1),3)
    for v in (*level["vines"],*level.get("sky_vines",())):
        x,y=v.x-ox,v.y-oy
        if x<-240 or x>surf.get_width()+240:continue
        hx,hy=v.tip();hx-=ox;hy-=oy
        trunk=x-70
        d.line(surf,(62,48,34),(trunk,v.base_y-oy),(trunk,y+12),17)
        d.line(surf,(120,93,57),(trunk,y+12),(x+26,y),13)
        d.line(surf,(93,71,45),(trunk,y+67),(x-9,y+3),6)
        color=(75,122,61) if v.natural else (177,148,100)
        d.line(surf,(45,40,28),(x,y),(round(hx),round(hy)),8)
        d.line(surf,color,(x,y),(round(hx),round(hy)),4)
        if v.natural:
            for i in range(1,6):
                f=i/6;px=x+(hx-x)*f;py=y+(hy-y)*f
                d.ellipse(surf,(92,137,67),(round(px)-9,round(py)-4,18,8))
        d.circle(surf,color,(round(hx),round(hy)),7,3)
    for door in (*level["portals"],*level.get("cavern_exits",())):
        x,y=door.x-ox,door.feet-oy
        if x<-50 or x>surf.get_width()+50:continue
        from field_houses import draw_facade,is_house
        from stage_catalog import STAGE_BY_ID
        draw_facade(surf,x,y,STAGE_BY_ID[level["stage_id"]].theme,is_house(door))
        rect=pygame.Rect(x-30,y-82,60,82)
        d.rect(surf,(101,91,75),rect,border_radius=17)
        d.rect(surf,(37,31,30),rect.inflate(-12,-8),border_radius=14)
        for yy in (y-55,y-22):
            d.line(surf,(117,87,55),(x-23,yy),(x+23,yy),5)
        d.circle(surf,(227,189,97),(x+13,y-39),5)
        d.line(surf,(190,159,99),(x-29,y-3),(x+29,y-3),4)
        if door.id.startswith("site:"):
            d.rect(surf,(105,202,193),rect,3,border_radius=17)
            d.polygon(surf,(105,202,193),[(x,y-106),(x+10,y-96),(x,y-86),(x-10,y-96)])


def contextual_attach(p,level,up=False,down=False,platforms=None):
    """W/S starts a usable ladder; an airborne hero catches a nearby vine."""
    if p.attachment is not None or p.traversal_cd>0:return False
    platforms=level["platforms"] if platforms is None else platforms
    if up or down:
        for ladder in level["ladders"]:
            if up and p.rect.bottom<=ladder.top+3:continue
            if down and p.rect.bottom>=ladder.bottom-3:continue
            if attach(p,ladder,platforms):return True
    if not p.on_ground and not p.crouching:
        for vine in (*level["vines"],*level.get("sky_vines",())):
            if attach(p,vine,platforms):return True
    return False
