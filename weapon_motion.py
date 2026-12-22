"""Poses de combate por arma, mantendo a mão no punho e o outro braço de apoio."""
import math
from animation import rotate_offset
from bow_motion import solve_arm,smooth

def pose(rig,state,sample,style):
    world=rig.world_pose(state,sample)
    shoulder=world["far_upper"]
    upper=rig.bones["far_fore"]["offset"][1]
    fore=rig.bones["dagger"]["offset"][1]
    if state=="attack":
        duration=max(.01,rig.clip("attack")["duration"])
        t=min(1.,sample/duration)
        # O golpe/disparo ocorre já no começo do clipe; recuperação gradual.
        power=1-smooth(t)
        if style=="sword":
            angle=-85+145*smooth(t)
            target=(shoulder[0]+9+20*power,shoulder[1]+15-12*power)
        else:
            angle=-65*power
            target=(shoulder[0]+6+23*power,shoulder[1]+20-19*power)
        grip=solve_arm(world,"far",target,upper,fore,1)
    else:
        x,y,a=world["far_fore"]
        dx,dy=rotate_offset(0,fore,a);grip=(x+dx,y+dy)
        angle=-12 if style=="staff" else -28 if state=="block" else 30
    return world,grip,angle
