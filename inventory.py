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
CLEAR_COINS = 35
POUCH_COINS = 12


class Inventory:
    def __init__(self):
        self.coins = 20
        self.scrolls = 0
        self.supplies = {"bandage": 1, "tonic": 0}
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
