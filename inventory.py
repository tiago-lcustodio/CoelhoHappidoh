"""Economia e equipamento partilhado/individual, sem dependência do Pygame."""
from dataclasses import dataclass
from constants import CHARACTERS


@dataclass(frozen=True)
class Article:
    name: str
    detail: str
    price: int
    stat: str = ""
    bonus: int | float = 0


CATALOG = {
    "bandage": Article("Kit de curativos", "Restaura até 45 HP • tecla 1", 18),
    "tonic": Article("Tônico de viagem", "Restaura até 50 stamina • tecla 2", 14),
    "weapon": Article("Aprimoramento de arma", "+3 ataque", 85, "attack_dmg", 3),
    "armor": Article("Colete reforçado", "+12 vida máxima", 75, "hp", 12),
    "charm": Article("Amuleto de vigor", "+10 stamina máxima", 65, "stamina", 10),
    "armor_coastal": Article("Couraça dos ancoradouros", "+24 vida máxima", 142, "hp", 24),
    "charm_deep": Article("Amuleto meridional", "+20 stamina máxima", 135, "stamina", 20),
    "weapon_fine": Article("Arma dos estaleiros", "+6 ataque", 150, "attack_dmg", 6),
    "weapon_personal": Article("Arma de confiança", "+4 ataque", 0, "attack_dmg", 4),
    "weapon_master": Article("Arma magistral", "+9 ataque", 245, "attack_dmg", 9),
    "technique": Article("Técnica aprimorada", "Especial E: +0,20 no multiplicador", 0, "secondary_mult", .20),

}
# Os IDs antigos representam faixas de equipamento, não um tipo único de arma.
WEAPON_NAMES={
    "happidoh":("Adaga do batedor","Adaga reforçada","Adaga de confiança","Adaga dos estaleiros","Adaga magistral"),
    "forty":("Escudo de viagem","Escudo reforçado","Escudo das tocas","Escudo dos estaleiros","Escudo magistral"),
    "form":("Dardos de viagem","Dardos equilibrados","Dardos de confiança","Dardos dos estaleiros","Dardos magistrais"),
}
ARMOR_NAMES={
    "happidoh":("Traje leve","Gibão reforçado","Gibão costeiro"),
    "forty":("Colete de defesa","Brunea reforçada","Couraça costeira"),
    "form":("Casaco de viagem","Casaco reforçado","Casaco costeiro"),
}
TECHNIQUE_NAMES={"happidoh":"Corte de Aurenval","forty":"Investida precisa","form":"Dardo de precisão"}

WEAPON_NAMES.update(neria=("Bastão de viagem","Bastão reforçado","Bastão dos abrigos","Bastão costeiro","Bastão magistral"),
    liana=("Arco de Thaelorien","Arco calibrado","Arco de confiança","Arco dos ventos","Arco magistral"))
ARMOR_NAMES.update(neria=("Manto das trilhas","Manto reforçado","Manto costeiro"),
    liana=("Traje de ranger","Gibão de ranger","Gibão das travessias"))
TECHNIQUE_NAMES.update(neria="Varredura das raízes",liana="Leque perfeito")

def article_for(hero,kind):
    item=CATALOG[kind]
    wkeys=("weapon","weapon_personal","weapon_fine","weapon_master")
    if kind in wkeys:name=WEAPON_NAMES[hero][wkeys.index(kind)+1]
    elif kind in ("armor","armor_coastal"):name=ARMOR_NAMES[hero][("armor","armor_coastal").index(kind)+1]
    elif kind=="technique":name=TECHNIQUE_NAMES[hero]
    else:return item
    return Article(name,item.detail,item.price,item.stat,item.bonus)

def base_article(hero,basic):
    if basic=="weapon":return WEAPON_NAMES[hero][0]
    if basic=="armor":return ARMOR_NAMES[hero][0]
    if basic=="charm":return "Sem amuleto"
    return CHARACTERS[hero]["secondary_name"]

def equipment_icon(hero,kind):
    if kind.startswith("weapon"):
        return {"happidoh":"weapon","forty":"shield","form":"dart","liana":"weapon","neria":"weapon"}[hero]
    return kind

CONSUMABLES = {"bandage": ("hp", 45), "tonic": ("stamina", 50)}
EQUIPMENT = tuple(k for k, item in CATALOG.items() if item.stat)
REPORT_PRICE = 12
# Relatos comuns, ordens militares e mercadorias têm compradores explícitos.
TRADE_GOODS = {
    "dispatch": Article("Ordem militar", "Documento de Nogard • venda", 24),
    "amber": Article("Âmbar de Aurenval", "Mercadoria de coleta • venda", 20),
    "relic": Article("Relíquia antiga", "Objeto de valor • venda", 30),
    "herbs": Article("Ervas medicinais", "Coleta • venda", 10),
    "ore": Article("Minério polido", "Material de artesanato • venda", 16),
}
RESOURCE_NAMES = {"coin":"moedas","scroll":"relato","bandage":"kit","tonic":"tônico",
                  "dispatch":"ordem militar","amber":"âmbar","relic":"relíquia",
                  "key":"chave do abrigo","chart":"croqui","keepsake":"objeto da missão pessoal",
                  "herbs":"ervas","ore":"minério","lore":"pergaminho de lore","map":"mapa de exploração","artifact":"artefato singular"}
PERSISTENT_PICKUPS = ("coin", *CONSUMABLES, *TRADE_GOODS, "key", "chart", "keepsake", "lore", "map", "artifact")
CLEAR_COINS = 35
POUCH_COINS = 7


ARMOR_TRAITS={
    "happidoh":{"armor":{"defense":.025,"speed":-.10},"armor_coastal":{"defense":.055,"speed":-.30}},
    "forty":{"armor":{"defense":.045,"speed":-.12},"armor_coastal":{"defense":.075,"speed":-.30}},
    "form":{"armor":{"secondary_cost":-2,"defense":.015},"armor_coastal":{"defense":.045,"speed":-.18}},
    "neria":{"armor":{"regen":2,"speed":.07},"armor_coastal":{"defense":.05,"speed":-.20}},
    "liana":{"armor":{"speed":.10,"dodge_cost":-1},"armor_coastal":{"defense":.05,"speed":-.25}},
}

class Inventory:
    def __init__(self):
        self.coins = 20
        self.scrolls = 0
        self.supplies = {"bandage": 1, "tonic": 0}
        self.goods = dict.fromkeys(TRADE_GOODS, 0)
        self.equipment = {hero: set() for hero in CHARACTERS}
        self._claimed = set()
        self.active = {}
        self.acquired = {hero: set() for hero in CHARACTERS}
        self.disabled_gear = {hero: set() for hero in CHARACTERS}
        self.upgrades = {hero: {} for hero in CHARACTERS}
        self.supply_levels = {k:0 for k in CONSUMABLES}
        # Achados únicos revendidos mantêm o evento de descoberta e o nível de forja.
        self.sold_gear = {hero: {} for hero in CHARACTERS}

    def claimed(self, stage, event):
        return (stage, event) in self._claimed

    def collect(self, stage, event, kind, amount=1):
        if event is None or self.claimed(stage, event) or amount <= 0:
            return 0
        if kind == "coin":
            self.coins += amount
        elif kind == "scroll":
            self.scrolls += amount
        elif kind in CONSUMABLES:
            self.supplies[kind] += amount
        elif kind in TRADE_GOODS:
            self.goods[kind] += amount
        elif kind in ("key", "chart", "keepsake", "lore", "map", "artifact"):
            # As próprias reivindicações identificam a região e persistem no save.
            pass
        else:
            raise ValueError("Recompensa desconhecida")
        self._claimed.add((stage, event))
        if kind in ("map","chart") and not event.endswith(":"+kind):
            self._claimed.add((stage,event+":"+kind))
        return amount

    def buy(self, kind, hero, party, price=None):
        item = CATALOG.get(kind)
        if item is None or item.price<=0 or hero not in party or hero not in self.equipment:
            return False, "Artigo ou herói indisponível."
        previous = self.equipped_for(hero,item.stat) if item.stat else None
        if item.stat and kind in self.owned_catalog(hero):
            return False, "Este herói já possui este equipamento."
        price = item.price if price is None else price
        if type(price) is not int or price <= 0:
            return False, "Preço indisponível."
        if self.coins < price:
            return False, "Moedas insuficientes."
        self.coins -= price
        if item.stat:
            self.acquired[hero].add(kind)
            self.equip_catalog(hero,item.stat,kind)
        else:
            self.supplies[kind] += 1
        return True, "Equipado!" if item.stat else "Guardado na bolsa."

    def grant_equipment(self,kind,hero,party):
        item=CATALOG.get(kind)
        if not item or not item.stat or hero not in party:return False
        previous=self.equipped_for(hero,item.stat)
        if kind in self.owned_catalog(hero):return False
        self.acquired[hero].add(kind)
        if not previous or CATALOG[previous].bonus < item.bonus:self.equip_catalog(hero,item.stat,kind)
        return True

    def trade_scroll(self, price=REPORT_PRICE):
        if type(price) is not int or price<=0:return False,"Preço indisponível."
        if self.scrolls <= 0:
            return False, "Não há pergaminhos para negociar."
        self.scrolls -= 1
        self.coins += price
        return True, f"Relato entregue • +{price} moedas."

    def sell_good(self, kind, price=None):
        if kind not in TRADE_GOODS or not self.goods[kind]:
            return False, "Não há unidades desse artigo na bolsa."
        price = TRADE_GOODS[kind].price if price is None else price
        if type(price) is not int or price<=0:return False,"Preço indisponível."
        self.goods[kind] -= 1
        self.coins += price
        return True, f"Mercadoria entregue • +{price} moedas."

    def gear_sale_price(self,hero,kind):
        from hero_gear import BY_ID, physical
        if kind in CATALOG:
            item=CATALOG[kind]
            if item.stat not in ("attack_dmg","hp","stamina"):return None
            price=item.price or 110
        elif kind in BY_ID and BY_ID[kind].hero==hero and physical(BY_ID[kind]):
            price=85+BY_ID[kind].stage*7
        else:return None
        return max(1,price*45//100 + self.upgrades[hero].get(kind,self.sold_gear[hero].get(kind,0))*25)

    def gear_sale_status(self,hero,kind):
        from hero_gear import owned,enabled
        if self.gear_sale_price(hero,kind) is None:return "Não negociável"
        if kind in self.owned_catalog(hero):
            return "Equipado" if kind in self.equipment[hero] and __import__("hero_gear").catalog_active(self,hero,kind) else "Guardado"
        gear=next((g for g in owned(self,hero) if g.id==kind),None)
        if gear:return "Equipado" if enabled(self,hero,gear) else "Guardado"
        return "Indisponível"

    def sell_equipment(self,hero,kind,party,*,release=False):
        status=self.gear_sale_status(hero,kind)
        if hero not in party or status not in ("Guardado","Equipado"):
            return False,"Equipamento indisponível para venda."
        if status=="Equipado" and not release:
            return False,"Retire o equipamento antes de vender."
        if status=="Equipado":
            # A venda confirmada remove o bônus e volta ao equipamento básico.
            if kind in CATALOG:
                self.equip_catalog(hero,CATALOG[kind].stat,None)
            else:
                from hero_gear import BY_ID
                for slot in ("primary","secondary"):
                    if any(k==slot+"_style" for k,_ in BY_ID[kind].profile):
                        self.active.setdefault(hero,{})[slot]="base"
                self.disabled_gear[hero].add(kind)
        price=self.gear_sale_price(hero,kind)
        rank=self.upgrades[hero].pop(kind,0)
        if kind in CATALOG:
            self.equipment[hero].discard(kind)
            self.acquired[hero].discard(kind)
            if not CATALOG[kind].price:self.sold_gear[hero][kind]=rank
        else:
            self.sold_gear[hero][kind]=rank
            self.disabled_gear[hero].discard(kind)
            # Uma arma guardada pode estar no slot explícito porém desativada.
            for slot,active in tuple(self.active.get(hero,{}).items()):
                if active==kind:self.active[hero][slot]="base"
        self.coins+=price
        return True,f"Equipamento vendido • +{price} moedas."

    def buyback_price(self,hero,kind):
        if kind not in self.sold_gear[hero]:return None
        return self.gear_sale_price(hero,kind)*2

    def buyback(self,hero,kind,party):
        if hero not in party:return False,"Herói indisponível."
        price=self.buyback_price(hero,kind)
        if price is None:return False,"Equipamento indisponível."
        if self.coins<price:return False,"Moedas insuficientes."
        if kind in CATALOG:
            rank=self.sold_gear[hero].pop(kind)
            self.coins-=price
            self.acquired[hero].add(kind)
            if rank:self.upgrades[hero][kind]=rank
            return True,"Equipamento recuperado • guardado."
        from hero_gear import BY_ID,choices
        # Preserve inclusive a seleção automática anterior à recompra.
        for slot in ("primary","secondary"):
            if any(k==slot+"_style" for k,_ in BY_ID[kind].profile):
                self.active.setdefault(hero,{}).setdefault(slot,choices(self,hero,slot)[-1][0])
        rank=self.sold_gear[hero].pop(kind)
        self.coins-=price
        if rank:self.upgrades[hero][kind]=rank
        if not BY_ID[kind].profile:self.disabled_gear[hero].add(kind)
        return True,"Equipamento recuperado • guardado."

    def has_key(self, stage):
        return self.claimed(stage,"treasure:key") and not self.claimed(stage,"chest:surface")

    def has_chart(self, stage):
        return self.claimed(stage,"chest:upper:chart")

    def has_dispatch(self, stage):
        return any(self.claimed(stage,chest+":dispatch") for chest in ("chest:upper","chest:surface","chest:gallery"))

    def open_chest(self, stage, chest):
        if self.claimed(stage,chest.id):
            return False, "Baú já aberto."
        if chest.locked and not (self.claimed(stage,chest.key_event) if chest.key_event else self.has_key(stage)):
            return False, "Trancado — procure a chave desta fase."
        # Validar todos os artigos antes de aplicar a transação.
        if not chest.loot or len({kind for kind,_ in chest.loot}) != len(chest.loot) or any(
            kind not in RESOURCE_NAMES or type(amount) is not int or amount<=0
            or self.claimed(stage,chest.id+":"+kind) for kind,amount in chest.loot
        ):
            return False, "Conteúdo do baú indisponível."
        from crafting import SUPPLY_LIMIT,SUPPLY_SURPLUS
        for kind,amount in chest.loot:
            actual=SUPPLY_SURPLUS[kind] if kind in SUPPLY_LIMIT and self.supplies[kind]>=SUPPLY_LIMIT[kind] else kind
            self.collect(stage,chest.id+":"+kind,actual,amount)
        self._claimed.add((stage,chest.id))
        return True, "Baú aberto!"

    def mark(self, stage, event):
        self._claimed.add((stage,event))

    def owned_catalog(self,hero):
        return self.acquired[hero] | self.equipment[hero]

    def equip_catalog(self,hero,stat,kind):
        if hero not in self.equipment or stat not in {CATALOG[k].stat for k in EQUIPMENT}:return False
        if kind is not None and (kind not in self.owned_catalog(hero) or CATALOG[kind].stat!=stat):return False
        self.acquired[hero].update(self.equipment[hero])
        self.equipment[hero].difference_update(k for k in tuple(self.equipment[hero]) if CATALOG[k].stat==stat)
        if kind:self.equipment[hero].add(kind)
        if stat in ("hp","stamina"):
            from hero_gear import disable_group
            disable_group(self,hero,"armor" if stat=="hp" else "charm")
        return True

    def equipped_for(self, hero, stat):
        return max((k for k in self.equipment[hero] if CATALOG[k].stat==stat),
                   key=lambda k:CATALOG[k].bonus,default=None)

    def stat_bonuses(self, hero):
        from hero_gear import bonuses,catalog_active
        active=[k for k in self.equipment[hero] if catalog_active(self,hero,k)]
        result={CATALOG[k].stat: CATALOG[k].bonus for k in active}
        for k in active:
            for stat,delta in ARMOR_TRAITS[hero].get(k,{}).items():result[stat]=result.get(stat,0)+delta
        for stat,value in bonuses(self,hero).items():result[stat]=result.get(stat,0)+value
        from crafting import bonuses as crafted
        for stat,value in crafted(self,hero).items():result[stat]=result.get(stat,0)+value
        return result

    def loadout(self,hero):
        from hero_gear import profile
        result=profile(self,hero)
        from crafting import maximum_sword,discovered
        if maximum_sword(self,hero):result["projectile_parry"]=True
        if discovered(self,hero,1):result["ultimate_unlocked"]=True
        return result

    def stats(self, hero, base):
        result = dict(base)
        result.update(self.loadout(hero))
        for stat, bonus in self.stat_bonuses(hero).items():
            result[stat] += bonus
        return result

    def use(self, kind, current, maximum):
        if kind not in CONSUMABLES or self.supplies[kind] <= 0 or current >= maximum:
            return 0
        amount = min(CONSUMABLES[kind][1]+5*self.supply_levels[kind], maximum-current)
        if amount <= 0:
            return 0
        self.supplies[kind] -= 1
        return amount
