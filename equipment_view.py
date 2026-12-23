"""Inventário único: equipamento adquirido, seleção e comparação sem compras."""
from copy import deepcopy
import pygame
from constants import GOLD,WHITE,UI_BG,UI_BORDER,CHARACTERS
from inventory import CATALOG,TRADE_GOODS,article_for,base_article
from assets import make_portrait
import hero_gear

SLOTS=(("attack_dmg","weapon","Arma base"),("hp","armor","Armadura"),("stamina","charm","Amuleto"),("secondary_mult","technique","Técnica base"))
def options(inv,hero):
    rows=[]
    for slot in ("primary","secondary"):
        for item,name in hero_gear.choices(inv,hero,slot):rows.append((slot,item,name))
    for stat,basic,label in SLOTS:
        rows.append((stat,None,base_article(hero,basic)))
        rows += [(stat,k,article_for(hero,k).name) for k in sorted(inv.owned_catalog(hero)) if CATALOG[k].stat==stat]
    rows += [("passive",g.id,g.name) for g in hero_gear.owned(inv,hero) if not g.profile]
    return rows

def equip(inv,hero,row):
    slot,item,_=row
    if slot in ("primary","secondary"):return hero_gear.select(inv,hero,slot,item)
    if slot=="passive":
        if not any(g.id==item and not g.profile for g in hero_gear.owned(inv,hero)):return False
        if item in inv.disabled_gear[hero]:inv.disabled_gear[hero].remove(item)
        else:inv.disabled_gear[hero].add(item)
        return True
    return inv.equip_catalog(hero,slot,item)

def equipped(inv,hero,row):
    slot,item,_=row
    if slot in ("primary","secondary"):return inv.active.get(hero,{}).get(slot,hero_gear.choices(inv,hero,slot)[-1][0])==item
    if slot=="passive":return item not in inv.disabled_gear[hero]
    return inv.equipped_for(hero,slot)==item

def draw(screen,c,hero,index,head,small):
    inv=c.inventory;rows=options(inv,hero);index=min(index,len(rows)-1);selected=rows[index]
    screen.fill((20,26,34))
    def t(value,x,y,font=small,color=WHITE):
        screen.blit(font.render(str(value),True,color),(x,y))
    def panel(rect):
        pygame.draw.rect(screen,UI_BG,rect,border_radius=9);pygame.draw.rect(screen,UI_BORDER,rect,1,border_radius=9)
    t("Inventário do grupo • "+CHARACTERS[hero]["name"],34,22,head,GOLD)
    t("A/D: herói   W/S: item   ENTER: equipar/retirar   J: documentos   I/ESC: voltar",34,55)
    panel((30,90,345,575));panel((387,90,460,575));panel((859,90,390,575))
    screen.blit(make_portrait(hero,106),(47,108));t(CHARACTERS[hero]["name"],170,116,head,GOLD)
    t(f"Nível {c.progress.level(hero)}",170,147)
    stats=inv.stats(hero,c.progress.stats(hero))
    for i,(slot,_,label) in enumerate(SLOTS):
        k=inv.equipped_for(hero,slot)
        t(label+':',45,226+i*29,color=GOLD)
        t(article_for(hero,k).name if k else "Inicial / nenhum",145,226+i*29)
    t("Bolsa compartilhada",45,357,head,GOLD)
    t(f"{inv.coins} moedas  •  {inv.scrolls} relatos",45,393)
    t(f"{inv.supplies['bandage']} curativos • {inv.supplies['tonic']} tônicos",45,421)
    for i,(kind,item) in enumerate(TRADE_GOODS.items()):t(f"{item.name}: {inv.goods[kind]}",45,451+i*28)
    t("Equipamentos adquiridos",403,109,head,GOLD)
    labels={"primary":"F","secondary":"E","attack_dmg":"Arma","hp":"Armadura","stamina":"Amuleto","secondary_mult":"Técnica","passive":"Acessório"}
    start=index//11*11
    for j,row in enumerate(rows[start:start+11]):
        slot,item,name=row;active=equipped(inv,hero,row);y=146+j*43
        rect=pygame.Rect(398,y,438,39)
        if start+j==index:pygame.draw.rect(screen,(54,69,75),rect,border_radius=5)
        t(f"{labels[slot]} • {name}",406,y+4,color=GOLD if start+j==index else WHITE)
        t("Equipado" if active else "Guardado",406,y+21,color=(145,207,165) if active else (165,175,180))
    t(f"{index+1}/{len(rows)}",404,631,color=GOLD)
    t("Comparação",875,109,head,GOLD)
    t(selected[2],875,151,color=GOLD)
    t("Atual → após selecionar",875,182)
    trial=deepcopy(inv);equip(trial,hero,selected)
    future=trial.stats(hero,c.progress.stats(hero))
    attrs=(("hp","Vida"),("attack_dmg","Ataque"),("stamina","Stamina"),("defense","Defesa"),("speed","Velocidade"),("regen","Regeneração"),("attack_range","Alcance"),("attack_cd","Recarga"),("secondary_mult","Especial"),("secondary_cost","Custo E"),("guard_cost","Custo guarda"),("dodge_cost","Custo esquiva"))
    for i,(attr,label) in enumerate(attrs):
        a,b=stats.get(attr,0),future.get(attr,0)
        y=218+i*30
        t(label,875,y)
        t(f"{a:.2f} → {b:.2f}",1046,y,color=GOLD if a!=b else WHITE)
    t("ENTER confirma • sem custo",875,620,color=GOLD)
