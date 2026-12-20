import unittest
from campaign import Campaign, CampaignNode, Route, NODES, ROUTES


class CampaignLogicTests(unittest.TestCase):
    def test_either_route_unlocks_strait(self):
        for branch, other in (("clareiras", "margens"), ("margens", "clareiras")):
            c = Campaign()
            self.assertEqual([k for k in c.nodes if c.available(k)], ["aurenval"])
            with self.assertRaises(ValueError):
                c.complete("forte_aurenval", 999)
            c.complete("aurenval", 600)
            self.assertTrue(c.available(branch))
            self.assertTrue(c.available(other))
            self.assertFalse(c.available("depositos"))
            c.complete(branch, 700)
            self.assertTrue(c.available("depositos"))
            self.assertFalse(c.available("forte_aurenval"))
            c.complete("depositos", 500)
            c.complete("forte_aurenval", 900)
            self.assertFalse(c.finished)
            self.assertNotIn(other, c.completed)
            self.assertTrue(c.available(other))
            self.assertEqual(c.total_score, 2700)
            for stage in (6,7,9,10,11,12,14,15,16,17,19,20):
                c.complete(c.node_for_stage(stage),500)
            self.assertFalse(c.finished)
            self.assertTrue(c.available("partida"))
            for stage in range(21,26):c.complete(c.node_for_stage(stage),500)
            self.assertTrue(c.finished)
            self.assertEqual(len(c.completed),21)
            self.assertEqual(len(c.nodes),25)
            self.assertEqual(sum(n.fortress for n in c.nodes.values()),5)

    def test_score_record_and_focus(self):
        c = Campaign()
        self.assertEqual(c.complete("aurenval", 600), 600)
        self.assertEqual(c.complete("aurenval", 599), 0)
        self.assertEqual(c.complete("aurenval", 750), 150)
        self.assertEqual(c.total_score, 750)
        self.assertEqual(c.next_focus("aurenval"), "clareiras")
        c.move(1, 0)
        self.assertEqual(c.focus, "clareiras")
        c.cycle()
        self.assertEqual(c.focus, "margens")
        c.cycle(-1)
        self.assertEqual(c.focus, "clareiras")

    def test_expansion_twenty_nodes_with_multiple_requirements(self):
        nodes = tuple(CampaignNode(str(i), i, (i*20, i*10), str(i), "Oleakia", "Teste",
                                   fortress=i%5==0, requires_all=i==5) for i in range(1,21))
        routes = [Route("1","2"),Route("1","3"),Route("2","4"),Route("3","5"),Route("4","5")]
        routes += [Route(str(i),str(i+1)) for i in range(5,20)]
        c = Campaign(nodes, routes, "1", "20")
        for i in (1,2,4):
            c.complete(str(i), 500)
        self.assertFalse(c.available("5"))
        c.complete("3",500)
        for i in range(5,21):
            c.complete(str(i),500)
        self.assertTrue(c.finished)
        self.assertEqual(c.total_score,10000)
        self.assertEqual(sum(n.fortress for n in c.nodes.values()),4)

    def test_invalid_graph(self):
        with self.assertRaises(ValueError):
            Campaign(NODES, ROUTES + (Route("forte_ponta","aurenval"),))
        with self.assertRaises(ValueError):
            Campaign(NODES, ROUTES[:-1])
        with self.assertRaises(ValueError):
            Campaign(NODES, ROUTES + (Route("aurenval","clareiras"),))

if __name__ == "__main__":
    unittest.main()
