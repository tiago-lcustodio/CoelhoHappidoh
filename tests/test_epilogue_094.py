"""Epílogo e atalhos de homologação, sem falsificar progresso."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import unittest
import pygame
from campaign import Campaign
from constants import HERO_ORDER
from settlements import SITE_BY_ID
from expeditions import EXPEDITIONS,complete
from epilogue import chapters
from test_console import execute
from savegame import snapshot,restore
from test_regressions import SilentSounds
from main import Game
from story import FINALE

class Epilogue094(unittest.TestCase):
    def test_independent_flags_and_save(self):
        c=Campaign()
        base=snapshot(c,"happidoh")
        self.assertFalse(execute(c,"__import__('os')")[0])
        self.assertEqual(snapshot(c,"happidoh"),base)
        self.assertTrue(execute(c,"Unlock All Places")[0])
        self.assertTrue(all(c.available(k) for k in c.nodes))
        self.assertTrue(all(s.available(c) for s in SITE_BY_ID.values()))
        self.assertEqual(c.story.party,("happidoh",))
        self.assertEqual(c.records,{})
        self.assertFalse(c.finished)
        self.assertIsNone(c.story.entry_scene(5))
        self.assertTrue(execute(c,"Unlock All Heroes")[0])
        self.assertEqual(c.story.party,tuple(HERO_ORDER))
        self.assertFalse(c.story.seen)
        result=snapshot(c,"liana")
        for key in ("records","inventory","progress","journal","journey","story"):
            self.assertEqual(result[key],base[key])
        restored,hero,*_=restore(result)
        self.assertEqual(hero,"liana")
        self.assertEqual(restored.story.party,tuple(HERO_ORDER))
        self.assertTrue(restored.testing_all_places)
        restored.complete(restored.goal,10)
        self.assertEqual(restore(snapshot(restored,"liana"))[0].records,{restored.goal:10})
        old=dict(base);old.pop("testing")
        normal=restore(old)[0]
        self.assertFalse(normal.testing_all_places)
        self.assertEqual(normal.story.party,("happidoh",))
    def test_hero_only_and_expedition(self):
        c=Campaign()
        execute(c,"unlock all heroes")
        self.assertFalse(c.available(c.goal))
        self.assertFalse(complete(c,EXPEDITIONS[0],"liana"))
        execute(c,"unlock all places")
        self.assertTrue(complete(c,EXPEDITIONS[0],"liana"))
        self.assertTrue(EXPEDITIONS[0].completed(c))
        self.assertTrue(EXPEDITIONS[0].discovered(c))
    def test_epilogue_music(self):
        from music import stems,TRACKS
        self.assertEqual(len(TRACKS["epilogue"].chords),16)
        layers=stems("epilogue",8000)
        self.assertEqual(len(layers),3)
        self.assertEqual(len(set(map(len,layers))),1)
        self.assertTrue(all(any(layer) for layer in layers))
    def test_epilogue_and_terminal_ui(self):
        with TemporaryDirectory() as td,patch("main.SoundManager",return_value=SilentSounds()):
            game=Game(save_path=Path(td)/"campaign.json")
            try:
                game.state="MAP"
                def key(k,mod=0):
                    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=k,mod=mod,unicode=""))
                    game.handle_events()
                key(pygame.K_t,pygame.KMOD_CTRL|pygame.KMOD_ALT)
                self.assertEqual(game.state,"TEST_CONSOLE")
                coins=game.campaign.inventory.coins
                for command in ("Unlock All Places","Unlock All Heroes"):
                    pygame.event.post(pygame.event.Event(pygame.TEXTINPUT,text=command))
                    game.handle_events()
                    key(pygame.K_RETURN)
                game.test_console.draw(game.screen,game.campaign,0.)
                key(pygame.K_ESCAPE)
                self.assertEqual(game.state,"MAP")
                self.assertEqual(game.campaign.inventory.coins,coins)
                self.assertEqual(len(game.available_hero_indices()),5)
                game.select_map_target(game.campaign.goal)
                self.assertTrue(game.enter_map_node())
                self.assertEqual(game.state,"DIALOGUE")
                while game.state=="DIALOGUE":game.advance_dialogue()
                self.assertEqual(game.state,"SELECT")
                game.campaign.complete(game.campaign.goal,100)
                game.campaign.story.finish(FINALE)
                game.continue_campaign()
                self.assertEqual(game.state,"EPILOGUE")
                self.assertEqual(len(game.epilogue_view.images),4)
                self.assertIn("Néria",chapters(game.campaign)[2][1])
                self.assertNotIn("Liana",chapters(Campaign())[2][1])
                for _ in range(5):
                    game.epilogue_view.draw(game.screen,0.)
                    key(pygame.K_RETURN)
                self.assertEqual(game.state,"SUMMARY")
                key(pygame.K_v);self.assertEqual(game.state,"EPILOGUE")
                key(pygame.K_ESCAPE);self.assertEqual(game.state,"SUMMARY")
                key(pygame.K_RETURN);self.assertTrue(game.campaign.journey.acknowledged)
                self.assertEqual(game.state,"MAP")
                game.continue_campaign();self.assertEqual(game.state,"MAP")
            finally:pygame.quit()
