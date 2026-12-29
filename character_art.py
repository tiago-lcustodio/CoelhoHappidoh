"""Atlases originais de Virtude: arte separada da cinemática e dos equipamentos.

As peças são encaixadas nas regiões legadas (incluindo o pivô original).
O esqueleto, o comprimento dos membros, os clips e a física permanecem os mesmos.
"""
from pathlib import Path
from functools import lru_cache
import pygame

DIRECTORY=Path(__file__).resolve().parent/"art"
HEROES=("happidoh","forty","form","neria")
CELL=80
CIV_CELL=(88,128)
HERO_PARTS={"head":0,"front":1,"ear":2,"body":3,"upper":4,"fore":5,"thigh":6,"boot":7,"scarf":8}
NOGARD_PARTS={"body":4,"upper":5,"fore":6,"thigh":7,"boot":8,"cape":9,"heavy":10,"quiver":11}

@lru_cache(maxsize=24)
def load(directory,key):
    try:
        image=pygame.image.load(str(Path(directory)/("paint_"+key+".png")))
        return image
    except (OSError,pygame.error):
        return None

def tile(sheet,index,columns,cell=(CELL,CELL)):
    if sheet is None:return None
    w,h=cell
    rect=pygame.Rect((index%columns)*w,(index//columns)*h,w,h)
    if not sheet.get_rect().contains(rect):return None
    image=sheet.subsurface(rect)
    bounds=image.get_bounding_rect(min_alpha=12)
    return image.subsurface(bounds) if bounds.w and bounds.h else None

def fit(source,old,head=False,tint=None):
    """Substitui apenas a área pintada; preserva o tamanho e os pivôs legados."""
    if source is None:return None
    target=old.get_bounding_rect(min_alpha=12)
    if not target.w or not target.h:return None
    if head:
        # Não achatar rostos a ponto de perder a expressão. Alinhar a base do
        # pescoço ao encaixe da cabeça, compensando a largura pelo centro.
        width=min(target.w,max(1,round(target.h*source.get_width()/source.get_height())))
        target=pygame.Rect(target.centerx-width//2,target.y,width,target.h)
    image=pygame.transform.smoothscale(source,target.size)
    if tint:
        image.fill((*tint,255),special_flags=pygame.BLEND_RGBA_MULT)
    result=pygame.Surface(old.get_size(),pygame.SRCALPHA)
    result.blit(image,target)
    return result

def hero_part(sheet,name,region,old,hero):
    if region=="h_victory_hand":return None  # palma aberta do gesto de vitória
    key=name.split("_")[-1]
    if key=="head" and region.endswith("_front"):key="front"
    if key not in HERO_PARTS:return None
    source=tile(sheet,HERO_PARTS[key],3)
    if source is not None and key=="ear" and region=="t_bent_ear":
        # A orelha caída de Forty continua assimétrica, inclusive de frente.
        source=pygame.transform.rotate(source,-37)
    shade=(210,210,210) if name.startswith("far_") and key not in ("ear",) else None
    return fit(source,old,head=key in ("head","front"),tint=shade)

# Tons próprios da função militar; os sete comandantes mantêm suas insígnias,
# lanças e capas específicas do atlas de oficiais.
UNIT_TINT={
    "nogard_scout":(230,217,180),
    "nogard_archer":(190,211,219),
    "nogard_guard":(215,218,205),
    "nogard_lancer":(216,193,172),
    "nogard_heavy":(205,194,174),
    "nogard_cavalry":(201,217,209),
    "nogard_boss":(250,239,214),
}
BOSS_TINT={5:(205,237,188),10:(187,215,255),15:(255,185,153),20:(222,190,245),
           25:(178,232,217),28:(255,222,163),30:(244,166,168)}

def nogard_face_index(phenotype=None,boss_stage=None):
    return (boss_stage if boss_stage is not None else phenotype or 0)%4

def humanoid_nogard_face(phenotype=None,boss_stage=None):
    """As duas células humanoides do atlas, distintas dos focinhos dracônicos."""
    return nogard_face_index(phenotype,boss_stage) in (2,3)

NOGARD_HUMANOID_HEAD_SCALE=.66
NOGARD_REPTILIAN_HEAD_SCALE=.68

def nogard_part(sheet,name,region,old,actor,phenotype,boss_stage):
    if region.startswith("mount_"):return None
    key={"rider":"body","rider_head":"head","rider_leg":"thigh",
         "rider_boot":"boot","arm":"upper","forearm":"fore"}.get(name,name.split("_")[-1])
    if key=="head":
        index=nogard_face_index(phenotype,boss_stage)
        # Um soldado mantém o mesmo rosto em toda a animação e ao espelhar.
        result=fit(tile(sheet,index,4),old,head=True)
        if result is not None and boss_stage:
            r=result.get_bounding_rect(min_alpha=12)
            # Brasão dourado fixo no alto da crista; o rosto fica descoberto.
            gold=BOSS_TINT.get(boss_stage,(225,190,112))
            pygame.draw.line(result,(86,57,34),(r.left+r.w//4,r.top+r.h//4),
                             (r.centerx,r.top+r.h//6),3)
            pygame.draw.line(result,gold,(r.left+r.w//4,r.top+r.h//4),
                             (r.centerx,r.top+r.h//6),1)
        return result
    if key=="cape" and boss_stage is not None:return None  # manter a capa com brasão único
    if key=="body" and actor in ("nogard_guard","nogard_heavy","nogard_boss"):key="heavy"
    if key not in NOGARD_PARTS:return None
    tint=BOSS_TINT.get(boss_stage,UNIT_TINT.get(actor)) if key in ("body","heavy","upper","fore") else None
    if name.startswith("far_"):
        tint=tuple(round(v*.83) for v in (tint or (255,255,255)))
    return fit(tile(sheet,NOGARD_PARTS[key],4),old,tint=tint)

def fauna_part(sheet,name,region,old,actor):
    if actor=="nogard_cavalry" and region.startswith("mount_"):
        index={"mount_body":0,"mount_head":1,"mount_leg":2,"mount_tail":3}.get(region)
    elif actor=="wolf":
        index={"body":4,"head":5,"far_front":6,"near_front":6,
               "far_hind":7,"near_hind":7,"tail":8}.get(name)
    elif actor=="scorpion":
        index={"body":9,"claw_far":10,"claw_near":10,"tail1":12,"tail2":13,
               "tail3":14,"stinger":15}.get(name,11 if region=="s_leg" else None)
    else:return None
    if index is None:return None
    source=tile(sheet,index,4)
    if source is not None and actor=="scorpion" and name in ("tail1","tail2","tail3"):
        source=pygame.transform.rotate(source,90)
    return fit(source,old,tint=(205,205,205) if name.startswith("far") or name=="claw_far" else None)

# Cada entrada é um desenho de corpo inteiro, não um retrato esticado.
OLEAKE_ROLES=("merchant_forest","merchant_east","merchant_south","merchant_tip",
               "ima","rima","tima","fisher","lookout","carrier","healer","dockworker",
               "tracker","farmer","carpenter","refuge")
# O mapa de identidades é estável: retratos e nome não mudam de uma visita para outra.
NOGARD_IDENTITIES={
    "npc_h06_0":0,"npc_h06_1":1,"npc_h06_2":2,
    "npc_h07_0":3,"npc_h07_1":4,"npc_h07_2":5,
    "npc_h11_0":6,"npc_h11_1":8,"npc_h11_2":7,
    "npc_h16_0":9,"npc_h16_1":10,"npc_h16_2":11,
    "npc_c13":12,"npc_c21":13,"npc_c22":14,"npc_c26":0,
}
SPECIAL_NOGARDS={"npc_h06_0":0,"npc_h11_2":1,"npc_c27":2,"npc_c29":3}
NOGARD_ROLE_INDEX={"nogard_fisher":0,"nogard_carpenter":1,"nogard_keeper":2,"nogard_sailor":3}

# Paletas de baixa intensidade: preserve as texturas pintadas e não transforme
# a figura toda numa cor chapada. A individualização complementa a anatomia.
TINTS=((255,244,232),(224,240,255),(255,248,226),(244,224,205),
       (206,213,221),(255,238,214),(237,220,206),(225,229,226))

@lru_cache(maxsize=128)
def civilian(identity,role,size,gaze=0,gesture=0,blink=False,breath=0):
    from hashlib import sha256
    import npc_cast
    digest=sha256(identity.encode()).digest()
    person=npc_cast.person(identity)
    nogard=role.startswith("nogard_")
    if nogard:
        if identity in SPECIAL_NOGARDS and load(DIRECTORY,"nogard_special") is not None:
            sheet=load(DIRECTORY,"nogard_special");index=SPECIAL_NOGARDS[identity];columns=2
        elif identity in NOGARD_IDENTITIES:
            sheet=load(DIRECTORY,"nogard_civilians");index=NOGARD_IDENTITIES[identity];columns=4
        elif identity=="npc_c29":
            sheet=load(DIRECTORY,"nogard_civilians");index=12;columns=4
        elif identity=="npc_c27":
            sheet=load(DIRECTORY,"nogard_civilians");index=15;columns=4
        else:
            sheet=load(DIRECTORY,"nogard_roles");index=NOGARD_ROLE_INDEX.get(role,0);columns=4
    else:
        sheet=load(DIRECTORY,"oleake_civilians");columns=4
        if role not in OLEAKE_ROLES:return None
        index=OLEAKE_ROLES.index(role)
        variants=load(DIRECTORY,"oleake_variants")
        if person and variants is not None and role in ("carrier","healer","carpenter","tracker"):
            fur=person.fur
            if role=="carrier":
                variant={"silver grey":0,"grey taupe":0,"warm beige":1,"cream":1,
                         "dark charcoal":2,"tawny brown":3,"chestnut":3}.get(fur)
                row=0
            elif role=="healer":
                variant={"silver grey":0,"grey taupe":0,"russet":1,"dark charcoal":2,
                         "cream":3,"warm beige":3}.get(fur)
                row=1
            elif role=="carpenter":
                variant={"tawny brown":0,"warm beige":0,"silver grey":1,"grey taupe":1,
                         "cream":2,"chestnut":3,"dark charcoal":3}.get(fur)
                row=2
            else:
                variant=(1 if fur in ("silver grey","grey taupe","dark charcoal") else 3) if person.gender=="female" else (
                         2 if fur in ("dark charcoal","chestnut","grey taupe") else 0)
                row=3
            if variant is not None:
                index=row*4+variant;sheet=variants
    source=tile(sheet,index,columns,CIV_CELL)
    if source is None:return None
    w,h=size
    # Proporções naturais: jamais deformar civis para ocupar todo o retângulo.
    target_h=max(1,h-4-breath)
    ratio=min((w-4)/source.get_width(),target_h/source.get_height())
    image=pygame.transform.smoothscale(source,(max(1,round(source.get_width()*ratio)),
                                               max(1,round(source.get_height()*ratio))))
    if person and not nogard:
        tint=TINTS[npc_cast.FURS.index(person.fur)] if person.fur in npc_cast.FURS else TINTS[digest[2]%8]
        image.fill((*tint,255),special_flags=pygame.BLEND_RGBA_MULT)
    if gaze<0:image=pygame.transform.flip(image,True,False)
    # Variações discretas de postura sem variar o chão dos pés.
    if gesture:image=pygame.transform.rotate(image,gesture*.55)
    result=pygame.Surface(size,pygame.SRCALPHA)
    result.blit(image,image.get_rect(midbottom=(w//2+gaze, h-3)))
    return result

def rear_parts(directory,hero):
    if hero not in HEROES:return None,None
    sheet=load(directory,"rear")
    index=HEROES.index(hero)
    return tile(sheet,index,4),tile(sheet,index+4,4)
