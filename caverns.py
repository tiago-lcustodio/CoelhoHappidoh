"""Galerias escavadas no terreno real, não salas sobrepostas à colisão."""
from dataclasses import dataclass
import random
import pygame
from exploration import Ladder,Portal
from treasure import Chest
from enemy_design import PROFILES

ALT_ENDS=(3,6,11,16,21,24)
TITLES={"aid":"Um viajante ferido","search":"O pertence perdido","rescue":"Livre das patrulhas"}
CONTACTS={"aid":"Viajante ferido","search":"Coletor","rescue":"Prisioneiro"}

@dataclass(frozen=True)
class CaveExit(Portal):
    key_event:str=""
    def unlocked(self,c,stage):
        return not self.key_event or c.inventory.claimed(stage,self.key_event)

@dataclass(frozen=True)
class CaveContact:
    ident:str
    kind:str
    rect:pygame.Rect
    target:str
    @property
    def event(self):return "cavern:quest:"+self.kind+":"+self.ident
    def nearby(self,p):return self.rect.inflate(72,20).colliderect(p.rect)
    def status(self,c,stage):
        if c.inventory.claimed(stage,self.event+":complete"):return "complete"
        if c.inventory.claimed(stage,self.event+":accept"):return "active"
        return "open"

def subtract(rect,hole):
    """Diferença retangular exata: sem pixel sólido dentro da galeria."""
    cut=rect.clip(hole)
    if not cut.width or not cut.height:return [rect]
    pieces=[pygame.Rect(rect.left,rect.top,rect.width,cut.top-rect.top),
            pygame.Rect(rect.left,cut.bottom,rect.width,rect.bottom-cut.bottom),
            pygame.Rect(rect.left,cut.top,cut.left-rect.left,cut.height),
            pygame.Rect(cut.right,cut.top,rect.right-cut.right,cut.height)]
    return [p for p in pieces if p.width and p.height]

def install(level,theme):
    level["caverns"]=[];level["cavern_contacts"]=[];level["cavern_exits"]=[]
    from difficulty_curve import rock_limit
    if level.get("maritime") or level.get("legacy_layout") or not rock_limit(level["stage_id"]):return
    from entities import Enemy,Pickup
    from settlements import SECRET_BY_STAGE
    from constants import STAGE_INFO
    sid=level["stage_id"];rng=random.Random(level["seed"]^0xC4FE80)
    # Selecionar escarpas que expõem a face de um bloco sólido. Uma caverna
    # por maciço evita que duas escavações independentes se cruzem.
    candidates=[]
    for ladder in level["cliffs"]:
        pair=next(((a,b) for a,b in zip(level["ground"],level["ground"][1:])
                   if a.right<ladder.x<b.left),None)
        if not pair:continue
        a,b=pair;high,low=(a,b) if a.top<b.top else (b,a)
        if high.width<300 or high.height<=36 or high in (level["ground"][0],level["ground"][-1]):continue
        if ladder.bottom-ladder.top<270:continue
        candidates.append((high,low,ladder))
    rng.shuffle(candidates)
    # Priorizar blocos altos e largos para os percursos de dois níveis.
    candidates.sort(key=lambda q:(q[0].width<480, q[2].bottom-q[2].top<445))
    used=set()
    for high,low,ladder in candidates:
        index=next(i for i,g in enumerate(level["ground"]) if g is high)
        if index in used:continue
        used.add(index)
        ident=str(index)
        sign=1 if high.left>low.left else -1
        face=high.left if sign==1 else high.right
        def wx(d):return face+sign*d
        def local(start,end,top,bottom):
            return pygame.Rect(min(wx(start),wx(end)),top,end-start,bottom-top)
        length=min(high.width-46,rng.randint(420,760))
        entry=ladder.bottom;head=rng.choice((150,170,188))
        # Em alguns maciços o túnel desce ainda mais; nos outros, o segundo
        # andar abre na face da escarpa e permite sair a meio da subida.
        two=length>=340 and (entry-high.top>=440 or high.bottom-entry>=360)
        down=two and high.bottom-entry>=360 and (entry-high.top<440 or rng.random()<.45)
        holes=[];floors=[];inner_ladder=None
        if two:
            upper_y=entry if down else max(high.top+220,entry-310)
            lower_y=entry+250 if down else entry
            upper_start=0
            lower_start=66 if down else 0
            shaft_start=length-88
            upper=local(upper_start,length,upper_y-head,upper_y)
            lower=local(lower_start,length,lower_y-head,lower_y)
            shaft=local(shaft_start,length,upper_y-78,lower_y)
            holes=[upper,lower,shaft]
            # Abaixo da boca superior fica piso até o eixo de descida;
            # o desembarque da escada está apoiado antes do poço.
            inner_ladder=Ladder(wx(length-44),upper_y,lower_y,wx(shaft_start-29))
            floors=[(upper_y,upper_start,shaft_start),(lower_y,lower_start,length)]
        else:
            holes=[local(0,length,entry-head,entry)]
            floors=[(entry,0,length)]
        # O corte só afeta o maciço selecionado. Não mexe no topo, no
        # checkpoint, nos inimigos anteriores ou no corredor da escada.
        pieces=[high]
        for hole in holes:
            pieces=[p for r in pieces for p in subtract(r,hole)]
        if not any(p is high for p in level["platforms"]):continue
        level["platforms"][:]=[p for p in level["platforms"] if p is not high]+pieces
        if inner_ladder:level["ladders"].append(inner_ladder)
        gallery=dict(id=ident,holes=holes,host=high,pieces=pieces,faces=[(face,entry)],
                     floors=floors,ladder=inner_ladder,sign=sign,face=face,length=length,entry=entry)
        if two and not down:gallery["faces"].append((face,upper_y))
        level["caverns"].append(gallery)
        # Surpresas distribuídas por pisos. IDs novos não alteram loot antigo.
        def place_pick(kind,d,y,event):
            p=Pickup(wx(d)-11,y-35,kind);p.xp_key=event;p.route="cavern";p.t=0
            level["pickups"].append(p)
        loot_y,lo,hi=floors[-1]
        chest_d=hi-55
        chest_id="chest:rock:"+ident
        key_event="cavern:key:"+ident if two and rng.random()<.7 else ""
        loot=(("coin",14+sid),("ore" if sid%2 else "herbs",1),("map" if rng.random()<.28 else "lore",1))
        level["chests"].append(Chest(chest_id,wx(chest_d),loot_y,loot,bool(key_event),key_event))
        if key_event:place_pick("key",min(floors[0][2]-25,135),floors[0][0],key_event)
        elif length>=380:place_pick(rng.choice(("berry","bandage","ore","herbs")),120,floors[0][0],"cavern:loot:"+ident)
        # Uma porta discreta leva a um nicho suplementar em parte das galerias.
        if two and length>=470 and rng.random()<.48:
            y,_,end=floors[0]
            level["portals"].append(Portal("rock:alcove:"+ident,wx(end-44),y,"Nicho entre as rochas"))
        # Guardas/fauna não atravessam os limites do piso nem o poço.
        guard_key="cavern:guard:"+ident
        enemy_y,lo,hi=floors[-1]
        guard=False
        if hi-lo>=250 and (sid>=3 or rng.random()<.52):
            kind=("scorpion" if theme=="desert" else "wolf" if sid==1 else "nogard_scout")
            left,right=sorted((wx(lo+40),wx(hi-90)))
            if right-left>=PROFILES[kind].width+20:
                e=Enemy(kind,(left+right-PROFILES[kind].width)//2,enemy_y-PROFILES[kind].height,left,right,diff=STAGE_INFO[sid-1]["diff"])
                e.xp_key=guard_key;level["enemies"].append(e);guard=True
        gallery["guard"]=guard_key if guard else ""
        # 2–4 maciços são suficientes para manter áreas de rocha maciça.
        if len(level["caverns"])>=rock_limit(sid):break

    double=[g for g in level["caverns"] if g["ladder"]]
    if not double:return
    # Contato real, no interior, com objetivos que persistem e aceitam retorno.
    g=double[0];kind=("search","aid","rescue")[sid%3]
    if kind=="rescue" and not g["guard"]:kind="search"
    y,lo,hi=g["floors"][0 if kind!="rescue" else 1]
    d=min(hi-55,lo+75)
    rect=pygame.Rect(g["face"]+g["sign"]*d-24,y-82,48,82)
    target=g["guard"] if kind=="rescue" else "cavern:quest:search:"+g["id"]+":token"
    contact=CaveContact(g["id"],kind,rect,target)
    level["cavern_contacts"].append(contact)
    if kind=="search":
        y,lo,hi=g["floors"][1];d=(lo+hi)//2
        p=Pickup(g["face"]+g["sign"]*d-11,y-35,"keepsake");p.route="cavern";p.xp_key=target;p.t=0
        level["pickups"].append(p)
    # Saídas secretas ficam em um maciço diferente se possível. A chave
    # está no piso superior da própria galeria ou em outra galeria.
    exit_g=max(double,key=lambda q:q["face"])
    y,lo,hi=exit_g["floors"][1]
    d=max(lo+150,hi-160)
    x=exit_g["face"]+exit_g["sign"]*d
    site=SECRET_BY_STAGE.get(sid)
    if sid in ALT_ENDS or site:
        key="cavern:exit:key"
        key_g=double[0];fy,flo,fhi=key_g["floors"][0]
        kd=min(fhi-25,flo+205)
        pk=Pickup(key_g["face"]+key_g["sign"]*kd-11,fy-35,"key");pk.route="cavern";pk.xp_key=key;pk.t=0
        level["pickups"].append(pk)
        exit_id="site:"+site.id if site and sid not in ALT_ENDS else "cavern:finish"
        name="Trilha oculta para outro lugar" if exit_id.startswith("site:") else "Saída alternativa da fase"
        level["cavern_exits"].append(CaveExit(exit_id,x,y,name,key))
    level["fall_limit"]=max(level["fall_limit"],max(p.top for p in level["platforms"])+180)

def ensure_alternate_exit(level):
    """Mantém a saída alternativa quando a introdução gradual reduz os maciços."""
    sid=level["stage_id"]
    if sid not in ALT_ENDS or level["cavern_exits"]:return
    from entities import Pickup
    objects=(*level["chests"],*level["portals"],*level["cavern_links"])
    options=[]
    for g in level["caverns"]:
        for y,lo,hi in g["floors"]:
            for d in range(lo+40,hi-39,30):
                x=g["face"]+g["sign"]*d
                body=pygame.Rect(x-20,y-90,40,90)
                if any(body.colliderect(r) for r in level["platforms"]):continue
                if not any(body.move(0,1).colliderect(r) for r in level["platforms"]):continue
                if any(abs(x-o.x)<90 and abs(y-o.feet)<60 for o in objects):continue
                if any(abs(x-l.x)<65 and l.top-30<=y<=l.bottom+30 for l in level["ladders"]):continue
                if any(abs(x-q.rect.centerx)<100 and abs(y-q.rect.bottom)<60 for q in level["cavern_contacts"]):continue
                options.append((x,y))
    if not options:return
    x,y=max(options)
    key="cavern:exit:key"
    level["cavern_exits"].append(CaveExit("cavern:finish",x,y,"Saída alternativa da fase",key))
    # Em outra boca de galeria ou em trecho transitável da superfície.
    distant=[(a,b) for a,b in options if abs(x-a)>140 or abs(y-b)>120]
    if distant:kx,ky=min(distant)
    else:
        r=level["ground"][0];kx,ky=r.left+150,r.top
    pk=Pickup(kx-11,ky-35,"key");pk.route="cavern";pk.xp_key=key;pk.t=0
    level["pickups"].append(pk)

def active(level,rect):
    return next((g for g in level.get("caverns",()) if any(h.collidepoint(rect.center) for h in g["holes"])),None)

def nearby_contact(level,p):
    return next((q for q in level.get("cavern_contacts",()) if q.nearby(p)),None)

def interact_contact(level,c,p):
    q=nearby_contact(level,p)
    if not q:return None
    sid=level["stage_id"];inv=c.inventory;status=q.status(c,sid)
    if status=="complete":return "Obrigado pela ajuda. Boa viagem!",0
    if status=="open":
        inv.mark(sid,q.event+":accept")
        return {"aid":"Preciso de um kit de curativos. R para ajudar.",
                "search":"Perdi meu pertence no outro piso. Traga-o de volta.",
                "rescue":"Derrote o guarda para me libertar."}[q.kind],0
    if q.kind=="aid":
        if not inv.supplies["bandage"]:return "É necessário um kit de curativos.",0
        inv.supplies["bandage"]-=1
    elif q.kind=="search" and not inv.claimed(sid,q.target):return "Procure o pertence no outro piso.",0
    elif q.kind=="rescue" and any(e.xp_key==q.target for e in level["enemies"]):return "O guarda ainda está aqui.",0
    inv.mark(sid,q.event+":complete")
    return "Missão subterrânea concluída • recompensa recebida",24+sid

def draw_backdrops(screen,level,theme,cam_x,cam_y):
    from levels import TUNNEL_PALETTE
    dark,mid,light=TUNNEL_PALETTE[theme];d=pygame.draw
    viewport=screen.get_rect();visible=[]
    for g in level.get("caverns",()):
        for h in g["holes"]:
            r=h.move(-round(cam_x),-round(cam_y))
            if not r.colliderect(viewport):continue
            visible.append(r)
            d.rect(screen,dark,r)
            # Estratos de fundo e iluminação esparsa; não desenhar fora da tela.
            clip=screen.get_clip();screen.set_clip(clip.clip(r))
            for yy in range(r.top+18,r.bottom,36):
                if -20<=yy<=viewport.bottom+20:d.line(screen,mid,(r.left,yy),(r.right,yy),1)
            for xx in range(r.left+36,r.right,125):
                if -30<=xx<=viewport.right+30:
                    if r.height<210:
                        y=r.top+36
                        d.line(screen,light,(xx,y-6),(xx,y+7),3)
                        d.circle(screen,(224,173,87),(xx,y),5)
                        d.circle(screen,(255,216,131),(xx,y-2),2)
                    else:d.line(screen,mid,(xx,r.top),(xx-12,r.bottom),4)
            screen.set_clip(clip)
    return visible
