"""Validação sem SDL da planta procedural e das sementes de campanha."""
import unittest
from campaign import Campaign
from stage_catalog import STAGES
from stage_layout import (make_layout,TUNNEL_NAMES,LEVEL_WIDTH,LOWER_Y,DECK_DEPTH,
                          MAX_GAP,MAX_STEP,MAX_ESCARPMENT,MAX_CLIFF,MIN_HEADROOM,TUNNEL_DEPTH,TUNNEL_STEP,base_layout)


class LayoutTests(unittest.TestCase):
    def test_reproducible_and_diverse(self):
        for stage,theme in ((s.id,s.theme) for s in STAGES):
            a = make_layout(stage,theme,10)
            self.assertEqual(a, make_layout(stage,theme,10))
            self.assertNotEqual(a, make_layout(stage,theme,11))
            self.assertGreater(len({seg.kind for seg in a}), 3)

    def test_geometry_many_seeds(self):
        for stage,theme in ((s.id,s.theme) for s in STAGES):
            for seed in range(100):
                layout = make_layout(stage,theme,seed)
                self.assertEqual(layout[0].x,0)
                self.assertEqual(layout[-1].right,LEVEL_WIDTH)
                self.assertGreater(layout[-1].width,920)
                self.assertTrue(any(seg.lift for seg in layout))
                self.assertIn("bridge",{seg.kind for seg in layout})
                self.assertIn("lookout",{seg.kind for seg in layout})
                for a,b in zip(layout,layout[1:]):
                    self.assertEqual(a.right+a.gap,b.x)
                    self.assertLessEqual(a.gap,MAX_GAP)
                    self.assertLessEqual(abs(a.y-b.y),MAX_CLIFF if stage not in (22,23) else MAX_ESCARPMENT)
                    if abs(a.y-b.y)>MAX_STEP:
                        self.assertFalse(a.lift)
                        self.assertNotIn("tunnel",(a.kind,b.kind))
                tunnels=[seg for seg in layout if seg.kind=="tunnel"]
                self.assertEqual(len(tunnels), 1 if stage<3 else 2 if stage<11 else 3)
                for t in tunnels:
                    prev=layout[t.index-1]
                    self.assertFalse(prev.lift or t.lift)
                    self.assertLessEqual(abs(prev.y-t.y),TUNNEL_STEP)
                    self.assertLessEqual(abs(layout[t.index+1].y-t.y),TUNNEL_STEP)
                    self.assertGreaterEqual(min(prev.gap,t.gap)-42, 40)
                    self.assertGreaterEqual(TUNNEL_DEPTH-DECK_DEPTH,MIN_HEADROOM)

    def test_topography_and_existing_module_identity(self):
        for seed in range(100):
            for s in STAGES:
                a=make_layout(s.id,s.theme,seed)
                old=base_layout(s.id,s.theme,seed)
                self.assertEqual([(r.index,r.x,r.width,r.gap,r.kind,r.lift) for r in a],
                                 [(r.index,r.x,r.width,r.gap,r.kind,r.lift) for r in old])
                self.assertTrue(any(r.y>l.y for l,r in zip(a,a[1:])))
                self.assertTrue(any(r.y<l.y for l,r in zip(a,a[1:])))
        early=[make_layout(s.id,s.theme,786) for s in STAGES[:5]]
        late=[make_layout(s.id,s.theme,786) for s in STAGES[15:20]]
        relief=lambda a:max(r.y for r in a)-min(r.y for r in a)
        self.assertTrue(all(relief(a)>=300 for a in early))
        self.assertGreater(sum(map(relief,late)),1200)
        self.assertTrue(all(min(r.width for r in a)<500 for a in early))
        self.assertEqual(len({tuple(r.width//150 for r in a) for a in early}),len(early))
        for stage in (22,23):
            self.assertLessEqual(relief(make_layout(stage,"ships",786)),80)

    def test_campaign_seed_stable_per_stage(self):
        c=Campaign(seed=786)
        self.assertEqual(c.seed_for_stage(3),Campaign(seed=786).seed_for_stage(3))
        self.assertNotEqual(c.seed_for_stage(3),c.seed_for_stage(4))
        self.assertNotEqual(c.seed_for_stage(3),Campaign(seed=787).seed_for_stage(3))
        seed=c.seed_for_stage(1)
        c.complete("aurenval",500)
        self.assertEqual(c.seed_for_stage(1),seed)
