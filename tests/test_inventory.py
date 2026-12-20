import unittest
from inventory import Inventory, CATALOG, REPORT_PRICE
from progression import hero_stats


class InventoryTests(unittest.TestCase):
    def test_claims_global_and_trade(self):
        inv = Inventory()
        self.assertEqual(inv.collect(1,"pickup:0","scroll"),1)
        self.assertEqual(inv.collect(1,"pickup:0","scroll"),0)
        self.assertEqual(inv.collect(2,"pickup:0","scroll"),1)
        self.assertEqual(inv.scrolls,2)
        self.assertTrue(inv.trade_scroll()[0])
        self.assertEqual(inv.coins,20+REPORT_PRICE)
        self.assertEqual(inv.scrolls,1)
        self.assertTrue(inv.trade_scroll()[0])
        self.assertFalse(inv.trade_scroll()[0])
        self.assertEqual(inv.coins,20+2*REPORT_PRICE)
        self.assertEqual(inv.collect(1,"pickup:0","scroll"),0)

    def test_equipment_individual_and_purchase_atomic(self):
        inv = Inventory()
        party = ("happidoh","forty")
        self.assertFalse(inv.buy("armor","happidoh",party)[0])
        inv.collect(1,"reward","coin",300)
        self.assertFalse(inv.buy("armor","form",party)[0])
        self.assertTrue(inv.buy("armor","happidoh",party)[0])
        remaining = inv.coins
        self.assertFalse(inv.buy("armor","happidoh",party)[0])
        self.assertEqual(inv.coins,remaining)
        self.assertTrue(inv.buy("weapon","forty",party)[0])
        base = hero_stats("happidoh",3)
        self.assertEqual(inv.stats("happidoh",base)["hp"],base["hp"]+12)
        self.assertEqual(inv.stats("happidoh",base)["speed"],base["speed"])
        self.assertEqual(inv.stats("forty",hero_stats("forty",1))["attack_dmg"],43)
        self.assertEqual(hero_stats("happidoh",3),base)

    def test_consumables_not_wasted_and_finite(self):
        inv = Inventory()
        self.assertEqual(inv.use("bandage",95,95),0)
        self.assertEqual(inv.supplies["bandage"],1)
        self.assertEqual(inv.use("bandage",20,95),45)
        self.assertEqual(inv.use("bandage",20,95),0)
        self.assertTrue(inv.buy("tonic","happidoh",("happidoh",))[0])
        self.assertEqual(inv.use("tonic",80,100),20)
        self.assertEqual(inv.supplies["tonic"],0)
        self.assertEqual(inv.coins,20-CATALOG["tonic"].price)
        self.assertEqual(Inventory().supplies["bandage"],1)
