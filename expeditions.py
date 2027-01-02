"""Expedições opcionais: pontos permanentes, provas próprias, recompensas e pactos."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Expedition:
    id:str
    source:str
    npc:str
    anchor:int
    name:str
    position:tuple
    theme:str
    mode:str
    brief:str
    lore:str
    gear:str
    market:str
    def event(self,step):return "bonus:"+self.id+":"+step
    def discovered(self,c):return c.inventory.claimed(self.anchor,"site:"+self.id+":discover")
    def completed(self,c):return c.inventory.claimed(self.anchor,self.event("complete"))
    def decision(self,c):
        return next((k for k in ("community","personal") if c.inventory.claimed(self.anchor,self.event(k))),None)

EXPEDITIONS=(
 Expedition("bonus_cisternas","posto_brejo","fisher",8,"Cisternas Esquecidas",(232,345),"wetland","flood",
 "Um canal antigo rompeu. Suba pelas comportas antes que a água alcance as galerias.",
 "As comunidades construíram reservatórios interligados para guardar água mesmo quando os caminhos de superfície eram interditados.",
 "f_cistern","posto_brejo"),
 Expedition("bonus_trilhos","refugio_salgueiros","tracker",11,"Trilho dos Coletores",(210,402),"deep_forest","cart",
 "Os coletores deixaram carrinhos de carga junto aos desfiladeiros. Atravesse os trilhos e recupere o registro.",
 "Os trilhos menores ligavam as reservas das famílias sem depender das vias de patrulha. O transporte comunitário era uma alternativa à concentração dos depósitos.",
 "t_rail","posto_sul"),
 Expedition("bonus_correntes","posto_arenito","tracker",14,"Mirante das Correntes",(186,514),"desert","glide",
 "Os antigos guias aproveitavam os ventos das falésias. Segure ESPAÇO no ar para planar e atravesse as correntes.",
 "As marcas dos guias assinalavam a direção dos ventos e dos abrigos. Conhecer esses sinais permitia viajar sem depender dos caminhos militares.",
 "h_wind","posto_arenito"),
 Expedition("bonus_farol","posto_partida","tracker",21,"Farol do Estreito",(665,559),"ships","storm",
 "A tempestade ameaça a travessia. Avance pelos conveses, acompanhe a câmera e vença o guardião do farol.",
 "O farol oferecia orientação aos barcos civis; seus depósitos eram disputados por quem controlava a circulação costeira.",
 "h_lantern","posto_partida"),
)
BY_ID={e.id:e for e in EXPEDITIONS}

def contact(c,site,resident):
    return next((e for e in EXPEDITIONS if e.source==site.id and e.npc==resident.key and site.available(c) and not e.decision(c)),None)

def dialogue(c,e,hero):
    from story import Scene,Line
    text=e.brief if not e.discovered(c) else "O registro ainda está lá. Procure a expedição assinalada no mapa."
    return Scene(e.event("reveal"),e.name,"Expedição secreta",(Line(e.npc,text),Line(hero,"Vou investigar o caminho.")))

def reveal(c,e):
    if e.discovered(c):return False
    c.inventory.mark(e.anchor,"site:"+e.id+":discover");return True

def complete(c,e,hero):
    if not e.discovered(c) and not getattr(c,"testing_all_places",False):return False
    inv=c.inventory
    if not inv.collect(e.anchor,e.event("complete"),"coin",110+e.anchor*3):return False
    if not e.discovered(c):reveal(c,e)
    inv.collect(e.anchor,e.event("artifact"),"artifact",1)
    inv.mark(e.anchor,"gear:"+e.gear)
    c.progress.award(hero,e.anchor,e.event("xp"),150+e.anchor*4)
    return True

def choose(c,e,choice):
    if choice not in ("community","personal") or not e.completed(c) or e.decision(c):return False
    inv=c.inventory
    if choice=="community":
        inv.mark(e.anchor,e.event(choice))
        inv.collect(e.anchor,e.event("aid:kit"),"bandage",3)
        inv.collect(e.anchor,e.event("aid:tonic"),"tonic",2)
    else:
        inv.collect(e.anchor,e.event(choice),"coin",180)
        inv.collect(e.anchor,e.event("personal:relic"),"relic",2)
    return True

def price(c,site,kind,base):
    if base is None or kind=="trade" or kind.startswith("sell:"):return base
    if site and any(e.market==site.id and e.decision(c)=="community" for e in EXPEDITIONS):
        return max(1,round(base*.85))
    return base

def build(e,seed):
    """Mapas próprios, curtos e determinísticos; a fase-âncora só identifica o save."""
    import pygame
    from entities import Enemy,MovingPlatform,Pickup,FallingHazard
    from enemy_design import PROFILES,BOSSES
    from constants import STAGE_INFO
    from dataclasses import replace
    def rect(x,y,w):return pygame.Rect(x,y,w,120)
    movers=[];enemies=[];items=[];hazards=[]
    if e.mode=="cart":
        # Carrinhos atravessam vãos largos com uma plataforma de embarque em cada margem.
        ground=[rect(0,550,460),rect(1180,550,500),rect(2390,550,730)]
        for a,b in zip(ground,ground[1:]):
            span=b.left-a.right-120
            m=MovingPlatform(a.right+span//2,a.top,120,20,dx=span/2,dy=0,speed=.62)
            m.phase=-1.57079632679;m.rect.x=a.right;m.cart=True;m.context="carrinho"
            movers.append(m)
    elif e.mode=="flood":
        ground=[rect(0,550,500),rect(580,480,300),rect(960,410,310),rect(1350,340,310),
                rect(1740,270,310),rect(2130,200,340),rect(2550,135,600)]
    elif e.mode=="glide":
        ground=[rect(0,400,640),rect(1120,460,480),rect(2120,510,570),rect(2770,500,520)]
    else:
        ground=[rect(0,550,560),rect(650,530,440),rect(1180,550,460),rect(1730,520,430),rect(2250,550,490),rect(2830,550,1350)]
        spec=replace(BOSSES[20],name="Guardião do Farol",hp=.85,windup=1.08,volley=2,charge=6.8)
        boss=Enemy("nogard_boss",3550,550-PROFILES["nogard_boss"].height,2880,4080,STAGE_INFO[e.anchor-1]["diff"],spec)
        boss.xp_key=e.event("guardian");enemies.append(boss)
    for i,r in enumerate(ground[1:-1]):
        pk=Pickup(r.centerx-11,r.top-35,"coin" if i%2==0 else "tonic")
        pk.xp_key=e.event("supply:"+str(i));pk.route="main";pk.t=0;items.append(pk)
        if e.mode=="storm" and i%2==0:
            en=Enemy("nogard_boarder",r.centerx,r.top-PROFILES["nogard_boarder"].height,r.left+30,r.right-30,STAGE_INFO[e.anchor-1]["diff"])
            en.xp_key=e.event("patrol:"+str(i));enemies.append(en)
    # Perigos longe das bordas/embarques e pontos de aterrissagem.
    diff=STAGE_INFO[e.anchor-1]["diff"]
    if e.mode in ("cart","glide","storm"):
        r=ground[1]
        rock=FallingHazard(r.centerx-14,r.top-190,round(17*diff["dmg"]))
        rock.context="carga" if e.mode in ("cart","storm") else "rocha"
        hazards.append(rock)
    if e.mode in ("cart","glide","storm"):
        r=ground[-1] if e.mode=="cart" else ground[-2]
        kind={"cart":"nogard_skirmisher","glide":"nogard_marksman","storm":"nogard_slinger"}[e.mode]
        en=Enemy(kind,r.centerx-PROFILES[kind].width//2,r.top-PROFILES[kind].height,r.left+80,r.right-150,diff)
        en.xp_key=e.event("challenge:patrol");enemies.append(en)
    if e.mode=="flood":
        r=ground[3]
        rock=FallingHazard(r.centerx-14,r.top-170,round(14*diff["dmg"]))
        rock.context="rocha";hazards.append(rock)
    last=ground[-1];width=last.right
    from enemy_design import fit_nogard_hitbox
    for enemy in enemies:fit_nogard_hitbox(enemy,ground)
    return dict(stage_id=e.anchor,bonus_id=e.id,bonus_mode=e.mode,bonus_clock=0.,flood_y=900.,scroll_front=0.,breath=5.,
                width=width,ground_y=ground[0].top,seed=seed,fall_limit=max(r.top for r in ground)+500,
                platforms=list(ground),ground=ground,segments=(),tunnels=[],lookouts=[],discovered_tunnels=set(),ledges=[],
                transition_steps=[],moving_plats=movers,crumble_plats=[],hazards=hazards,props=[],enemies=enemies,pickups=items,
                npc=None,checkpoint=pygame.Rect(-1000,0,1,1),checkpoint_active=False,camp=pygame.Rect(-1000,0,1,1),
                goal=pygame.Rect(last.right-145,last.top-90,55,90),spawn=(90,ground[0].top-72),
                ladders=[],vines=[],sky_vines=[],portals=[],chests=[],caverns=[],maritime=e.mode=="storm")

def prepare(level,p,dt):
    mode=level.get("bonus_mode")
    p.glide_allowed=mode=="glide"
    if mode is None:return 0.
    level["bonus_clock"]+=dt
    if mode=="flood" and p.rect.centerx>450:
        level["flood_started"]=True
    if mode=="flood" and level.get("flood_started"):
        level["flood_y"]=max(88.,level["flood_y"]-dt*23)
    if mode=="storm":
        if p.rect.centerx>720:level["scroll_started"]=True
        if level.get("scroll_started"):
            level["scroll_front"]=min(1980.,level["scroll_front"]+dt*84)
        return 1.25+1.15*__import__("math").sin(level["bonus_clock"]*2.1)
    return 0.

def aftermath(level,p,sounds,dt):
    if level.get("bonus_mode")=="flood":
        submerged=p.rect.top>level["flood_y"]
        level["breath"]=max(0.,level["breath"]-dt) if submerged else min(5.,level["breath"]+dt*2)
        if submerged and level["breath"]<=0:p.take_damage(22,sounds,blockable=False)
    if level.get("bonus_mode")=="storm" and level.get("scroll_started") and p.rect.right<level["scroll_front"]-40:
        p.take_damage(20,sounds,blockable=False)

def draw(screen,level,cam_x,cam_y):
    import pygame
    d=pygame.draw;mode=level.get("bonus_mode");ox,oy=round(cam_x),round(cam_y)
    if mode=="cart":
        for m in level["moving_plats"]:
            if not getattr(m,"cart",False):continue
            left=round(m.start_x-m.dx)-ox;right=round(m.start_x+m.dx)+m.rect.w-ox;y=m.rect.bottom-oy+15
            if right<0 or left>screen.get_width():continue
            d.line(screen,(121,98,68),(left,y),(right,y),6)
            d.line(screen,(173,144,96),(left,y+5),(right,y+5),2)
            r=m.rect.move(-ox,-oy)
            for x in (r.left+18,r.right-18):
                d.circle(screen,(63,56,49),(x,r.bottom+5),8);d.circle(screen,(178,138,79),(x,r.bottom+5),3)
    elif mode=="flood":
        y=round(level["flood_y"]-oy)
        if y<screen.get_height():
            y=max(0,y)
            # A faixa translúcida mostra a cota da água sem ocultar plataformas.
            water=pygame.Surface((screen.get_width(),screen.get_height()-y),pygame.SRCALPHA)
            water.fill((40,109,143,92));screen.blit(water,(0,y))
            d.line(screen,(143,211,218),(0,y),(screen.get_width(),y),3)
    elif mode=="glide":
        for g in level["ground"][:-1]:
            x=g.right-35-ox;y=g.top-oy
            if -30<x<screen.get_width()+30:
                for n in range(3):d.lines(screen,(182,224,214),False,[(x-10,y-20-n*16),(x,y-30-n*16),(x+10,y-20-n*16)],2)
    elif mode=="storm" and level.get("scroll_started"):
        x=round(level["scroll_front"]-ox)
        if 0<x<screen.get_width():
            d.line(screen,(160,211,222),(x,0),(x,screen.get_height()),3)
