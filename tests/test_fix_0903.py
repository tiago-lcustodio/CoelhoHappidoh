import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import pygame
from ambient_story import Landmark,nearby_sign,draw,board
from main import Game
from test_regressions import SilentSounds

class SignTests(unittest.TestCase):
    def test_icon_does_not_reveal_label(self):
        pygame.init()
        a=pygame.Surface((160,160));b=a.copy()
        for surface,label in ((a,"Bosque de Aurenval"),(b,"Outro lugar")):
            draw(surface,{"landmarks":(Landmark(80,120,"sign",label,"deep_forest"),)},0,0)
        self.assertEqual(pygame.image.tostring(a,"RGB"),pygame.image.tostring(b,"RGB"))
        pygame.quit()

    def test_information_and_direction_have_distinct_icons(self):
        for theme in ("deep_forest","dark_castle"):
            info=board(theme,"sign")
            trail=board(theme,"trail")
            self.assertEqual(info.get_size(),trail.get_size())
            self.assertNotEqual(pygame.image.tostring(info,"RGBA"),pygame.image.tostring(trail,"RGBA"))

    def test_nearby_r_and_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("main.SoundManager",return_value=SilentSounds()):
                g=Game(save_path=Path(tmp)/"save.json")
            g.start_stage();g.state="PLAY"
            mark=next(m for m in g.level["landmarks"] if m.kind=="sign" and m.label=="Bosque de Aurenval")
            g.player.rect.midbottom=(mark.x,mark.feet-80)
            self.assertIsNone(nearby_sign(g.level,g.player))
            self.assertFalse(g.read_sign())
            g.player.rect.midbottom=(mark.x,mark.feet)
            self.assertEqual(nearby_sign(g.level,g.player),mark)
            pygame.event.clear()
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_r))
            g.handle_events()
            self.assertEqual(g.quest_notice,"Placa • "+mark.label)
            self.assertGreater(g.quest_notice_timer,0)
            self.assertEqual(g.state,"PLAY")
            # A placa não intercepta conversas de NPCs.
            npc=g.level["npc"]["rect"]
            g.player.rect.midbottom=npc.midbottom
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_r))
            g.handle_events()
            self.assertEqual(g.state,"FIELD_DIALOGUE")
            pygame.quit()
