"""Acampamentos, recursos individuais, assistência e persistência."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import pygame
from constants import CHAR_ORDER, STAGE_INFO
from entities import Player, Enemy
from exploration import position
from levels import build_level
from main import Game
from party import SUPPORT, SUPPORT_XP, PARTICIPATION_XP, COOP_COINS, in_camp, camp_zone
from savegame import snapshot,restore,SaveStore
from journey import totals
from test_regressions import SilentSounds,unlock_test_party

class CampGeometry(unittest.TestCase):
    def test_clear_safe_zone_in_all_stages_and_legacy(self):
        for meta in STAGE_INFO:
            for legacy in (False,True):
                for seed in (1,786,999):
                    l=build_level(meta["id"],seed,legacy=legacy)
                    z=camp_zone(l)
                    cp=l["checkpoint"]
                    self.assertTrue(z.colliderect(cp))
                    self.assertGreater(z.left,l["width"]*.40)
                    self.assertLess(z.left,l["width"]*.78)
                    self.assertFalse(any(z.colliderect(p) for p in l["platforms"]))
                    for hero in CHAR_ORDER:
                        p=Player(hero,0,0)
                        position(p,z.centerx,z.bottom)
                        self.assertTrue(in_camp(l,p))
                        self.assertFalse(any(p.rect.colliderect(e.rect) for e in l["enemies"]))

class PartyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        with patch("main.SoundManager",return_value=SilentSounds()):
            self.g=Game(save_path=Path(self.tmp.name)/"campaign.json")
        self.g.campaign.seed=786
        self.g.start_stage()
        pygame.event.clear()

    def tearDown(self):
        pygame.quit()
        self.tmp.cleanup()

    def press(self,k):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=k,mod=0))
        self.g.handle_events()

    def go_camp(self):
        g=self.g
        z=camp_zone(g.level)
        position(g.player,z.centerx,z.bottom)
        g.player.on_ground=True
        self.press(pygame.K_r)
        self.assertEqual(g.state,"CAMP")

    def safe_ground(self):
        g=self.g
        gr=g.level["ground"][0]
        position(g.player,gr.left+110,gr.top)
        g.player.on_ground=True
        g.player.safe_camp=False
        g.level["enemies"]=[]
        g.level["pickups"]=[]

    def test_solo_before_recruit_no_swap_or_assists(self):
        g=self.g
        self.safe_ground()
        self.assertFalse(g.call_support(0))
        self.assertFalse(g.open_camp())
        self.go_camp()
        self.assertTrue(g.level["checkpoint_active"])
        self.assertFalse(g.swap_camp("forty"))
        self.press(pygame.K_RIGHT)
        self.press(pygame.K_RETURN)
        self.assertEqual(g.player.char_id,"happidoh")
        g.camp_view.draw(g.screen,g.campaign,g.player,g.party_session,g.camp_focus,g.camp_lines)
        self.press(pygame.K_ESCAPE)
        self.assertEqual(g.state,"PLAY")

    def test_swaps_preserve_individual_resources_and_world(self):
        g=self.g;unlock_test_party(g)
        g.player.hp-=33;g.player.stamina-=42
        g.player.score=840;g.player.scrolls=5
        g.player.secondary_cd=.9
        self.go_camp()
        level=g.level;checkpoint=g.checkpoint_snapshot["level"]
        g.cycle_camp(1)
        self.press(pygame.K_t)
        self.assertTrue(g.camp_lines)
        self.assertTrue(g.campaign.inventory.claimed(1,"camp:talk:happidoh:forty"))
        self.press(pygame.K_RETURN)
        self.assertEqual(g.player.char_id,"forty")
        self.assertEqual(g.player.hp,g.player.max_hp)
        self.assertEqual(g.player.score,840)
        self.assertEqual(g.player.scrolls,5)
        g.player.hp-=51;g.player.stamina-=20
        self.assertTrue(g.swap_camp("happidoh"))
        self.assertEqual(g.player.hp,g.player.max_hp-33)
        self.assertEqual(g.player.stamina,g.player.max_stamina-42)
        self.assertEqual(g.player.secondary_cd,.9)
        self.assertTrue(g.swap_camp("forty"))
        self.assertEqual(g.player.hp,g.player.max_hp-51)
        self.assertEqual(g.player.stamina,g.player.max_stamina-20)
        self.assertIs(g.level,level)
        self.assertIs(g.checkpoint_snapshot["level"],checkpoint)
        self.assertEqual(g.campaign.journey.attempts,1)
        g.camp_view.draw(g.screen,g.campaign,g.player,g.party_session,g.camp_focus,g.camp_lines)
        loaded=SaveStore(g.save_store.path).load()[0]
        self.assertEqual(loaded[1],"forty")
        self.assertTrue(loaded[0].inventory.claimed(1,"camp:talk:happidoh:forty"))
        self.assertFalse(g.call_support(0))
        self.press(pygame.K_ESCAPE)
        g.player.hp=0
        g.state="GAME_OVER"
        self.press(pygame.K_RETURN)
        self.assertEqual(g.player.char_id,"forty")
        self.assertEqual(g.player.hp,g.player.max_hp)
        self.assertTrue(in_camp(g.level,g.player))
        self.assertEqual(g.party_session.resources("happidoh",g.campaign,g.player)[0],g.campaign.progress.stats("happidoh")["hp"]-33)

    def test_shield_cost_timing_and_reward(self):
        g=self.g;unlock_test_party(g);self.safe_ground()
        self.assertEqual(g.support_slots(),("forty","form"))
        p=g.player
        self.press(pygame.K_3)
        self.assertGreater(p.assist_guard,0)
        self.assertEqual(p.stamina,p.max_stamina-SUPPORT["forty"].cost)
        self.assertFalse(g.call_support(0))
        self.assertFalse(g.call_support(1)) # common cooldown
        self.assertEqual(g.campaign.progress.xp("forty"),0)
        old=p.hp
        self.assertTrue(p.take_damage(30,g.sounds,p.rect.centerx+80))
        self.assertLess(old-p.hp,12)
        self.assertEqual(p.assist_guard,0)
        g.update(1/60)
        self.assertEqual(g.campaign.progress.xp("forty"),SUPPORT_XP)
        g.credit_support("forty")
        self.assertEqual(g.campaign.progress.xp("forty"),SUPPORT_XP)
        g.party_session.tick(20)
        p.stamina=p.max_stamina;p.on_ground=True
        self.assertTrue(g.call_support(0))
        p.invuln=0
        p.take_damage(5,g.sounds,blockable=False)
        self.assertGreater(p.assist_guard,0)
        self.assertFalse(p.assist_guard_used)
        self.assertFalse(g.call_support(1))
        g.party_session.tick(20)
        p.stamina=1
        self.assertFalse(g.call_support(1))

    def test_projectile_support_hits_wall_and_awards_only_on_contact(self):
        g=self.g;unlock_test_party(g);self.safe_ground()
        p=g.player;p.facing=1
        self.press(pygame.K_4)
        self.assertEqual(g.projectiles[0].support_hero,"form")
        self.assertEqual(g.campaign.progress.xp("form"),0)
        wall=pygame.Rect(p.rect.right+20,p.rect.top,12,72)
        g.level["platforms"].append(wall)
        for _ in range(8):g.update(1/60)
        self.assertEqual(g.projectiles,[])
        self.assertEqual(g.campaign.progress.xp("form"),0)
        g.level["platforms"].remove(wall)
        g.party_session.tick(20)
        p.stamina=p.max_stamina;p.on_ground=True
        en=Enemy("nogard_scout",p.rect.right+68,p.rect.bottom-64,p.rect.right+68,p.rect.right+125)
        en.xp_key="enemy:test";g.level["enemies"]=[en]
        self.assertTrue(g.call_support(1))
        for _ in range(35):g.update(1/60)
        self.assertEqual(g.campaign.progress.xp("form"),SUPPORT_XP)
        self.assertTrue("form" in g.party_session.supported)
        self.assertLess(en.hp,en.max_hp)

    def test_cooperative_reward_once_and_specialization_clear(self):
        g=self.g;unlock_test_party(g)
        g.award_xp("test:happidoh",20)
        self.go_camp();g.swap_camp("forty");g.close_camp()
        g.award_xp("test:forty",20)
        self.safe_ground()
        self.assertEqual(g.support_slots(),("happidoh","form"))
        g.credit_support("happidoh")
        coins=g.campaign.inventory.coins
        g.credit_cooperation()
        self.assertEqual(g.campaign.inventory.coins,coins+COOP_COINS)
        self.assertEqual(g.campaign.progress.xp("happidoh"),20+SUPPORT_XP+PARTICIPATION_XP)
        g.credit_cooperation()
        self.assertEqual(g.campaign.inventory.coins,coins+COOP_COINS)
        self.assertNotIn((1,"clear"),g.campaign.progress._claimed["happidoh"])
        g.begin_stage_clear()
        self.assertIn((1,"clear"),g.campaign.progress._claimed["forty"])
        loaded=restore(snapshot(g.campaign,"forty"))[0]
        self.assertTrue(loaded.inventory.claimed(1,"support:cooperation"))
        self.assertEqual(totals(loaded)["cooperative_stages"],1)
        self.assertEqual(totals(loaded)["support_stages"],1)
        self.assertEqual(loaded.progress.xp("happidoh"),g.campaign.progress.xp("happidoh"))
        g.start_stage(False)
        self.assertFalse(g.party_session.supported)
        self.assertEqual(g.party_session.shared_cd,0)
        self.assertEqual(g.player.hp,g.player.max_hp)
