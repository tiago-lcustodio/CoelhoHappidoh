"""Regressões do arsenal 0.91: escolha real, técnicas e saves."""
import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
from collections import Counter,defaultdict
import pygame
from campaign import Campaign
from constants import HERO_ORDER
from hero_gear import FIELD_ADDITIONS,BY_ID,select,enabled,owned,group_choice
from equipment_view import options,equip,slot_row
from entities import Player,Enemy
from crafting import active_keys,improvement,MAX_RANK
from savegame import snapshot,restore
from test_regressions import SilentSounds

class RPG091(unittest.TestCase):
    def mark(self,inv,*ids):
        for key in ids:
            g=BY_ID[key];inv.mark(g.stage,g.event)

    def test_slot_conflicts_and_save(self):
        c=Campaign();i=c.inventory;h="happidoh";i.coins=2000
        i.buy("weapon",h,c.story.party);i.buy("armor",h,c.story.party)
        self.mark(i,"h_bow","h_cloak","h_wind","h_ring","h_crest")
        select(i,h,"primary","h_bow")
        self.assertNotIn("weapon",active_keys(i,h))
        self.assertEqual(i.stat_bonuses(h)["attack_dmg"],2)
        self.assertEqual(i.gear_sale_status(h,"weapon"),"Guardado")
        self.assertEqual(group_choice(i,h,"armor").id,"h_wind")
        self.assertEqual(group_choice(i,h,"charm").id,"h_crest")
        for key in ("h_cloak","armor","h_wind","h_ring"):
            self.assertTrue(equip(i,h,next(r for r in options(i,h) if r[1]==key)))
        self.assertEqual(slot_row(i,h,"hp")[2],"Manto das Correntes")
        self.assertEqual(slot_row(i,h,"stamina")[2],"Anel do vento")
        j=restore(snapshot(c,h))[0].inventory
        self.assertEqual(j.stats(h,c.progress.stats(h)),i.stats(h,c.progress.stats(h)))
        self.assertTrue(j.sell_equipment(h,"weapon",c.story.party)[0])
        self.assertNotIn("weapon",j.equipment[h])
        self.assertNotIn("weapon",j.owned_catalog(h))

    def player_for(self,key):
        g=BY_ID[key];i=Campaign().inventory;self.mark(i,key)
        select(i,g.hero,"secondary",key)
        p=Player(g.hero,100,100,bonuses=i.stat_bonuses(g.hero),loadout=i.loadout(g.hero))
        return p,g

    def release(self,p,shots):
        if p.bow_elapsed is not None:
            from bow_motion import RELEASE
            for _ in range(RELEASE):
                p.update(1/60,defaultdict(bool),(False,)*3,[],[],[],0,SilentSounds(),shots)

    def test_every_hero_two_new_selectable_techniques(self):
        skills=[g for g in FIELD_ADDITIONS if "secondary_style" in dict(g.profile)]
        self.assertEqual(Counter(g.hero for g in skills),dict.fromkeys(HERO_ORDER,2))
        for g in skills:
            p,_=self.player_for(g.id);projectiles=[]
            self.assertTrue(p.try_secondary(projectiles,SilentSounds()),g.id)
            self.assertEqual(p.cfg["secondary_name"],g.name)
            self.assertFalse(p.try_secondary(projectiles,SilentSounds()))
            self.release(p,projectiles)
            self.assertEqual(bool(projectiles),p.attack_ranged())
            self.assertGreater(improvement(g.id)["secondary_mult"],0)
            self.assertLess(p.stamina,p.max_stamina)

    def test_spin_hits_both_sides_once(self):
        p,_=self.player_for("n_spin");s=SilentSounds()
        p.try_secondary([],s)
        p.update(1/60,defaultdict(bool),(False,)*3,[],[],[],0,s,[])
        self.assertIsNotNone(p.melee_hitbox)
        east=Enemy("wolf",p.rect.right+25,p.rect.top,0,500)
        west=Enemy("wolf",p.rect.left-65,p.rect.top,0,500)
        self.assertTrue(p.claim_melee_hit(east));self.assertTrue(p.claim_melee_hit(west))
        self.assertFalse(p.claim_melee_hit(east))

    def test_ricochet_frost_precision_and_guard(self):
        p,_=self.player_for("h_ricochet");ps=[];p.try_secondary(ps,SilentSounds());self.release(p,ps)
        a=ps[0];wall=pygame.Rect(a.rect.right+1,a.rect.y-40,20,80)
        a.update(1/60,[wall]);self.assertLess(a.vx,0);self.assertEqual(a.bounces,0)
        self.assertGreater(a.life,0)
        p,_=self.player_for("l_precision");ps=[];p.try_secondary(ps,SilentSounds());self.release(p,ps)
        self.assertEqual(ps[0].hits_left,3)
        p,_=self.player_for("f_frost");ps=[];p.try_secondary(ps,SilentSounds())
        self.assertGreater(ps[0].slow_seconds,0)
        p.rect.x=2000
        a=Enemy("nogard_guard",100,100,0,5000);b=Enemy("nogard_guard",100,100,0,5000)
        a.facing=b.facing=1;a.slow_timer=2
        a.update(1/60,p,[],SilentSounds());b.update(1/60,p,[],SilentSounds())
        self.assertLess(abs(a.pos_x-100),abs(b.pos_x-100))
        a=Enemy("nogard_guard",100,100,0,500);b=Enemy("nogard_guard",100,100,0,500)
        a.ai_state=b.ai_state="guard";a.facing=b.facing=-1
        a.take_damage(20,1);b.take_damage(20,1,break_guard=True)
        self.assertLess(b.hp,a.hp)

    def test_all_new_physical_gear_forgeable_and_real_slots(self):
        c=Campaign();i=c.inventory
        for g in FIELD_ADDITIONS:
            self.mark(i,g.id)
            self.assertIn(g,owned(i,g.hero))
            self.assertTrue(any(improvement(g.id).values()))
        for h in HERO_ORDER:
            for _,v in i.stats(h,c.progress.stats(h)).items():
                if isinstance(v,(float,int)):self.assertTrue(v==v)
