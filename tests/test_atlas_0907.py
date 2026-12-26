"""Geografia nunca revela destinos e não depende do progresso."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from campaign import Campaign
from campaign_view import CampaignView
from test_settlements import complete_until

class Atlas0907(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.screen=pygame.display.set_mode((1280,720))
        self.view=CampaignView()
        self.c=Campaign()
    def tearDown(self):
        pygame.quit()
    def test_geography_present_and_hidden_destinations(self):
        v,c=self.view,self.c
        v.draw(self.screen,c)
        self.assertEqual(v.art.get_size(),(900,600))
        for sid in (6,8,12,16,18,24):
            node=c.nodes[c.node_for_stage(sid)]
            self.assertFalse(c.available(node.id))
            self.assertIsNone(v.hit_node(c,v.point(node.position)))
            self.assertEqual(self.screen.get_at(v.point(node.position)),v.art.get_at(node.position))
        # O detalhe de Nogard só aparece quando a ilha interior é alcançada.
        sample=(628,252)
        self.assertEqual(self.screen.get_at(v.point(sample)),v.art.get_at(sample))
        snapshot=pygame.image.tostring(v.art,"RGB")
        complete_until(c,20)
        for sid in range(21,26):c.complete(c.node_for_stage(sid),100)
        v.draw(self.screen,c)
        self.assertNotEqual(self.screen.get_at(v.point(sample)),v.art.get_at(sample))
        self.assertEqual(pygame.image.tostring(v.art,"RGB"),snapshot)
        self.assertEqual(v.hit_node(c,v.point(c.nodes[c.node_for_stage(26)].position)),c.node_for_stage(26))
        self.assertIsNone(v.hit_node(c,v.point(c.nodes[c.node_for_stage(30)].position)))
if __name__=="__main__":unittest.main()
