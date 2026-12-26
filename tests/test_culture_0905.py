import unittest
from culture import CULTURE,culture
from field_documents import documents,regional,dispatch
from stage_catalog import STAGE_BY_ID

class CulturalContentTests(unittest.TestCase):
    def test_all_stages_have_distinct_documents(self):
        self.assertEqual(len(CULTURE),30)
        all_docs=[doc for sid in STAGE_BY_ID for doc in (*documents(sid).values(),regional(sid),dispatch(sid))]
        self.assertEqual(len({d.title for d in all_docs}),150)
        self.assertEqual(len({d.text for d in all_docs}),150)
        for sid in STAGE_BY_ID:
            self.assertGreaterEqual(len(documents(sid)["document:book"].text.split("\n\n")),3)
    def test_early_and_late_origins(self):
        self.assertIn("Eomundus",culture(1)[1])
        self.assertIn("Vigília",culture(22)[0])
        self.assertIn("cristas",culture(24)[1])

if __name__=="__main__":unittest.main()
