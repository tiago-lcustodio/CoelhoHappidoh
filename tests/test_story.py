import unittest
from campaign import Campaign
from story import StoryProgress, FORM


class StoryTests(unittest.TestCase):
    def test_route_independent_recruitment(self):
        for branch in ("clareiras", "margens"):
            campaign = Campaign()
            story = campaign.story
            self.assertEqual(story.party, ("happidoh",))
            intro = story.entry_scene(1)
            self.assertEqual(intro.id, "intro")
            self.assertTrue(story.finish(intro))
            self.assertIsNone(story.entry_scene(1))
            campaign.complete("aurenval", 500)
            story.finish(story.clear_scene(1))
            self.assertIsNone(story.clear_scene(1))
            self.assertTrue(campaign.available(branch))
            stage_id = campaign.nodes[branch].stage_id
            self.assertIsNone(story.entry_scene(stage_id))
            campaign.complete(branch, 500)
            scene = story.clear_scene(stage_id)
            self.assertEqual(scene.recruit, "forty")
            self.assertEqual(story.party, ("happidoh",))
            self.assertTrue(story.finish(scene))
            self.assertFalse(story.finish(scene))
            self.assertIsNone(story.clear_scene(2))
            self.assertIsNone(story.clear_scene(3))
            self.assertEqual(story.party, ("happidoh", "forty"))
            campaign.complete("depositos", 500)
            self.assertTrue(campaign.available("forte_aurenval"))
            self.assertTrue(story.finish(story.entry_scene(5)))
            self.assertIsNone(story.entry_scene(5))
            self.assertEqual(story.party, ("happidoh", "forty", "form"))
            campaign.complete("forte_aurenval", 500)
            story.finish(story.clear_scene(5))
            self.assertFalse(campaign.finished)
            self.assertIsNone(story.clear_scene(5))
            self.assertEqual(campaign.total_score, 2000)
            for stage,scene_id in ((10,"forte10"),(15,"forte15"),(20,"ending")):
                scene=story.clear_scene(stage)
                self.assertEqual(scene.id,scene_id)
                story.finish(scene)
                self.assertIsNone(story.clear_scene(stage))
            self.assertEqual(Campaign().story.party, ("happidoh",))

    def test_form_not_before_forty(self):
        story = StoryProgress()
        with self.assertRaises(ValueError):
            story.finish(FORM)
        self.assertEqual(story.party, ("happidoh",))
        self.assertFalse(story.seen)
