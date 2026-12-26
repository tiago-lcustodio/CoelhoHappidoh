"""Atlas e integração gráfica com SDL headless."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import tempfile
import unittest
from unittest.mock import patch
import pygame

from assets import AssetManager, SurfaceCache, configure_assets
from constants import CHAR_ORDER, HERO_ORDER, STAGE_INFO
from main import Game
from test_regressions import SilentSounds, unlock_test_party


class CacheTests(unittest.TestCase):
    def test_lru_does_not_grow_unbounded(self):
        c=SurfaceCache(2)
        self.assertEqual(c.get("a",lambda:1),1)
        c.get("b",lambda:2)
        self.assertEqual(c.get("a",lambda:0),1)
        c.get("c",lambda:3)
        self.assertEqual(list(c.items),["a","c"])
        self.assertEqual((c.hits,c.misses),(1,3))


class AssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((320,240))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_atlas_is_available_without_opt_in(self):
        a=AssetManager()
        self.assertFalse(a.errors)
        self.assertIsNotNone(a.atlas)
        self.assertEqual(a.region("torso").get_size(),(36,40))
        self.assertIs(a.region("torso"),a.region("torso"))
        self.assertEqual(set(a.actors), {"hero:"+cid for cid in HERO_ORDER} |
                         {"enemy:"+kind for kind in ("wolf","scorpion","nogard_scout",
                                                    "nogard_archer","nogard_guard","nogard_boss",
                                                    "nogard_lancer","nogard_heavy","nogard_cavalry")})
        self.assertEqual(a.hero("happidoh").get_size(),(144,122))
        self.assertIs(a.hero("happidoh",time_s=.001),a.hero("happidoh",time_s=.002))
        self.assertIs(a.enemy("wolf"),a.enemy("wolf"))

    def test_new_rigs_and_scenery(self):
        a=configure_assets(False)
        for actor, name in a.actors.items():
            rig = a.rigs[name]
            kind, cid = actor.split(":")
            for state, clip in rig.clips.items():
                for t in (0, clip["duration"]/2):
                    if kind == "hero":
                        right = a.hero(cid,1,state,t)
                        left = a.hero(cid,-1,state,t)
                    else:
                        right = a.enemy(cid,1,0,state,t)
                        left = a.enemy(cid,-1,0,state,t)
                    self.assertEqual(right.get_size(),(rig.size[0],round(rig.size[1]*1.32)) if cid=="liana" else rig.size)
                    self.assertGreater(right.get_bounding_rect().height,20)
                    self.assertEqual(pygame.image.tostring(left,"RGBA"),
                                     pygame.image.tostring(pygame.transform.flip(right,True,False),"RGBA"))
            if kind == "hero":
                self.assertEqual(a.hero_ground_y(cid),round(102*1.32) if cid=="liana" else 102)
                self.assertNotEqual(pygame.image.tostring(a.hero(cid,state="idle"),"RGBA"),
                                    pygame.image.tostring(a.hero(cid,state="idle_front"),"RGBA"))
                self.assertEqual(a.portrait(cid).get_size(),(52,52))
                self.assertEqual(a.scaled_hero(cid,1,"idle_front",0,(148,128)).get_size(),(148,128))
            else:
                self.assertEqual(a.enemy_ground_y(cid),rig.ground_y)
                self.assertGreater(rig.ground_y,0)
        import forest_art
        self.assertTrue(forest_art.available())
        surf=pygame.Surface((320,240),pygame.SRCALPHA)
        self.assertTrue(forest_art.draw_background(surf,100,2))
        surf.fill((0,0,0,0))
        rect=pygame.Rect(13,27,139,45)
        self.assertTrue(forest_art.draw_platform(surf,rect))
        self.assertTrue(rect.contains(surf.get_bounding_rect()))
        forest_art.draw_weather_fog(surf,.8,2)
        self.assertIs(a.scenery_region("oak",(90,140)),a.scenery_region("oak",(90,140)))

    def test_hero_body_types_and_gaits_are_distinct(self):
        a = AssetManager()
        heroes = ("happidoh", "form", "forty")
        rigs = [a.rigs[a.actors["hero:"+hero]] for hero in heroes]
        widths = [rig.part_scales["body"][0] for rig in rigs]
        self.assertLess(widths[0], widths[1])
        self.assertLess(widths[1], widths[2])
        self.assertLess(rigs[0].clips["walk"]["duration"], rigs[1].clips["walk"]["duration"])
        self.assertLess(rigs[1].clips["walk"]["duration"], rigs[2].clips["walk"]["duration"])
        for hero, rig in zip(heroes, rigs):
            self.assertEqual(rig.part_scales["dagger"], (1., 1.))
            for state in ("idle", "idle_front", "walk", "crouch_walk", "jump", "fall",
                          "attack", "block", "climb", "hang", "dash"):
                for i in range(11):
                    sprite = a.hero(hero, state=state, time_s=rig.clip(state)["duration"]*i/10)
                    bounds = sprite.get_bounding_rect()
                    self.assertGreater(bounds.top, 0, (hero, state))
                    self.assertLess(bounds.bottom, sprite.get_height(), (hero, state))
                    self.assertGreater(bounds.left, 0, (hero, state))
                    self.assertLess(bounds.right, sprite.get_width(), (hero, state))
            t = rig.clip("crouch_walk")["duration"]/2
            self.assertNotEqual(pygame.image.tobytes(a.hero(hero,state="crouch_walk"),"RGBA"),
                                pygame.image.tobytes(a.hero(hero,state="crouch_walk",time_s=t),"RGBA"))

    def test_portrait_aligned_art_and_follow_through(self):
        a = AssetManager()
        forty = a.rigs[a.actors["hero:forty"]]
        self.assertNotEqual(forty.bones["near_ear"]["region"], forty.bones["far_ear"]["region"])
        self.assertEqual(forty.state_regions["idle_front"]["near_ear"], "t_bent_ear")
        self.assertEqual(a.region("t_bent_ear").get_size(), (44,60))
        for hero in CHAR_ORDER:
            rig = a.rigs[a.actors["hero:"+hero]]
            self.assertEqual(len(rig.clips["walk"]["frames"]), 9)
            for state in ("walk","jump","fall","dash","land","guard_walk"):
                clip = rig.clips[state]
                a0 = a.hero(hero,state=state,time_s=0)
                a1 = a.hero(hero,state=state,time_s=clip["duration"]*.5)
                self.assertNotEqual(pygame.image.tobytes(a0,"RGBA"),
                                    pygame.image.tobytes(a1,"RGBA"),(hero,state))
                for i in range(21):
                    p = a.hero(hero,state=state,time_s=clip["duration"]*i/20)
                    b = p.get_bounding_rect()
                    self.assertGreater(b.top, 0, (hero,state,b))
                    self.assertLess(b.bottom, p.get_height(), (hero,state,b))
                    self.assertGreater(b.left, 0, (hero,state,b))
                    self.assertLess(b.right, p.get_width(), (hero,state,b))
            self.assertEqual(rig.ground_y, 102)

    def test_hero_three_quarter_projection(self):
        a = AssetManager()
        for hero, prefix in (("happidoh","h"),("form","f"),("forty","t")):
            rig = a.rigs[a.actors["hero:"+hero]]
            self.assertEqual(a.region(prefix+"_body_side").get_size(), a.region(prefix+"_body").get_size())
            self.assertLess(rig.order.index("far_upper"),rig.order.index("body"))
            self.assertGreater(rig.order.index("near_upper"),rig.order.index("body"))
            for state in ("idle","walk","land","jump","attack","guard_walk","climb"):
                self.assertEqual(rig.state_regions[state]["body"],prefix+"_body_side")
                for i in range(9):
                    t=rig.clip(state)["duration"]*i/8
                    local=rig.pose(state,t)
                    near=rig.bones["near_upper"]["offset"][0]+local["near_upper"][0]
                    far=rig.bones["far_upper"]["offset"][0]+local["far_upper"][0]
                    self.assertLess(near,far,(hero,state,t))
            for state in ("idle_front","victory"):
                self.assertNotIn("body",rig.state_regions[state])
                local=rig.pose(state,0)
                self.assertEqual(local["near_upper"][0],0)
            right=a.hero(hero,1,"idle",0)
            left=a.hero(hero,-1,"idle",0)
            self.assertEqual(pygame.image.tobytes(left,"RGBA"),
                             pygame.image.tobytes(pygame.transform.flip(right,True,False),"RGBA"))

    def test_organic_motion_all_actor_types_and_transitions(self):
        a = AssetManager()
        for actor, name in a.actors.items():
            rig = a.rigs[name]
            state = "walk" if actor.startswith("hero:") else "patrol"
            duration = rig.clip(state)["duration"]
            poses = [rig.world_pose(state,duration*i/8) for i in range(8)]
            self.assertGreater(max(p["body"][1] for p in poses)-min(p["body"][1] for p in poses),1)
            self.assertGreater(max(p["body"][2] for p in poses)-min(p["body"][2] for p in poses),2)
            if "head" in rig.bones:
                self.assertGreater(len(set(p["head"] for p in poses)),3)
            self.assertIn(state+"_start",rig.clips)
            # End of the entrance clip matches exactly the ongoing gait.
            from organic_motion import START_TIME
            for bone,p in rig.pose(state,START_TIME).items():
                for x,y in zip(p,rig.pose(state+"_start",START_TIME)[bone]):
                    self.assertAlmostEqual(x,y,places=5)
            if actor.startswith("hero:"):
                self.assertIn("walk_stop_0",rig.clips)
            else:
                self.assertIn("chase",rig.clips)
        for actor in ("wolf","scorpion","nogard_cavalry"):
            rig=a.rigs[a.actors["enemy:"+actor]]
            key={"wolf":"tail","scorpion":"tail3","nogard_cavalry":"rider"}[actor]
            self.assertNotEqual(rig.pose("patrol",0)[key],rig.pose("patrol",.15)[key])

    def test_sprite_cache_isolated_bounded_and_mirror_reused(self):
        a = AssetManager()
        with patch.object(a,"_rig_sprite",wraps=a._rig_sprite) as render:
            r=a.hero("happidoh",1,"walk",.1)
            l=a.hero("happidoh",-1,"walk",.1)
            self.assertEqual(render.call_count,1)
            self.assertEqual(pygame.image.tobytes(l,"RGBA"),
                             pygame.image.tobytes(pygame.transform.flip(r,True,False),"RGBA"))
            self.assertIs(a.hero("happidoh",-1,"walk",.1),l)
        for i in range(150):
            for kind in ("wolf","nogard_heavy","nogard_cavalry"):
                a.enemy(kind,(-1)**i,0,("patrol","attack","guard")[i%3],i/30)
        self.assertIs(a.hero("happidoh",1,"walk",.1),r)
        caches=(a.cache,a.hero_cache,a.enemy_cache,a.part_cache)
        self.assertEqual(sum(c.max_bytes for c in caches),24*1024*1024)
        for c in caches:
            self.assertLessEqual(c.bytes,c.max_bytes)
            self.assertLessEqual(len(c.items),c.capacity)

    def test_game_profiles_are_local_cached_and_preserve_gameplay_sprites(self):
        a=AssetManager()
        for hero in HERO_ORDER:
            before=pygame.image.tobytes(a.hero(hero),"RGBA")
            full=a.profile(hero,(240,250))
            small=a.portrait(hero,52)
            self.assertIs(full,a.profile(hero,(240,250)))
            self.assertIs(small,a.portrait(hero,52))
            self.assertIsNotNone(a._profiles[hero])
            self.assertEqual(full.get_size(),(240,250))
            self.assertEqual(full.get_bounding_rect().size,(167,250))
            self.assertEqual(small.get_size(),(52,52))
            self.assertNotEqual(pygame.image.tobytes(small,"RGBA"),
                                pygame.image.tobytes(a._sprite_portrait(hero,52),"RGBA"))
            self.assertEqual(before,pygame.image.tobytes(a.hero(hero),"RGBA"))
        with tempfile.TemporaryDirectory() as directory:
            fallback=AssetManager(directory)
            self.assertEqual(fallback.portrait("form").get_size(),(52,52))
            self.assertEqual(fallback.profile("form",(240,250)).get_size(),(240,250))

    def test_missing_asset_directory_falls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=AssetManager(tmp,preview=True)
            self.assertTrue(a.errors)
            self.assertIsNone(a.atlas)
            self.assertIsNone(a.scenery)
            self.assertIsNone(a.region("missing"))
            self.assertEqual(a.hero("form").get_size(),(112,98))
            self.assertGreater(a.enemy("wolf").get_width(),0)

    def test_all_demo_poses_render_and_flip(self):
        a=AssetManager(preview=True)
        self.assertIn("hero:happidoh",a.actors)
        for state in a.rigs["prototype_oleake"].clips:
            right=a.hero("happidoh",1,state,.06)
            left=a.hero("happidoh",-1,state,.06)
            self.assertEqual(right.get_size(),(112,98))
            self.assertGreater(right.get_bounding_rect().width,10)
            self.assertEqual(pygame.image.tostring(left,"RGBA"),
                             pygame.image.tostring(pygame.transform.flip(right,True,False),"RGBA"))
        self.assertNotEqual(pygame.image.tostring(a.hero("happidoh",1,"attack",0),"RGBA"),
                            pygame.image.tostring(a.hero("happidoh",1,"attack",.07),"RGBA"))
        self.assertEqual(a.portrait("happidoh").get_size(),(52,52))
        self.assertEqual(a.scaled_hero("happidoh",1,"idle",0,(140,122)).get_size(),(140,122))
        self.assertEqual(a.hero("forty").get_size(),(144,122))

    def test_preview_smoke_preserves_gameplay(self):
        with patch("main.SoundManager",return_value=SilentSounds()):
            g=Game(art_preview=True)
        unlock_test_party(g)
        g.draw_title()
        g.draw_select()
        for idx in range(len(STAGE_INFO)):
            g.stage_idx=idx
            for hero in range(len(CHAR_ORDER)):
                g.selected_char_idx=hero
                g.start_stage()
                self.assertEqual(g.player.rect.width,40)
                for _ in range(3):
                    g.update(1/60)
                g.draw_play()
        configure_assets(False)
