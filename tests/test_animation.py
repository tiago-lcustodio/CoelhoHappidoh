"""Matemática dos rigs: executável mesmo sem Pygame."""
import json
from pathlib import Path
import unittest
from copy import deepcopy

from animation import Rig

DATA = json.loads((Path(__file__).resolve().parents[1] / "art/atlas.json").read_text())
DEMO = DATA["rigs"]["prototype_oleake"]


class RigTests(unittest.TestCase):
    def test_interpolation_and_loop(self):
        rig = Rig(DEMO)
        self.assertEqual(rig.pose("idle",0),rig.pose("idle",2))
        halfway = rig.pose("idle",.5)
        self.assertAlmostEqual(halfway["body"][1],-.5)
        self.assertEqual(rig.pose("attack",999),rig.pose("attack",.16))
        self.assertEqual(rig.pose("unknown",.4),rig.pose("idle",.4))

    def test_parent_rotation_moves_children(self):
        rig = Rig({
            "size":[100,100],
            "bones":{
                "parent":{"region":"a","offset":[20,20],"pivot":[0,0]},
                "child":{"region":"b","parent":"parent","offset":[10,0],"pivot":[0,0]},
            },
            "draw_order":["child","parent"],
            "clips":{"idle":{"duration":1,"frames":[
                {"t":0,"pose":{"parent":[0,0,90]}},
                {"t":1,"pose":{"parent":[0,0,90]}}
            ]}}
        })
        x,y,angle = rig.world_pose("idle",.7)["child"]
        self.assertAlmostEqual(x,20)
        self.assertAlmostEqual(y,10)
        self.assertEqual(angle,90)

    def test_cyclic_rig_rejected(self):
        data = deepcopy(DEMO)
        data["bones"]["body"]["parent"] = "head"
        with self.assertRaises(ValueError):
            Rig(data)

    def test_all_gameplay_poses_resolve(self):
        for name,data in DATA["rigs"].items():
            rig=Rig(data)
            for state,clip in rig.clips.items():
                for t in (0,clip["duration"]/2,clip["duration"]):
                    self.assertEqual(set(rig.world_pose(state,t)),set(rig.bones), (name,state))
            for mapping in rig.state_regions.values():
                self.assertTrue(all(r in DATA["regions"] for r in mapping.values()))
