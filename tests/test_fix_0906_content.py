import unittest
from devotion import RITES,FOREIGN,interact,status
from inventory import Inventory
from lore_questions import questions

class CulturalQuestTests(unittest.TestCase):
    def test_nancy_return_and_no_duplicate(self):
        for sid in RITES:
            inv=Inventory()
            self.assertEqual(status(inv,sid),"unknown")
            interact(inv,sid,"altar",True)
            self.assertEqual(status(inv,sid),"unknown")
            doc,done=interact(inv,sid,"temple",True)
            self.assertFalse(done);self.assertEqual(doc.title,RITES[sid][0])
            self.assertEqual(status(inv,sid),"active")
            interact(inv,sid,"altar",True)
            self.assertEqual(status(inv,sid),"ready")
            self.assertTrue(interact(inv,sid,"temple",True)[1])
            self.assertFalse(interact(inv,sid,"temple",True)[1])
            self.assertEqual(status(inv,sid),"complete")
    def test_no_quest_without_two_places(self):
        inv=Inventory();interact(inv,2,"temple",False)
        self.assertEqual(status(inv,2),"unknown")
        for sid in FOREIGN:interact(inv,sid,"temple",False)
    def test_question_context(self):
        self.assertEqual(list(questions("Há um depósito próximo.")),[])
        self.assertEqual([q[0] for q in questions("Maelis ouviu as histórias sobre Nancy.")],["maelis","nancy"])
        self.assertNotIn("787",next(questions("Maelis"))[2])
