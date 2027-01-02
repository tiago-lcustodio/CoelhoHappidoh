"""Poses de combate por arma, mantendo a mão no punho e o outro braço de apoio."""
import math
from animation import rotate_offset
from bow_motion import solve_arm,smooth

def pose(rig,state,sample,style):
    world=rig.world_pose(state,sample)
    shoulder=world["far_upper"]
    upper=rig.bones["far_fore"]["offset"][1]
    fore=rig.bones["dagger"]["offset"][1]
    if getattr(rig,"organic_actor",None)=="forty":
        # A articulação do escudo fica no antebraço; a espada fica na mão.
        fore=14.0
    if state=="attack":
        duration=max(.01,rig.clip("attack")["duration"])
        t=min(1.,sample/duration)
        # O golpe/disparo ocorre já no começo do clipe; recuperação gradual.
        power=1-smooth(t)
        if style=="staff_spin":
            t=min(1.,sample/.38)
            # Mão na frente do tórax; giro completo sincronizado com a janela de dano.
            angle=-65+360*smooth(t)
            target=(shoulder[0]+16+5*math.sin(t*math.pi),shoulder[1]+4)
        elif style in ("sword","staff_melee"):
            angle=(-106+172*smooth(t)) if style=="staff_melee" else -85+145*smooth(t)
            target=(shoulder[0]+9+20*power,shoulder[1]+15-12*power)
        else:
            angle=-65*power
            target=(shoulder[0]+6+23*power,shoulder[1]+20-19*power)
        grip=solve_arm(world,"far",target,upper,fore,1)
    else:
        x,y,a=world["far_fore"]
        dx,dy=rotate_offset(0,fore,a);grip=(x+dx,y+dy)
        angle=-12 if style=="staff" else -28 if state=="block" else 30
    # O cabo não atravessa o chão ao agachar ou durante a manutenção.
    if style in ("staff","staff_melee") and state in ("idle","idle_front","idle_gear","crouch","crouch_walk","walk","block"):
        distance=rig.ground_y-grip[1]-2
        min_angle=math.degrees(math.acos(max(0.,min(1.,distance/22.))))
        if abs(angle)<min_angle:angle=math.copysign(min_angle,angle)
    return world,grip,angle
