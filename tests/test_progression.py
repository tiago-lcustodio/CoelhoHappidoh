"""Regras de XP isoladas, sem dependência do SDL."""
import unittest
from constants import CHARACTERS
from progression import Progression, MAX_LEVEL, THRESHOLDS, hero_stats


class ProgressionTests(unittest.TestCase):
    def test_curve_and_cap(self):
        p = Progression()
        hero = "happidoh"
        self.assertEqual(p.bar(hero), (0, 160))
        self.assertEqual(p.award(hero, 1, "enemy:0", 159).new_level, 1)
        self.assertEqual(p.award(hero, 1, "enemy:1", 1).new_level, 2)
        self.assertEqual(p.bar(hero), (0, 220))
        self.assertEqual(p.award(hero, 1, "clear", 100000).new_level, MAX_LEVEL)
        self.assertEqual(p.xp(hero), THRESHOLDS[-1])
        self.assertEqual(p.bar(hero), (1, 1))
        self.assertEqual(p.award(hero, 2, "clear", 100).amount, 0)

    def test_deduplication_by_stage_event_and_hero(self):
        p = Progression()
        self.assertEqual(p.award("happidoh", 1, "enemy:0", 40).amount, 40)
        self.assertEqual(p.award("happidoh", 1, "enemy:0", 40).amount, 0)
        self.assertEqual(p.award("happidoh", 2, "enemy:0", 40).amount, 40)
        self.assertEqual(p.award("forty", 1, "enemy:0", 40).amount, 40)
        self.assertEqual(p.award("happidoh", 1, None, 40).amount, 0)
        self.assertEqual(p.xp("happidoh"), 80)
        self.assertEqual(p.xp("form"), 0)
        self.assertEqual(Progression().xp("happidoh"), 0)

    def test_growth_preserves_base_and_traversal(self):
        for hero, base in CHARACTERS.items():
            first = hero_stats(hero, 1)
            tenth = hero_stats(hero, 10)
            self.assertEqual(first, base)
            self.assertIsNot(first, base)
            for key in ("hp", "attack_dmg", "stamina"):
                self.assertGreater(tenth[key], base[key])
            for key in ("speed", "jump", "max_jumps", "secondary_cost"):
                self.assertEqual(tenth[key], base[key])
            self.assertGreater(tenth["defense"],base["defense"])
            self.assertEqual(hero_stats(hero, 1), first)
