import unittest
from quests import QUESTS, QuestJournal


class QuestTests(unittest.TestCase):
    def test_all_missions_optional_and_persistent(self):
        journal=QuestJournal()
        for stage,q in QUESTS.items():
            for event,_ in q.objectives:
                self.assertTrue(journal.observe(stage,event))
                self.assertFalse(journal.observe(stage,event))
            self.assertFalse(journal.finish(stage))
            self.assertTrue(journal.accept(stage))
            self.assertTrue(journal.ready(stage))
            self.assertTrue(journal.finish(stage))
            self.assertFalse(journal.finish(stage))
            self.assertFalse(journal.accept(stage))
            self.assertEqual(journal.status(stage),"complete")
        self.assertEqual(journal.completed,set(QUESTS))
        self.assertFalse(QuestJournal().completed)

    def test_records_unique_and_do_not_leak_between_stages(self):
        j=QuestJournal()
        j.observe(1,"record:1")
        self.assertEqual(j.records(1),((1,*QUESTS[1].records[1]),))
        self.assertEqual(j.records(2),())
        self.assertFalse(j.observe(99,"record:0"))
