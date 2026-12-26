"""Every speaking NPC has a readable individual portrait asset."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from pathlib import Path
import unittest
import pygame
from quests import NPC_NAMES
from constants import CHARACTERS
from portrait_view import bust

class PortraitCoverage(unittest.TestCase):
    def test_all_speakers(self):
        pygame.init()
        try:
            pygame.display.set_mode((1280,720))
            root=Path(__file__).resolve().parents[1]/"art"/"portraits"
            for key in (*NPC_NAMES,"vigia",*CHARACTERS,"maelis"):
                with self.subTest(key=key):
                    p=root/(key+".webp")
                    self.assertTrue(p.is_file(),key)
                    im=pygame.image.load(str(p))
                    self.assertGreaterEqual(im.get_width(),180)
                    self.assertGreaterEqual(im.get_height(),180)
                    self.assertEqual(bust(key,(160,194)).get_size(),(160,194))
        finally:pygame.quit()
