"""Ficha de personagem, equipamentos pessoais e baú compartilhado."""
from copy import deepcopy
from functools import lru_cache
import pygame
from constants import GOLD,WHITE,UI_BG,UI_BORDER,CHARACTERS
from inventory import CATALOG,TRADE_GOODS,article_for,base_article,equipment_icon
from assets import make_portrait,get_assets
from item_art import item_symbol
import hero_gear

SLOTS=(("attack_dmg","weapon","Arma (F)"),("hp","armor","Armadura"),("stamina","charm","Amuleto"),("secondary_mult","technique","Habilidade (E)"))
GREEN=(145,207,165);RED=(237,131,125);MUTED=(173,180,189)
BACK=pygame.Rect(26,654,166,40)
FORGE=pygame.Rect(205,654,243,40)
PREV_HERO=pygame.Rect(32,104,34,38);NEXT_HERO=pygame.Rect(417,104,34,38)
EQUIPMENT_TAB=pygame.Rect(482,104,114,37);RESERVE_TAB=pygame.Rect(600,104,99,37);SKILLS_TAB=pygame.Rect(703,104,91,37);CHEST_TAB=pygame.Rect(798,104,102,37)
PREV_PAGE=pygame.Rect(482,603,92,32);NEXT_PAGE=pygame.Rect(808,603,92,32)
ACTION=pygame.Rect(932,598,304,40)
SLOT_RECTS={"primary":pygame.Rect(34,226,127,112),"secondary":pygame.Rect(322,226,127,112),"hp":pygame.Rect(34,350,127,112),"stamina":pygame.Rect(322,350,127,112)}
PAGE_SIZE=8

def active_style(inv,hero,slot):
    return inv.active.get(hero,{}).get(slot,hero_gear.choices(inv,hero,slot)[-1][0])

def options(inv,hero,reserve=False):
    rows=[]
    for slot,stat,basic in (("primary","attack_dmg","weapon"),("secondary","secondary_mult","technique")):
        rows.append((stat,None,base_article(hero,basic)))
        rows += [(stat,k,article_for(hero,k).name) for k in sorted(inv.owned_catalog(hero)) if CATALOG[k].stat==stat]
        rows += [(slot,item,name) for item,name in hero_gear.choices(inv,hero,slot) if item!="base"]
    for stat,basic in (("hp","armor"),("stamina","charm")):
        if stat=="hp":rows.append((stat,None,base_article(hero,basic)))
        elif hero_gear.group_choice(inv,hero,"charm"):rows.append((stat,None,"Sem amuleto"))
        rows += [(stat,k,article_for(hero,k).name) for k in sorted(inv.owned_catalog(hero)) if CATALOG[k].stat==stat]
    rows += [("passive",g.id,g.name) for g in hero_gear.owned(inv,hero) if not g.profile]
    if reserve:return [row for row in rows if row[1] and inv.gear_sale_status(hero,row[1])=="Guardado"]
    return rows

def equip(inv,hero,row):
    slot,item,_=row
    if slot in ("primary","secondary"):return hero_gear.select(inv,hero,slot,item)
    if slot=="passive":
        if not any(g.id==item and not g.profile for g in hero_gear.owned(inv,hero)):return False
        return hero_gear.toggle_passive(inv,hero,hero_gear.BY_ID[item])
    if slot in ("hp","stamina","attack_dmg") and item and equipped(inv,hero,row):item=None
    if not inv.equip_catalog(hero,slot,item):return False
    if slot in ("attack_dmg","secondary_mult"):
        hero_gear.select(inv,hero,"primary" if slot=="attack_dmg" else "secondary","base")
    return True

def equipped(inv,hero,row):
    slot,item,_=row
    if slot in ("primary","secondary"):return active_style(inv,hero,slot)==item
    if slot=="passive":return hero_gear.enabled(inv,hero,hero_gear.BY_ID[item])
    if slot in ("attack_dmg","secondary_mult") and active_style(inv,hero,"primary" if slot=="attack_dmg" else "secondary")!="base":return False
    if slot in ("hp","stamina") and hero_gear.group_choice(inv,hero,"armor" if slot=="hp" else "charm"):return False
    return inv.equipped_for(hero,slot)==item

def row_state(inv,hero,row):
    slot,item,_=row
    if equipped(inv,hero,row):return "Equipado"
    if item and inv.gear_sale_status(hero,item)=="Guardado":return "Guardado • vendável"
    if slot in ("secondary","secondary_mult"):return "Aprendida • não ativa"
    return "Guardado"

def slot_row(inv,hero,slot):
    if slot in ("primary","secondary"):
        style=active_style(inv,hero,slot)
        if style!="base":return (slot,style,dict(hero_gear.choices(inv,hero,slot))[style])
        stat,basic=("attack_dmg","weapon") if slot=="primary" else ("secondary_mult","technique")
    else:
        stat,basic=slot,("armor" if slot=="hp" else "charm")
        gear=hero_gear.group_choice(inv,hero,basic)
        if gear:return "passive",gear.id,gear.name
    item=inv.equipped_for(hero,stat)
    return stat,item,article_for(hero,item).name if item else ("Vazio" if stat=="stamina" else base_article(hero,basic))

def row_category(row):
    slot,item,_=row
    if slot in ("primary","attack_dmg"):return "Arma"
    if slot in ("secondary","secondary_mult"):return "Técnica"
    if slot=="hp":return "Armadura"
    if slot=="stamina":return "Amuleto"
    if item in hero_gear.BY_ID:
        g=hero_gear.BY_ID[item]
        return hero_gear.GROUP_LABELS[hero_gear.group_of(g)]
    return "Acessório"

def row_icon(hero,row,size=32):
    slot,item,_=row
    if slot in ("primary","secondary"):
        style=dict(hero_gear.BY_ID[item].profile).get(slot+"_style") if item and item!="base" else None
        if style in ("bow","staff","sword","fireball"):
            return style_icon(style,size)
    if slot=="passive":return item_symbol("charm",size)
    kind=item or {"attack_dmg":"weapon","primary":"weapon","hp":"armor","stamina":"charm","secondary":"technique","secondary_mult":"technique"}.get(slot,"charm")
    return item_symbol(equipment_icon(hero,kind),size)

@lru_cache(maxsize=32)
def style_icon(style,size):
    from gear_art import draw
    canvas=pygame.Surface((128,128),pygame.SRCALPHA)
    draw(canvas,style,42,42,0,1.5)
    bounds=canvas.get_bounding_rect()
    if not bounds.width:return canvas
    scale=(size-4)/max(bounds.w,bounds.h)
    icon=pygame.Surface((size,size),pygame.SRCALPHA)
    crop=pygame.transform.smoothscale(canvas.subsurface(bounds),(max(1,round(bounds.w*scale)),max(1,round(bounds.h*scale))))
    icon.blit(crop,crop.get_rect(center=(size//2,size//2)))
    return icon

@lru_cache(maxsize=32)
def doll(hero,style):
    manager=get_assets()
    kind,name,facing,state,frame=manager._hero_key(hero,1,"idle" if style=="bow" else "idle_front",0,0)
    if kind=="rig":
        sprite=manager._rig_sprite(name,facing,state,0,weapon_style=style,native_resolution=True)
    else:sprite=manager.hero(hero,1,"idle_front",0,0)
    bounds=sprite.get_bounding_rect()
    if not bounds.width or not bounds.height:return sprite
    crop=sprite.subsurface(bounds);ratio=min(145/bounds.width,276/bounds.height)
    return pygame.transform.smoothscale(crop,(max(1,round(bounds.width*ratio)),max(1,round(bounds.height*ratio))))

@lru_cache(maxsize=4)
def slot_font(owner):return pygame.font.SysFont("georgia",14)

def row_rect(i):return pygame.Rect(482,153+i*54,418,50)

def click_target(pos,index,count):
    for key,rect in (("back",BACK),("forge",FORGE),("prev_hero",PREV_HERO),("next_hero",NEXT_HERO),("equipment",EQUIPMENT_TAB),("reserve",RESERVE_TAB),("chest",CHEST_TAB),("skills",SKILLS_TAB),("prev_page",PREV_PAGE),("next_page",NEXT_PAGE),("equip",ACTION)):
        if rect.collidepoint(pos):return key,None
    for slot,rect in SLOT_RECTS.items():
        if rect.collidepoint(pos):return "slot",slot
    for i in range(PAGE_SIZE):
        if row_rect(i).collidepoint(pos):
            n=index//PAGE_SIZE*PAGE_SIZE+i
            if n<count:return "row",n
    return None,None

def action_label(inv,hero,row):
    if row[0] in ("passive","hp","stamina","attack_dmg") and row[1] and equipped(inv,hero,row):return "Retirar [ENTER]"
    if equipped(inv,hero,row):return "Já equipado"
    return "Equipar [ENTER]"

def display_name(inv,hero,row):
    from crafting import key_for,rank
    n=rank(inv,hero,key_for(row))
    return row[2]+(f" +{n}" if n else "")

def skills_rows(inv,c,hero):
    from crafting import CLASS_SECRETS,discovered,ULTIMATE_COST,ULTIMATE_CD
    from party import SUPPORT
    stats=inv.stats(hero,c.progress.stats(hero))
    modern=getattr(c,"control_scheme","modern")=="modern"
    defense="E" if modern else "Mouse dir."
    secondary="Mouse dir." if modern else "E"
    rows=[
        ("Ataque primário",slot_row(inv,hero,"primary")[2],"F / Mouse esq.","Ativo"),
        ("Ataque secundário",stats.get("secondary_name",slot_row(inv,hero,"secondary")[2]),f"{secondary} • {stats['secondary_cost']:g} stamina • {stats['secondary_cd']:g}s","Ativo"),
        ("Guarda frontal","Guarda com escudo" if hero=="forty" else "Guarda",f"{defense} / Shift" if hero=="forty" else "Shift","Ativo"),
        ("Esquiva","Deslocamento defensivo",f"Q • {stats['dodge_cost']:g} stamina","Ativo"),
    ]
    available=discovered(inv,hero,0)
    rows.append(("Passiva de classe",CLASS_SECRETS[hero][0][2] if available else "Ainda não descoberta","Efeito automático" if available else "Explore a jornada","Ativa" if available else "Não descoberta"))
    ultimate=discovered(inv,hero,1)
    rows.append(("Ultimate",CLASS_SECRETS[hero][1][2] if ultimate else "Ainda não descoberta",f"X • {ULTIMATE_COST[hero]} stamina • {ULTIMATE_CD[hero]:g}s" if ultimate else "Explore a jornada","Ativa" if ultimate else "Não descoberta"))
    spec=SUPPORT[hero]
    rows.append(("Apoio ao grupo",spec.name,f"{spec.cost} stamina • {spec.cooldown:g}s • quando na reserva","Ativo"))
    return rows

def draw(screen,c,hero,index,head,small,chest=False,notice="",skills=False,reserve=False):
    inv=c.inventory;rows=options(inv,hero,reserve);index=max(0,min(index,len(rows)-1));selected=rows[index] if rows else None
    screen.fill((20,26,34))
    def t(value,x,y,font=small,color=WHITE,width=None):
        value=str(value)
        if width:
            while font.size(value)[0]>width and len(value)>4:value=value[:-4]+"..."
        screen.blit(font.render(value,True,color),(x,y))
    def panel(rect):
        pygame.draw.rect(screen,UI_BG,rect,border_radius=9);pygame.draw.rect(screen,UI_BORDER,rect,1,border_radius=9)
    def button(rect,label,active=False):
        pygame.draw.rect(screen,(48,66,67) if active else (38,44,52),rect,border_radius=6)
        pygame.draw.rect(screen,GOLD if active else UI_BORDER,rect,1,border_radius=6)
        img=small.render(label,True,GOLD if active else WHITE);screen.blit(img,img.get_rect(center=rect.center))
    def wrap(value,x,y,width,color=WHITE,font=small):
        line=""
        for word in value.split():
            trial=(line+" "+word).strip()
            if font.size(trial)[0]>width and line:t(line,x,y,font,color);y+=font.get_linesize()+2;line=word
            else:line=trial
        if line:t(line,x,y,font,color,width);y+=font.get_linesize()+2
        return y

    t("Inventário e ficha de personagem",28,24,head,GOLD)
    t("A/D: herói  |  W/S: item  |  ENTER: equipar/retirar  |  R: reserva  |  TAB: baú  |  T: técnicas  |  J: diário  |  I/ESC: voltar",28,54)
    panel((24,90,436,552));panel((470,90,442,552));panel((922,90,326,552))
    button(PREV_HERO,"<");button(NEXT_HERO,">")
    portrait=make_portrait(hero,58);screen.blit(portrait,(80,101))
    t(CHARACTERS[hero]["name"],148,105,head,GOLD,260);t(f"Nível {c.progress.level(hero)} • {CHARACTERS[hero]['role']}",148,136,width=260)
    from progression import attributes,ATTRIBUTE_LABELS,ATTRIBUTE_NAMES,BUILD,next_gains
    level=c.progress.level(hero)
    t("Equipado",34,180,head,GOLD)
    values=attributes(hero,level)
    t("  •  ".join(f"{k} {v}" for k,v in zip(ATTRIBUTE_LABELS,values.values())),34,207,color=MUTED,width=410)
    style=inv.loadout(hero).get("primary_style",CHARACTERS[hero].get("primary_style"))
    sprite=doll(hero,style)
    pygame.draw.ellipse(screen,(39,44,48),(171,434,141,26))
    screen.blit(sprite,sprite.get_rect(midbottom=(242,446)))
    labels={"primary":"Arma (F)","secondary":"Sec. (Dir.)" if getattr(c,"control_scheme","modern")=="modern" else "Sec. (E)","hp":"Armadura","stamina":"Amuleto"}
    for slot,rect in SLOT_RECTS.items():
        row=slot_row(inv,hero,slot);panel(rect)
        t(labels[slot],rect.x+8,rect.y+7,color=GOLD,width=rect.w-16)
        if row[1] is not None or slot!="stamina":screen.blit(row_icon(hero,row,39),(rect.centerx-19,rect.y+28))
        else:pygame.draw.rect(screen,(62,66,72),(rect.centerx-18,rect.y+29,36,36),1,border_radius=5)
        wrap(display_name(inv,hero,row),rect.x+8,rect.y+69,rect.w-16,font=slot_font(small))
    passives=[g for g in hero_gear.owned(inv,hero) if not g.profile and hero_gear.enabled(inv,hero,g) and hero_gear.group_of(g) not in ("armor","charm")]
    t("Acessórios equipados",34,480,color=GOLD)
    for i,g in enumerate(passives[:8]):
        x=34+(i%2)*205;y=503+(i//2)*21
        screen.blit(item_symbol("charm",18),(x,y));t(hero_gear.GROUP_LABELS[hero_gear.group_of(g)]+": "+g.name,x+22,y,width=179)
    if not passives:t("Nenhum acessório",34,508,color=MUTED)
    gains=next_gains(hero,level)
    if gains:
        xp,target=c.progress.bar(hero)
        t(f"Próximo nível: {target-xp} XP  •  Dano por {ATTRIBUTE_LABELS[ATTRIBUTE_NAMES.index(BUILD[hero][2])]}",34,589,color=GOLD,width=410)
        t(f"Vida +{gains['hp']:g}  •  Ataque +{gains['attack_dmg']:g}  •  Stamina +{gains['stamina']:g}",34,611,color=MUTED,width=410)
    else:t("Nível máximo",34,602,color=GOLD,width=410)

    button(EQUIPMENT_TAB,"Equipamento",not chest and not skills and not reserve);button(RESERVE_TAB,"Reserva",reserve);button(SKILLS_TAB,"Técnicas",skills);button(CHEST_TAB,"Baú geral",chest)
    if skills:
        for i,(category,name,command,state) in enumerate(skills_rows(inv,c,hero)):
            y=151+i*66
            rect=pygame.Rect(482,y,418,62);panel(rect)
            t(category,rect.x+10,y+4,color=GOLD,width=210)
            t(state,rect.x+255,y+4,color=GREEN if state.startswith("Ativ") else MUTED,width=150)
            t(name,rect.x+10,y+23,width=398)
            t(command,rect.x+10,y+43,color=MUTED,width=398)
        t("Técnicas aprendidas não são mercadoria.",484,622,color=MUTED,width=415)
    elif chest:
        goods=[("coin","Moedas",inv.coins),("lore","Relatos",inv.scrolls),("bandage","Kits de curativos",inv.supplies["bandage"]),("tonic","Tônicos de viagem",inv.supplies["tonic"]),*((k,v.name,inv.goods[k]) for k,v in TRADE_GOODS.items())]
        for i,(kind,name,n) in enumerate(goods):
            x=482+(i%2)*211;y=160+(i//2)*83
            rect=pygame.Rect(x,y,205,75);panel(rect)
            screen.blit(item_symbol(kind,32),(x+8,y+10));wrap(name,x+48,y+6,150);t(f"x {n}",x+48,y+48,head,GOLD)
        count=sum(1 for h in c.story.party for row in options(inv,h) if row[1] and inv.gear_sale_status(h,row[1])=="Guardado")
        t(f"{count} peças guardadas à venda nos entrepostos.",484,610,color=MUTED,width=415)
    else:
        if not rows:t("Nenhuma peça guardada para este herói.",490,171,color=MUTED,width=400)
        start=index//PAGE_SIZE*PAGE_SIZE
        for j,row in enumerate(rows[start:start+PAGE_SIZE]):
            rect=row_rect(j);state=row_state(inv,hero,row)
            if start+j==index:pygame.draw.rect(screen,(48,65,70),rect,border_radius=6);pygame.draw.rect(screen,GOLD,rect,1,border_radius=6)
            screen.blit(row_icon(hero,row,32),(rect.x+8,rect.y+9))
            t(display_name(inv,hero,row),rect.x+49,rect.y+6,color=GOLD if start+j==index else WHITE,width=rect.w-58)
            t(row_category(row)+" • "+state,rect.x+49,rect.y+28,color=MUTED if state.startswith("Guardado") else GREEN,width=rect.w-58)
        button(PREV_PAGE,"<");button(NEXT_PAGE,">")
        count=len(options(inv,hero,True))
        t(f"{index+1 if rows else 0}/{len(rows)} • {count} na reserva",583,610,color=GOLD,width=216)

    t("Atributos" if chest or skills or selected is None else "Comparação",936,109,head,GOLD)
    stats=inv.stats(hero,c.progress.stats(hero))
    if chest or skills or selected is None:
        future=stats;t("Equipamento atual",936,153,color=MUTED)
    else:
        wrap(display_name(inv,hero,selected),936,147,298,GOLD)
        trial=deepcopy(inv);equip(trial,hero,selected);future=trial.stats(hero,c.progress.stats(hero))
        detail=hero_gear.BY_ID[selected[1]].detail if selected[1] in hero_gear.BY_ID else ""
        if detail:t(detail,936,178,color=MUTED,width=298)
        t("Atual > depois",936,198,color=MUTED)
    attrs=(("hp","Vida"),("attack_dmg","Ataque"),("stamina","Stamina"),("defense","Defesa"),("speed","Velocidade"),("regen","Regeneração"),("attack_range","Alcance"),("attack_cd","Recarga"),("secondary_mult","Especial"),("secondary_cost","Custo sec."),("guard_cost","Custo guarda"),("dodge_cost","Custo esquiva"))
    lower={"attack_cd","secondary_cost","guard_cost","dodge_cost"}
    for i,(attr,label) in enumerate(attrs):
        a,b=stats.get(attr,0),future.get(attr,0);y=222+i*29
        improved=(b<a if attr in lower else b>a)
        t(label,936,y);t(f"{a:.2f}" if chest or skills or selected is None else f"{a:.2f} > {b:.2f}",1091,y,color=(GREEN if improved else RED) if abs(a-b)>1e-7 else WHITE)
    if not chest and not skills and selected:button(ACTION,action_label(inv,hero,selected),not equipped(inv,hero,selected) or selected[0] in ("passive","hp","stamina","attack_dmg"))
    if not chest and not skills and selected and selected[1]:
        status=inv.gear_sale_status(hero,selected[1])
        price=inv.gear_sale_price(hero,selected[1])
        label=f"Reserva: venda por {price} moedas" if status=="Guardado" else f"Em uso: venda remove bônus ({price})" if status=="Equipado" else "Não negociável"
        t(label,936,575,color=MUTED,width=300)
    button(BACK,"I/ESC • Voltar")
    button(FORGE,"K • Oficina")
    t(notice or f"{inv.coins} moedas | {inv.supplies['bandage']} curativos | {inv.supplies['tonic']} tônicos",480,666,color=GOLD)
