"""Oficina: receitas, aprimoramentos individuais e técnicas de exploração.
Sem dependência gráfica; transações são validadas antes de consumir recursos.
"""
from dataclasses import dataclass

MAX_RANK=3
SUPPLY_RECIPES={"bandage":(12,{"herbs":2}),"tonic":(20,{"herbs":1,"amber":1})}
SUPPLY_LIMIT={"bandage":7,"tonic":5}
SUPPLY_SURPLUS={"bandage":"herbs","tonic":"amber"}
CLASS_SECRETS={
 "happidoh":((2,"scout_canopy","Salto triplo"),(12,"scout_wind","Rajada dos ventos")),
 "forty":((4,"shield_vault","Guarda treinada"),(14,"shield_gate","Bastião da vigília")),
 "form":((5,"dart_archive","Concentração arcana"),(15,"dart_lock","Tempestade arcana")),
}
CLASS_SECRETS.update(neria=((8,"neria_skill","Vigor das tocas"),(16,"neria_ultimate","Círculo dos abrigos")),
                     liana=((18,"liana_skill","Precisão da ranger"),(24,"liana_ultimate","Chuva de Thaelorien")))
ULTIMATE_COST={"happidoh":55,"forty":50,"form":60,"neria":48,"liana":60}
ULTIMATE_CD={"happidoh":32.,"forty":34.,"form":38.,"neria":30.,"liana":35.}

def discovered(inv,hero,index):
    stage,secret,_=CLASS_SECRETS[hero][index]
    return inv.claimed(stage,"chest:"+secret)

def unlocked_bonuses(inv,hero):
    if not discovered(inv,hero,0):return {}
    return {"happidoh":{"max_jumps":1},"forty":{"guard_cost":-2},"form":{"secondary_cost":-3},"neria":{"regen":4},"liana":{"attack_cd":-.025}}[hero]

def key_for(row):
    slot,item,_=row
    if item is None and slot=="stamina":return None
    return item or "base:"+slot

def owned_keys(inv,hero):
    from hero_gear import owned
    return {"base:attack_dmg","base:secondary_mult","base:hp"} | inv.owned_catalog(hero) | {g.id for g in owned(inv,hero)}

def upgrade_cost(rank):
    # O custo aumenta por nível; a relíquia só é necessária no último.
    return ((90,{"ore":2}), (210,{"ore":3,"amber":1}), (390,{"ore":4,"amber":2,"relic":1}))[rank]

def supply_upgrade_cost(rank):
    return ((85,{"herbs":3,"amber":1}),(180,{"herbs":5,"amber":2}),(320,{"herbs":6,"amber":3,"relic":1}))[rank]

def can_pay(inv,cost):
    coins,goods=cost
    return inv.coins>=coins and all(inv.goods[k]>=n for k,n in goods.items())

def pay(inv,cost):
    if not can_pay(inv,cost):return False
    coins,goods=cost
    inv.coins-=coins
    for k,n in goods.items():inv.goods[k]-=n
    return True

def rank(inv,hero,key):
    return inv.upgrades[hero].get(key,0)

def upgrade(inv,hero,key,party):
    if hero not in party or hero not in inv.upgrades or key not in owned_keys(inv,hero):return False,"Equipamento indisponível."
    n=rank(inv,hero,key)
    if n>=MAX_RANK:return False,"Aprimoramento máximo."
    if not pay(inv,upgrade_cost(n)):return False,"Faltam moedas ou materiais."
    inv.upgrades[hero][key]=n+1
    return True,f"Aprimorado para +{n+1}!"

def cook(inv,kind):
    if kind not in SUPPLY_RECIPES:return False,"Receita desconhecida."
    if not pay(inv,SUPPLY_RECIPES[kind]):return False,"Faltam moedas ou materiais."
    inv.supplies[kind]+=1
    return True,"Provisão preparada!"

def upgrade_supply(inv,kind):
    if kind not in SUPPLY_RECIPES:return False,"Receita desconhecida."
    n=inv.supply_levels.get(kind,0)
    if n>=MAX_RANK:return False,"Receita no nível máximo."
    if not pay(inv,supply_upgrade_cost(n)):return False,"Faltam moedas ou materiais."
    inv.supply_levels[kind]=n+1
    return True,f"Receita aprimorada para +{n+1}!"

def active_keys(inv,hero):
    from hero_gear import choices,owned,enabled,catalog_active,group_choice
    keys={k for k in inv.equipment[hero] if catalog_active(inv,hero,k)}
    for slot,stat in (("primary","attack_dmg"),("secondary","secondary_mult")):
        chosen=inv.active.get(hero,{}).get(slot,choices(inv,hero,slot)[-1][0])
        if chosen=="base" and not inv.equipped_for(hero,stat):keys.add("base:"+stat)
    if not inv.equipped_for(hero,"hp") and not group_choice(inv,hero,"armor"):keys.add("base:hp")
    keys.update(g.id for g in owned(inv,hero) if enabled(inv,hero,g))
    return keys

def improvement(key):
    from inventory import CATALOG
    from hero_gear import BY_ID
    stat=key.split(":")[-1] if key.startswith("base:") else CATALOG[key].stat if key in CATALOG else None
    if stat:return {stat:{"attack_dmg":2,"hp":5,"stamina":4,"secondary_mult":.07}[stat]}
    gear=BY_ID[key]
    if any(k=="primary_style" for k,_ in gear.profile):return {"attack_dmg":2}
    if any(k=="secondary_style" for k,_ in gear.profile):return {"secondary_mult":.07}
    # Cada acessório aprimora seu atributo característico, sem acumular
    # reduções de recarga/custo capazes de produzir valores negativos.
    stat=gear.bonuses[0][0]
    return {stat:{"hp":5,"stamina":4,"speed":.07,"attack_dmg":2,"defense":.012,"guard_bonus":.015,"guard_cost":-1,"secondary_cost":-1,"dodge_cost":-1,"secondary_mult":.05,"regen":1,"attack_range":3,"attack_cd":-.005}.get(stat,0)}

def bonuses(inv,hero):
    out=unlocked_bonuses(inv,hero)
    if not inv.upgrades[hero]:return out
    for k in active_keys(inv,hero):
        n=rank(inv,hero,k)
        if not n:continue
        for stat,delta in improvement(k).items():out[stat]=out.get(stat,0)+delta*n
    return out

def maximum_sword(inv,hero):
    from hero_gear import choices
    return hero=="forty" and rank(inv,hero,"t_blade")==MAX_RANK and inv.active.get(hero,{}).get("primary",choices(inv,hero,"primary")[-1][0])=="t_blade"
