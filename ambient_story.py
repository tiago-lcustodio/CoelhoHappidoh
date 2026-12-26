"""Sinalização interativa e objetos narrativos, sem alterar colisão/RNG."""
from dataclasses import dataclass
from functools import lru_cache
import pygame
from stage_catalog import STAGE_BY_ID

@dataclass(frozen=True)
class Landmark:
    x:int
    feet:int
    kind:str
    label:str=""
    theme:str=""

def install(level):
    stage=STAGE_BY_ID[level["stage_id"]]
    marks=[]
    grounds=level.get("ground",())
    solids=level["platforms"]
    obstacles=[level[k] for k in ("camp","goal","checkpoint") if isinstance(level.get(k),pygame.Rect)]
    if level.get("npc"):obstacles.append(level["npc"]["rect"])
    for ladder in level.get("ladders",()):
        obstacles.append(pygame.Rect(ladder.x-24,ladder.top,48,ladder.bottom-ladder.top))
    for key in ("portals","quest_actions","gear_caches"):
        for item in level.get(key,()):
            if hasattr(item,"x") and hasattr(item,"feet"):
                obstacles.append(pygame.Rect(item.x-30,item.feet-80,60,80))
    def place(floor,target,kind,label="",width=120,height=80):
        if floor.w<width+16:return False
        for delta in (0,75,-75,150,-150,225,-225,300,-300):
            x=max(floor.left+width//2+8,min(floor.right-width//2-8,round(target+delta)))
            rect=pygame.Rect(x-width//2,floor.top-height,width,height)
            if not any(p.top==floor.top and p.left<=rect.left and p.right>=rect.right for p in solids):continue
            if any(rect.colliderect(p) for p in solids) or any(rect.colliderect(r) for r in obstacles):continue
            if kind in ("temple","altar") and any(abs(x-o.x)<width//2+55 and abs(floor.top-o.feet)<48 for k in ("chests","hatches","cavern_links","springs","secret_doors","cavern_exits") for o in level.get(k,()) if hasattr(o,"x") and hasattr(o,"feet")):continue
            if any(abs(m.x-x)<(width//2+100) and abs(m.feet-floor.top)<height for m in marks):continue
            marks.append(Landmark(x,floor.top,kind,label,stage.theme))
            return True
        return False

    if not grounds:return
    if level.get("room_id"):
        place(grounds[0],grounds[0].left+420,"sign",level.get("room_name","Câmara de passagem"),240,83)
        place(grounds[-1],grounds[-1].centerx+200,"shelter","",100,47)
        if level.get("field_house"):
            # Caderno longe do baú e da porta de regresso.
            marks.append(Landmark(920,550,"house_book","Caderno da casa",stage.theme))
        level["landmarks"]=tuple(marks);return
    first=grounds[0]
    # O nome vem do atlas, sem revelar destinos secretos antes da descoberta.
    for floor in grounds:
        if place(floor, floor.left+430,"sign",stage.name,240,83):break
    else:
        # Uma pequena placa elevada cabe onde não há espaço para o painel completo.
        for floor in grounds:
            if place(floor,floor.centerx,"sign",stage.name,130,83):break
    from culture import culture
    from devotion import RITES,FOREIGN
    if stage.id in RITES or stage.id in FOREIGN:
        title=RITES[stage.id][1] if stage.id in RITES else FOREIGN[stage.id][0]
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*.25)):
            if place(floor,floor.centerx,"temple",title,166,145):break
        if stage.id in RITES and any(m.kind=="temple" for m in marks):
            for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*.76)):
                if abs(floor.centerx-next(m.x for m in marks if m.kind=="temple"))<240:continue
                if place(floor,floor.centerx,"altar",RITES[stage.id][2],90,75):break
    if stage.theme=="deep_forest" and stage.id<24:
        for fraction in (.15,.55,.8):
            for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*fraction)):
                if place(floor,floor.centerx,"carved_trunk","← Retorno • Trilhas →",78,100):break
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*.66)):
            if place(floor,floor.centerx,"rabbit_carving","Escultura de madeira",70,76):break
    for fraction,label in ((.38,"← Retorno   "+stage.subtitle+" →"),(.72,culture(stage.id)[4])):
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*fraction))[:4]:
            if place(floor,floor.centerx,"trail" if fraction==.38 else "sign",label,195,70):break
    if stage.id==1:
        for floor in grounds[:4]:
            if place(floor,floor.left+210,"sign","S • Olhar abaixo",180,75):break
        for ladder in level.get("ladders",()):
            floor=next((r for r in grounds if r.left<=ladder.x<=r.right and abs(r.top-ladder.bottom)<12),None)
            if floor is not None and place(floor,ladder.x+115,"sign","W/S • Escada",160,75):break
    # As pequenas reservas aparecem em câmaras reais e nos pisos inferiores.
    for tunnel in level.get("tunnels",())[:3]:
        floor=tunnel.get("floor")
        if floor is not None:place(floor,floor.centerx,"shelter","",105,48)
    for gallery in level.get("caverns",())[:4]:
        for piece in gallery["pieces"]:
            if any(y==piece.top for y,_,_ in gallery["floors"]):
                if place(piece,piece.centerx,"shelter","",100,48):break
    # Mesmo fases sem câmaras extensas têm pequenas reservas nas superfícies.
    for fraction in (.24,.61):
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*fraction))[:4]:
            if place(floor,floor.centerx,"shelter","",105,48):break
    for fraction in (.18,.49,.83):
        for floor in sorted(grounds,key=lambda r:abs(r.centerx-level["width"]*fraction))[:5]:
            if place(floor,floor.centerx,"culture",culture(stage.id)[5],110,65):break
    roles={7:"nogard_fisher",13:"nogard_fisher",17:"nogard_carpenter",19:"nogard_sailor",21:"nogard_fisher",22:"nogard_sailor",24:"nogard_keeper",26:"nogard_carpenter",27:"nogard_keeper",29:"nogard_fisher"}
    if stage.id in roles:
        # Moradores não integram a lista de inimigos; mantêm-se longe de patrulhas.
        for e in level.get("enemies",()):
            obstacles.append(pygame.Rect(e.patrol_left-35,e.rect.bottom-155,e.patrol_right-e.patrol_left+70,155))
        for fraction in (.23,.57,.78,.12):
            if any(place(floor,floor.centerx,"civil",roles[stage.id],74,125) for floor in sorted(solids,key=lambda r:abs(r.centerx-level["width"]*fraction))[:20]):break
    level["landmarks"]=tuple(marks)

def nearby_civil(level,player):
    if player.hp<=0 or player.attachment is not None:return None
    return next((m for m in level.get("landmarks",()) if m.kind=="civil" and abs(m.x-player.rect.centerx)<=65 and abs(m.feet-player.rect.bottom)<=40),None)

def nearby_inspection(level,player):
    from compendium import INSPECTIONS
    if player.hp<=0 or player.attachment is not None:return None
    return min((m for m in level.get("landmarks",()) if m.kind in (*INSPECTIONS,"house_book","culture") and abs(m.x-player.rect.centerx)<=55 and abs(m.feet-player.rect.bottom)<=38),key=lambda m:abs(m.x-player.rect.centerx),default=None)

def nearby_sign(level,player):
    """Apenas placas ao alcance, no mesmo nível; nunca reservas decorativas."""
    if player.hp<=0 or player.attachment is not None:return None
    candidates=(m for m in level.get("landmarks",()) if m.kind in ("sign","trail","carved_trunk")
                and abs(m.x-player.rect.centerx)<=55 and abs(m.feet-player.rect.bottom)<=38)
    return min(candidates,key=lambda m:(abs(m.x-player.rect.centerx),abs(m.feet-player.rect.bottom)),default=None)


def nearby_devotion(level,player):
    if player.hp<=0 or player.attachment is not None:return None
    return min((m for m in level.get("landmarks",()) if m.kind in ("temple","altar") and abs(m.x-player.rect.centerx)<=68 and abs(m.feet-player.rect.bottom)<=40),key=lambda m:abs(m.x-player.rect.centerx),default=None)

@lru_cache(maxsize=8)
def board(theme,kind):
    """Ícone sem texto; o conteúdo só é lido mediante interação."""
    img=pygame.Surface((46,30),pygame.SRCALPHA)
    d=pygame.draw
    base=(73,49,35) if theme!="dark_castle" else (62,60,56)
    d.rect(img,(34,29,24),(0,1,46,28),border_radius=4)
    d.rect(img,base,(2,3,42,24),border_radius=3)
    d.rect(img,(166,131,79),(2,3,42,24),1,border_radius=3)
    ink=(220,185,112)
    if kind=="trail":
        # Só as placas direcionais exibem setas.
        d.line(img,ink,(10,15),(36,15),2)
        d.lines(img,ink,False,((15,10),(10,15),(15,20)),2)
        d.lines(img,ink,False,((31,10),(36,15),(31,20)),2)
    else:
        # Inscrição estilizada: pequenos traços lembram palavras,
        # sem revelar o nome da região ou a dica antes de apertar R.
        for y,words in ((9,((9,19),(23,36))),
                        (15,((9,14),(18,29),(33,36))),
                        (21,((9,22),(26,32)))):
            for left,right in words:
                d.line(img,ink,(left,y),(right,y),2)
    return img

def draw(screen,level,cam_x,cam_y,time_s=0):
    ox,oy=round(cam_x),round(cam_y)
    visible=screen.get_rect().inflate(250,150)
    for mark in level.get("landmarks",()):
        x,y=mark.x-ox,mark.feet-oy
        if not visible.collidepoint(x,y):continue
        d=pygame.draw
        if mark.kind in ("sign","trail"):
            d.rect(screen,(50,40,30),(x-4,y-46,8,46),border_radius=2)
            d.line(screen,(130,96,57),(x-2,y-42),(x-2,y),2)
            b=board(mark.theme,mark.kind)
            screen.blit(b,b.get_rect(midbottom=(x,y-24)))
        elif mark.kind=="carved_trunk":
            d.polygon(screen,(68,49,35),[(x-29,y),(x-17,y-22),(x-22,y-100),(x+9,y-94),(x+12,y-19),(x+30,y)])
            d.polygon(screen,(117,85,53),[(x-9,y-4),(x-12,y-98),(x+7,y-92),(x+5,y)])
            for yy in (y-61,y-43):
                d.line(screen,(214,182,116),(x-12,yy),(x+12,yy),3)
                dx=1 if yy==y-61 else -1
                d.lines(screen,(214,182,116),False,[(x+5*dx,yy-6),(x+12*dx,yy),(x+5*dx,yy+6)],3)
        elif mark.kind=="house_book":
            # Acervo já desenhado junto à escrivaninha do interior.
            pass
        elif mark.kind=="rabbit_carving":
            d.rect(screen,(79,56,35),(x-26,y-13,52,13),border_radius=3)
            d.ellipse(screen,(151,107,62),(x-17,y-39,34,28))
            d.ellipse(screen,(181,139,80),(x-14,y-55,29,21))
            for dx in (-7,7):d.ellipse(screen,(171,124,73),(x+dx-4,y-74,8,23))
            d.circle(screen,(55,39,26),(x+8,y-46),2)
        elif mark.kind in ("temple","altar"):
            # Arquitetura de abrigo: teto baixo, nichos de sementes e lamparinas.
            wood=(100,74,47);stone=(134,124,96);ink=(53,43,34);gold=(230,184,94)
            if mark.kind=="temple":
                d.rect(screen,ink,(x-68,y-104,136,104),border_radius=5)
                d.rect(screen,stone,(x-64,y-100,128,100),border_radius=4)
                d.polygon(screen,ink,[(x-80,y-97),(x,y-143),(x+80,y-97)])
                d.polygon(screen,wood,[(x-73,y-99),(x,y-135),(x+73,y-99)])
                d.rect(screen,ink,(x-23,y-73,46,73),border_radius=17)
                d.rect(screen,(140,102,61),(x-17,y-65,34,65),border_radius=12)
                d.circle(screen,gold,(x,y-116),7,2)
                for dx in (-47,47):
                    d.rect(screen,ink,(x+dx-10,y-66,20,31),border_radius=5)
                    d.rect(screen,gold,(x+dx-5,y-60,10,18),border_radius=4)
                # Guardiã/guardião junto do lugar do pedido.
                from npc_art import npc_sprite,world_size
                key="healer" if level["stage_id"]<19 else "nogard_keeper"
                img=npc_sprite(key,world_size(key),time_s)
                screen.blit(img,img.get_rect(midbottom=(x+55,y)))
            else:
                d.rect(screen,stone,(x-35,y-16,70,16),border_radius=4)
                d.rect(screen,wood,(x-26,y-48,52,32),border_radius=4)
                d.ellipse(screen,gold,(x-20,y-59,40,16))
                for dx in (-10,0,10):d.circle(screen,(168,115,56),(x+dx,y-51),3)
                d.rect(screen,ink,(x+23,y-43,9,21));d.circle(screen,gold,(x+27,y-44),5)
        elif mark.kind=="civil":
            from npc_art import npc_sprite,world_size
            from npc_cast import civil
            identity=civil(level["stage_id"],mark.label)
            img=npc_sprite(identity,world_size(identity),time_s)
            screen.blit(img,img.get_rect(midbottom=(x,y)))
        elif mark.kind=="culture":
            wood=(100,76,46);ink=(51,43,35);gold=(184,151,91)
            if mark.theme in ("ships","wetland"):
                # Estaca de maré e rede de pesca secando.
                d.rect(screen,wood,(x-45,y-62,10,62));d.rect(screen,wood,(x+38,y-54,9,54))
                for yy in range(y-57,y-10,10):d.line(screen,gold,(x-45,yy),(x-37,yy),2)
                d.line(screen,ink,(x-36,y-46),(x+38,y-39),3)
                for i in range(0,70,9):d.line(screen,(151,133,95),(x-34+i,y-45),(x-15+i//2,y-13),1)
                for yy in range(y-39,y-12,7):d.line(screen,(151,133,95),(x-30,yy),(x+30,yy),1)
            elif mark.theme=="desert":
                for i,(w,h) in enumerate(((56,16),(40,13),(25,12),(13,10))):
                    d.ellipse(screen,(130+i*13,103+i*9,73+i*6),(x-w//2,y-16-i*11,w,h))
            elif mark.theme=="dark_castle":
                d.rect(screen,wood,(x-30,y-63,6,63));d.polygon(screen,(116,79,66),[(x-24,y-62),(x+30,y-62),(x+18,y-42),(x+30,y-25),(x-24,y-25)])
                d.circle(screen,gold,(x-3,y-45),7,2);d.rect(screen,ink,(x+16,y-16,34,16))
            else:
                d.rect(screen,wood,(x-46,y-42,92,8));d.rect(screen,wood,(x-40,y-40,7,40));d.rect(screen,wood,(x+33,y-40,7,40))
                for i in (-27,3,27):
                    d.ellipse(screen,gold,(x+i-12,y-56,24,15));d.rect(screen,ink,(x+i-10,y-53,20,4))
        else:
            # Caixotes, manta dobrada e lanterna: abrigo/depósito, não itens coletáveis.
            d.rect(screen,(48,37,28),(x-49,y-28,37,28),border_radius=2)
            d.rect(screen,(130,91,51),(x-46,y-25,31,22))
            d.line(screen,(181,142,81),(x-44,y-23),(x-17,y-5),3)
            d.rect(screen,(73,66,48),(x-5,y-13,46,13),border_radius=5)
            d.rect(screen,(145,121,76),(x-3,y-12,17,10),border_radius=4)
            d.line(screen,(53,45,33),(x+27,y-12),(x+27,y),2)
            d.rect(screen,(56,48,34),(x+15,y-37,14,23),border_radius=3)
            d.rect(screen,(224,170,74),(x+18,y-32,8,14),border_radius=2)
            d.rect(screen,(101,80,49),(x+14,y-40,16,5),border_radius=2)
