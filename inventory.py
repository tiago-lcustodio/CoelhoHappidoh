"""Economia e equipamento partilhado/individual, sem dependência do Pygame."""
from dataclasses import dataclass
from constants import CHARACTERS


@dataclass(frozen=True)
class Article:
    name: str
    detail: str
    price: int
    stat: str = ""
    bonus: int = 0


CATALOG = {
    "bandage": Article("Kit de curativos", "Restaura até 45 HP • tecla 1", 18),
    "tonic": Article("Tônico de viagem", "Restaura até 50 stamina • tecla 2", 14),
    "weapon": Article("Aprimoramento de arma", "+3 ataque", 85, "attack_dmg", 3),
    "armor": Article("Colete reforçado", "+12 vida máxima", 75, "hp", 12),
    "charm": Article("Amuleto de vigor", "+10 stamina máxima", 65, "stamina", 10),
}
CONSUMABLES = {"bandage": ("hp", 45), "tonic": ("stamina", 50)}
EQUIPMENT = tuple(k for k, item in CATALOG.items() if item.stat)
REPORT_PRICE = 12
# Relatos comuns, ordens militares e mercadorias têm compradores explícitos.
TRADE_GOODS = {
    "dispatch": Article("Ordem militar", "Documento de Nogard • venda", 24),
    "amber": Article("Âmbar de Aurenval", "Mercadoria de coleta • venda", 20),
    "relic": Article("Relíquia antiga", "Objeto de valor • venda", 30),
}
RESOURCE_NAMES = {"coin":"moedas","scroll":"relato","bandage":"kit","tonic":"tônico",
                  "dispatch":"ordem militar","amber":"âmbar","relic":"relíquia",
                  "key":"chave do abrigo","chart":"croqui"}
PERSISTENT_PICKUPS = ("coin", *CONSUMABLES, *TRADE_GOODS, "key", "chart")
CLEAR_COINS = 35
POUCH_COINS = 12


class Inventory:
    def __init__(self):
        self.coins = 20
        self.scrolls = 0
        self.supplies = {"bandage": 1, "tonic": 0}
        self.goods = dict.fromkeys(TRADE_GOODS, 0)
        self.equipment = {hero: set() for hero in CHARACTERS}
        self._claimed = set()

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
        elif kind in ("key", "chart"):
            # As próprias reivindicações identificam a região e persistem no save.
            pass
        else:
            raise ValueError("Recompensa desconhecida")
        self._claimed.add((stage, event))
        return amount

    def buy(self, kind, hero, party):
        item = CATALOG.get(kind)
        if item is None or hero not in party or hero not in self.equipment:
            return False, "Artigo ou herói indisponível."
        if item.stat and kind in self.equipment[hero]:
            return False, "Este herói já possui o equipamento."
        if self.coins < item.price:
            return False, "Moedas insuficientes."
        self.coins -= item.price
        if item.stat:
            self.equipment[hero].add(kind)
        else:
            self.supplies[kind] += 1
        return True, "Equipado!" if item.stat else "Guardado na bolsa."

    def trade_scroll(self):
        if self.scrolls <= 0:
            return False, "Não há pergaminhos para negociar."
        self.scrolls -= 1
        self.coins += REPORT_PRICE
        return True, f"Relato entregue • +{REPORT_PRICE} moedas."

    def sell_good(self, kind):
        if kind not in TRADE_GOODS or not self.goods[kind]:
            return False, "Não há unidades desse artigo na bolsa."
        price = TRADE_GOODS[kind].price
        self.goods[kind] -= 1
        self.coins += price
        return True, f"Mercadoria entregue • +{price} moedas."

    def has_key(self, stage):
        return self.claimed(stage,"treasure:key") and not self.claimed(stage,"chest:surface")

    def has_chart(self, stage):
        return self.claimed(stage,"chest:upper:chart")

    def has_dispatch(self, stage):
        return any(self.claimed(stage,chest+":dispatch") for chest in ("chest:upper","chest:surface","chest:gallery"))

    def open_chest(self, stage, chest):
        if self.claimed(stage,chest.id):
            return False, "Baú já aberto."
        if chest.locked and not self.has_key(stage):
            return False, "Trancado — procure a chave desta fase."
        # Validar todos os artigos antes de aplicar a transação.
        if not chest.loot or len({kind for kind,_ in chest.loot}) != len(chest.loot) or any(
            kind not in RESOURCE_NAMES or type(amount) is not int or amount<=0
            or self.claimed(stage,chest.id+":"+kind) for kind,amount in chest.loot
        ):
            return False, "Conteúdo do baú indisponível."
        for kind,amount in chest.loot:
            self.collect(stage,chest.id+":"+kind,kind,amount)
        self._claimed.add((stage,chest.id))
        return True, "Baú aberto!"

    def stat_bonuses(self, hero):
        return {CATALOG[k].stat: CATALOG[k].bonus for k in self.equipment[hero]}

    def stats(self, hero, base):
        result = dict(base)
        for stat, bonus in self.stat_bonuses(hero).items():
            result[stat] += bonus
        return result

    def use(self, kind, current, maximum):
        if kind not in CONSUMABLES or self.supplies[kind] <= 0 or current >= maximum:
            return 0
        amount = min(CONSUMABLES[kind][1], maximum-current)
        if amount <= 0:
            return 0
        self.supplies[kind] -= 1
        return amount
