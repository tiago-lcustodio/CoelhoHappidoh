"""Sincronização visual do apoio e limites da animação."""
import math
import os
import unittest
from collections import defaultdict
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame
from locomotion import advance_phase,foot_path,gait_spec,GAITS
from assets import AssetManager
from animation import rotate_offset
from entities import Player,Enemy,contact_shadow
from constants import CHARACTERS,CHAR_ORDER
from test_regressions import SilentSounds


class LocomotionTests(unittest.TestCase):
    def test_foot_target_stays_planted(self):
        for actor in GAITS:
            d,stance,lift=gait_spec(actor,"walk")
            for facing in (-1,1):
                phase=stance*.15
                x,y=foot_path(phase,d,stance,lift)
                dx=d*stance*.35*facing
                next_phase=advance_phase(actor,"walk",phase,dx,facing,facing)
                nx,ny=foot_path(next_phase,d,stance,lift)
                self.assertAlmostEqual(x*facing,dx+nx*facing)
                self.assertEqual((y,ny),(0,0))
            self.assertLess(foot_path((1+stance)/2,d,stance,lift)[1],0)
            p=advance_phase(actor,"walk",.2,0,-1,1)
            from nogard_motion import FOOT_SOLDIERS
            self.assertAlmostEqual(p,stance-.2 if actor in FOOT_SOLDIERS else .3)

    def test_hero_sole_reaches_ground(self):
        a=AssetManager()
        for actor in ("happidoh","neria","form","forty","liana"):
            rig=a.rigs[a.actors["hero:"+actor]]
            for i in range(64):
                p=i/64
                pose=rig.world_pose("walk",p*rig.clip("walk")["duration"])
                soles=[]
                offsets=[]
                for side in ("near","far"):
                    x,y,angle=pose[side+"_boot"]
                    length=19.5*rig.part_scales[side+"_boot"][1]
                    ox,oy=rotate_offset(0,length,angle)
                    soles.append(y+oy)
                    offsets.append(x+ox-pose[side+"_thigh"][0])
                # A sola mais baixa continua no chão e os pés alternam
                # para frente/trás em relação aos respectivos quadris.
                self.assertAlmostEqual(max(soles),rig.ground_y-1,delta=.5)
                self.assertAlmostEqual(sum(offsets),0,delta=1.5)
                self.assertLessEqual(abs(offsets[0]),16.1)
    def test_upright_walk_is_distinct_from_crouch(self):
        a=AssetManager()
        for actor in ("happidoh","neria","form","forty","liana"):
            rig=a.rigs[a.actors["hero:"+actor]]
            walk=[rig.pose("walk",rig.clip("walk")["duration"]*i/64) for i in range(64)]
            crouch=[rig.pose("crouch_walk",rig.clip("crouch_walk")["duration"]*i/64) for i in range(64)]
            # Deve sempre existir uma perna de apoio/retorno quase estendida.
            for p in walk:
                self.assertLess(min(abs(p["near_boot"][2]),abs(p["far_boot"][2])),30,actor)
                # Nenhum joelho retorna à flexão extrema de agachamento.
                self.assertLessEqual(max(abs(p["near_boot"][2]),abs(p["far_boot"][2])),25.01,actor)
                self.assertLess(abs(p["body"][2]),11,actor)
            walk_mean=sum(p["body"][1] for p in walk)/len(walk)
            crouch_mean=sum(p["body"][1] for p in crouch)/len(crouch)
            self.assertGreater(crouch_mean-walk_mean,5,actor)
            self.assertGreater(max(min(abs(p["near_boot"][2]),abs(p["far_boot"][2])) for p in crouch),65,actor)

    def test_nogard_walk_support_and_sampling(self):
        from nogard_motion import FOOT_SOLDIERS,shin_length
        a=AssetManager()
        for actor in FOOT_SOLDIERS:
            rig=a.rigs[a.actors["enemy:"+actor]]
            for state in ("patrol","chase","retreat","guard_walk"):
                duration=rig.clip(state)["duration"]
                frames=set()
                for i in range(48):
                    t=duration*i/48
                    world=rig.world_pose(state,t)
                    soles=[]
                    for side in ("near","far"):
                        key=side+"_boot"
                        x,y,angle=world[key]
                        _,dy=rotate_offset(0,shin_length(actor)*rig.part_scales[key][1],angle)
                        soles.append(y+dy)
                    self.assertAlmostEqual(max(soles),rig.ground_y-1,delta=.5)
                    frames.add(a._enemy_frame(rig,state,t)[1])
                self.assertEqual(len(frames),24)
        for actor in ("wolf","nogard_cavalry"):
            rig=a.rigs[a.actors["enemy:"+actor]]
            t=rig.clip("patrol")["duration"]
            self.assertEqual(len({a._enemy_frame(rig,"patrol",t*i/56)[1] for i in range(56)}),14)

    def test_walk_has_more_visual_samples(self):
        a=AssetManager()
        r=a.rigs[a.actors["hero:happidoh"]]
        duration=r.clip("walk")["duration"]
        frames={a._hero_key("happidoh",1,"walk",duration*i/64,None)[-1] for i in range(64)}
        self.assertGreaterEqual(len(frames),22)
        self.assertEqual(a._hero_frame_rate("attack"),30)

    def test_actual_player_walk_does_not_use_crouch(self):
        screen=pygame.Surface((400,230))
        ground=pygame.Rect(0,200,3000,100)
        for actor in ("happidoh","neria","form","forty","liana"):
            p=Player(actor,100,128)
            keys=defaultdict(bool,{pygame.K_d:True})
            for _ in range(35):
                p.update(1/60,keys,(False,False,False),[ground],[],[],0,SilentSounds(),[])
                p.draw(screen,p.rect.centerx-200,0)
            self.assertEqual(p.state,"walk",actor)
            self.assertTrue(p.gait_moving,actor)
            self.assertFalse(p.crouching,actor)
            self.assertEqual(p.rect.bottom,ground.top,actor)

    def test_player_phase_follows_distance_not_blocked_input(self):
        p=Player("happidoh",100,200)
        keys=defaultdict(bool,{pygame.K_d:True})
        sounds=SilentSounds()
        ground=pygame.Rect(0,300,2000,100)
        wall=pygame.Rect(250,0,30,300)
        for _ in range(70):
            p.update(1/60,keys,(False,False,False),[ground,wall],[],[],0,sounds,[])
        phase=p.gait_phase
        self.assertFalse(p.gait_moving)
        for _ in range(10):
            p.update(1/60,keys,(False,False,False),[ground,wall],[],[],0,sounds,[])
        self.assertEqual(p.gait_phase,phase)
        keys[pygame.K_d]=False
        keys[pygame.K_a]=True
        for _ in range(10):
            p.update(1/60,keys,(False,False,False),[ground,wall],[],[],0,sounds,[])
        self.assertTrue(p.gait_moving)
        self.assertNotEqual(p.gait_phase,phase)

    def test_hero_cadence_is_controlled_at_full_speed(self):
        rates = {}
        for actor in CHAR_ORDER:
            distance,stance,lift = gait_spec(actor,"walk")
            rates[actor] = 2*CHARACTERS[actor]["speed"]*60/distance
            self.assertLess(rates[actor],5.0)
        self.assertGreater(rates["happidoh"],rates["form"])
        self.assertGreater(rates["form"],rates["forty"])

    def test_repeated_gestures_keep_arms_attached_to_shoulders(self):
        a=AssetManager()
        for actor in CHAR_ORDER:
            rig=a.rigs[a.actors["hero:"+actor]]
            sx,sy=rig.part_scales["body"]
            for state in ("idle","idle_gear","climb","hang"):
                for i in range(31):
                    t=rig.clip(state)["duration"]*i/30
                    local=rig.pose(state,t)
                    for side,target in (("near",(-8*sx,-8*sy)),("far",(11*sx,-9*sy))):
                        upper=side+"_upper"
                        x,y=rig.bones[upper]["offset"]
                        dx,dy,_=local[upper]
                        self.assertAlmostEqual(x+dx,target[0],places=5)
                        self.assertAlmostEqual(y+dy,target[1],places=5)
                        self.assertEqual(local[side+"_fore"][:2],(0.,0.))
            for frame in (rig.clips["idle_gear"]["frames"][0],rig.clips["idle_gear"]["frames"][-1]):
                self.assertEqual(frame["pose"],rig.clips["idle"]["frames"][0]["pose"])

    def test_contact_shadow_cache(self):
        self.assertIs(contact_shadow(30),contact_shadow(30))
        for i in range(30,60):contact_shadow(i)
        self.assertLessEqual(contact_shadow.cache_info().currsize,16)

if __name__=="__main__":
    unittest.main()
