"""Oficina compartilhada: seleção direta, ingredientes e custo antes de confirmar."""
import pygame
from constants import GOLD,WHITE,UI_BG,UI_BORDER,CHARACTERS
from inventory import CATALOG,TRADE_GOODS
from item_art import item_symbol
from equipment_view import options,row_icon
from crafting import (MAX_RANK, key_for,rank,upgrade_cost,supply_upgrade_cost,
                      improvement,can_pay,upgrade,cook,upgrade_supply,SUPPLY_RECIPES,
                      CLASS_SECRETS,discovered)
PAGE=9
BACK=pygame.Rect(32,651,210,40)
PREV=pygame.Rect(32,122,42,40)
NEXT=pygame.Rect(618,122,42,40)
CONFIRM=pygame.Rect(740,572,490,46)
PREV_PAGE=pygame.Rect(32,613,110,30)
NEXT_PAGE=pygame.Rect(550,613,110,30)

def rows(inv,hero):
    return [("craft",k,CATALOG[k].name) for k in SUPPLY_RECIPES]+[("recipe",k,"Receita: "+CATALOG[k].name) for k in SUPPLY_RECIPES]+[("gear",key_for(r),r[2]) for r in options(inv,hero) if key_for(r)]

def details(inv,hero,row):
    kind,key,name=row
    if kind=="craft":return None,SUPPLY_RECIPES[key],"Cria 1 unidade para o baú compartilhado."
    n=inv.supply_levels[key] if kind=="recipe" else rank(inv,hero,key)
    labels={"hp":"Vida","stamina":"Stamina","attack_dmg":"Ataque","secondary_mult":"Multiplicador secundário","speed":"Velocidade","defense":"Defesa","guard_bonus":"Bônus de guarda","guard_cost":"Custo de guarda","secondary_cost":"Custo secundário","dodge_cost":"Custo de esquiva"}
    desc="Cada nível aumenta a recuperação em 5 pontos." if kind=="recipe" else " • ".join(f"{labels.get(k,k)}: {v:+g}" for k,v in improvement(key).items())+" por nível"
    if key=="t_blade":desc+=". No +3, a espada pode aparar projéteis."
    return n,None if n>=MAX_RANK else (supply_upgrade_cost(n) if kind=="recipe" else upgrade_cost(n)),desc

def perform(c,hero,row):
    kind,key,_=row;inv=c.inventory
    if kind=="craft":return cook(inv,key)
    if kind=="recipe":return upgrade_supply(inv,key)
    return upgrade(inv,hero,key,c.story.party)

def row_rect(i):return pygame.Rect(32,174+i*47,628,43)

def click(pos,index,count):
    for name,rect in (("back",BACK),("prev",PREV),("next",NEXT),("confirm",CONFIRM),("prev_page",PREV_PAGE),("next_page",NEXT_PAGE)):
        if rect.collidepoint(pos):return name,None
    for i in range(PAGE):
        if row_rect(i).collidepoint(pos):
            n=index//PAGE*PAGE+i
            if n<count:return "row",n
    return None,None

def draw(screen,c,hero,index,message,head,small):
    inv=c.inventory;items=rows(inv,hero);index%=len(items);item=items[index]
    screen.fill((20,26,34))
    def text(value,x,y,color=WHITE,font=small):
        screen.blit(font.render(str(value),True,color),(x,y))
    def panel(rect,active=False):
        pygame.draw.rect(screen,(46,65,69) if active else UI_BG,rect,border_radius=7)
        pygame.draw.rect(screen,GOLD if active else UI_BORDER,rect,1,border_radius=7)
    def button(rect,label,active=False):
        panel(rect,active);img=small.render(label,True,GOLD if active else WHITE);screen.blit(img,img.get_rect(center=rect.center))
    def wrap(value,x,y,w,color=WHITE):
        line=""
        for word in value.split():
            trial=(line+" "+word).strip()
            if line and small.size(trial)[0]>w:text(line,x,y,color);y+=small.get_linesize()+3;line=word
            else:line=trial
        if line:text(line,x,y,color);y+=small.get_linesize()+3
        return y
    text("Oficina do grupo",32,23,GOLD,head)
    text("A/D: herói • W/S: escolher • ENTER: preparar/aprimorar • K/ESC: voltar",32,54)
    text(f"{inv.coins} moedas",1005,23,GOLD,head)
    button(PREV,"<");button(NEXT,">")
    text(CHARACTERS[hero]["name"],92,133,GOLD,head)
    panel((700,122,548,518))
    start=index//PAGE*PAGE
    for j,r in enumerate(items[start:start+PAGE]):
        rect=row_rect(j);panel(rect,start+j==index)
        n,_,_=details(inv,hero,r)
        label=("Preparar " if r[0]=="craft" else "")+r[2]+(f"  +{n}" if n is not None else "")
        text(label,rect.x+12,rect.y+10,GOLD if start+j==index else WHITE)
    button(PREV_PAGE,"< Página");button(NEXT_PAGE,"Página >");text(f"{index+1}/{len(items)}",300,619,GOLD)
    n,cost,desc=details(inv,hero,item)
    y=wrap(item[2],722,142,506,GOLD)
    if n is not None:text(f"Nível atual: +{n} / +{MAX_RANK}",722,y+6,GOLD);y+=34
    y=wrap(desc,722,y+8,506)
    if cost:
        coins,goods=cost
        text(f"Moedas: {coins} / {inv.coins}",722,y+14,(145,207,165) if inv.coins>=coins else (237,131,125));y+=34
        for k,amount in goods.items():
            screen.blit(item_symbol(k,28),(722,y))
            text(f"{TRADE_GOODS[k].name}: {amount} / {inv.goods[k]}",758,y+5,(145,207,165) if inv.goods[k]>=amount else (237,131,125));y+=29
        button(CONFIRM,"Confirmar [ENTER]" if can_pay(inv,cost) else "Recursos insuficientes",can_pay(inv,cost))
    else:button(CONFIRM,"Nível máximo")
    text("Técnicas pessoais",722,427,GOLD,head)
    for index0,(_,_,name) in enumerate(CLASS_SECRETS[hero]):
        known=discovered(inv,hero,index0)
        text((name+(" [X]" if index0 else "")) if known else ("Técnica por descobrir" if index0==0 else "Ultimate por descobrir"),722,459+index0*27,(145,207,165) if known else (173,180,189))
    if message:wrap(message,722,523,506,GOLD)
    button(BACK,"K/ESC • Inventário")
