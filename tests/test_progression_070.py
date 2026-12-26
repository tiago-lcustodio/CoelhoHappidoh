import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from unittest.mock import patch
from collections import defaultdict
import pygame
from main import Game
from campaign import Campaign
from crafting import *
from equipment_view import options,equip
from savegame import snapshot,restore
from entities import Player,Projectile
from test_regressions import SilentSounds,unlock_test_party
from forge_view import rows,draw

class Progression070(unittest.TestCase):
    def rich(self):
        c=Campaign();i=c.inventory;i.coins=10000
        for k in i.goods:i.goods[k]=100
        return c,i

    def test_atomic_upgrade_and_save_migration_all_types(self):
        c,i=self.rich();h="happidoh"
        self.assertFalse(upgrade(i,h,"h_bow",c.story.party)[0])
        for k in ("weapon","armor","charm"):i.buy(k,h,c.story.party)
        i.mark(4,"gear:h_bow");i.mark(7,"gear:h_boots")
        for key in owned_keys(i,h):
            for n in range(MAX_RANK):
                self.assertTrue(upgrade(i,h,key,c.story.party)[0],key)
            before=(i.coins,dict(i.goods))
            self.assertFalse(upgrade(i,h,key,c.story.party)[0]);self.assertEqual(before,(i.coins,i.goods))
        self.assertTrue(cook(i,"bandage")[0])
        self.assertTrue(upgrade_supply(i,"bandage")[0]);self.assertEqual(i.use("bandage",0,100),50)
        c.control_scheme="classic";loaded=restore(snapshot(c,h))[0]
        self.assertEqual(loaded.inventory.upgrades,i.upgrades);self.assertEqual(loaded.inventory.supply_levels,i.supply_levels);self.assertEqual(loaded.control_scheme,"classic")
        old=snapshot(c,h);old["inventory"].pop("upgrades");old["inventory"].pop("supply_levels");old["settings"].pop("controls")
        self.assertEqual(restore(old)[0].control_scheme,"modern")
        i.coins=0;before=dict(i.goods);self.assertFalse(cook(i,"tonic")[0]);self.assertEqual(before,i.goods)

    def test_techniques_ultimate_and_sword(self):
        c,i=self.rich()
        for hero,skills in CLASS_SECRETS.items():
            for sid,secret,_ in skills:i.mark(sid,"chest:"+secret)
            p=Player(hero,100,100,bonuses=i.stat_bonuses(hero),loadout=i.loadout(hero))
            self.assertTrue(p.cfg["ultimate_unlocked"])
            if hero=="happidoh":self.assertEqual(p.cfg["max_jumps"],3)
            shots=[];self.assertTrue(p.try_ultimate(shots,SilentSounds()))
            self.assertGreater(len(shots),0);self.assertGreater(p.ultimate_cd,0)
            self.assertFalse(p.try_ultimate(shots,SilentSounds()))
        i.mark(23,"gear:t_blade")
        party=("happidoh","forty","form")
        for _ in range(3):self.assertTrue(upgrade(i,"forty","t_blade",party)[0])
        p=Player("forty",100,100,bonuses=i.stat_bonuses("forty"),loadout=i.loadout("forty"))
        self.assertTrue(p.cfg["projectile_parry"]);p.blocking=True
        pr=Projectile(p.rect.right-1,p.rect.centery,-7,0,30,False)
        self.assertTrue(p.parry_projectile(pr,SilentSounds()));self.assertEqual(p.hp,p.max_hp)
        pr2=Projectile(p.rect.left+1,p.rect.centery,7,0,30,False)
        self.assertFalse(p.parry_projectile(pr2,SilentSounds()))

    def test_controls_and_forge(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.start_stage();p=g.player;p.safe_camp=False
            def press(k):
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=k,mod=0));g.handle_events()
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=3,pos=(0,0)));g.handle_events()
            self.assertGreater(p.secondary_cd,0)
            p.attack_active=p.attack_timer=p.secondary_cd=0;p.stamina=p.max_stamina
            press(pygame.K_e);self.assertGreater(p.dash_cd,0)
            g.state="PAUSE";g.pause_idx=3;press(pygame.K_RETURN);self.assertEqual(p.control_scheme,"classic")
            g.state="MAP";g.open_loadout();press(pygame.K_k);self.assertEqual(g.state,"FORGE")
            inv=g.campaign.inventory;inv.coins=1000;inv.goods["herbs"]=10
            old=inv.supplies["bandage"];press(pygame.K_RETURN);self.assertEqual(inv.supplies["bandage"],old+1)
            draw(g.screen,g.campaign,g.loadout_hero,g.forge_idx,g.forge_message,g.f_ui,g.f_sm)
            press(pygame.K_ESCAPE);self.assertEqual(g.state,"LOADOUT")
        finally:pygame.quit()

    def test_surplus_and_consumable_cooldown(self):
        with patch("main.SoundManager",return_value=SilentSounds()):g=Game()
        try:
            g.start_stage();i=g.campaign.inventory;i.supplies["bandage"]=7
            old=i.goods["herbs"];g.collect_resource("pickup:test","bandage",1,0,0)
            self.assertEqual(i.supplies["bandage"],7);self.assertEqual(i.goods["herbs"],old+1)
            g.player.hp-=50
            self.assertTrue(g.use_supply("bandage"));g.player.hp-=20
            self.assertFalse(g.use_supply("bandage"))
        finally:pygame.quit()
