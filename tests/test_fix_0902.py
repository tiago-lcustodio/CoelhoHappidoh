import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from campaign import Campaign
from story import INTRO,Scene,Line
from stage_catalog import STAGES
from levels import build_level
from ambient_story import install,draw
from human_dialogue import field_lines,FIELD
from quests import QUESTS
from dialogue_view import DialogueView
import narrative

class Fix0902(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1280,720))
    @classmethod
    def tearDownClass(cls):pygame.quit()

    def test_context_and_legacy_dialogue_memory(self):
        self.assertEqual(len(set(FIELD)),30)
        for st in STAGES:
            q=QUESTS[st.id]
            lines=field_lines(q,"happidoh","open",{})
            self.assertEqual(lines[1].text,q.briefing)
            self.assertEqual(lines[0].speaker,q.npc)
            self.assertNotEqual(lines[-1],field_lines(q,"forty","open",{})[-1])
        intro=" ".join(l.text for l in INTRO.lines)
        for key in ("Espaço","W/S","segure S","R serve","diário (J)"):self.assertIn(key,intro)
        c=Campaign()
        scene=Scene("site:test","Test","Test",(Line("rima","Olá."),))
        narrative.remember(c,1,"rima",narrative.CONTEXT["rima"][0])
        _,opts=narrative.choices(scene,"happidoh",1,c)
        self.assertEqual(len([o for o in opts if not o.key.startswith("lore:topic:")]),2)
        self.assertIn("lore:topic:maelis",[o.key for o in opts])
        self.assertNotIn(0,[o.testimony for o in opts])

    def test_signs_on_real_surfaces_deterministic(self):
        screen=pygame.display.get_surface()
        for st in STAGES:
            with self.subTest(stage=st.id):
                level=build_level(st.id,seed=42)
                before=tuple(tuple(r) for r in level["platforms"])
                marks=level["landmarks"]
                self.assertTrue(any(m.label==st.name for m in marks))
                for m in marks:
                    self.assertTrue(any(r.left<=m.x<=r.right and r.top==m.feet for r in level["platforms"]))
                install(level)
                self.assertEqual(marks,level["landmarks"])
                self.assertEqual(before,tuple(tuple(r) for r in level["platforms"]))
                for m in marks:draw(screen,level,m.x-600,m.feet-400)

    def test_pagination_no_loss(self):
        view=DialogueView()
        long=" ".join(["Um viajante aprende a reconhecer as trilhas e a respeitar quem mora por aqui."]*20)
        scene=Scene("test","Test","Test",(Line("rima",long),))
        paged=view.paginate(scene)
        self.assertGreater(len(paged.lines),1)
        self.assertEqual(" ".join(l.text for l in paged.lines),long)
        for i,l in enumerate(paged.lines):
            self.assertLessEqual(len(view.lines(l.text,1134)),4)
            view.draw(pygame.display.get_surface(),paged,i,0)
