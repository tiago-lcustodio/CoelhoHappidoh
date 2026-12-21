"""Arco de Happidoh: cinemática dos braços e relógio compartilhado com o disparo."""
import math
from animation import rotate_offset

RATE=60
RELEASE=6
END=12

def frame(elapsed):
    return max(0,min(END,int(elapsed*RATE+1e-7)))

def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def hand(world,side,length):
    x,y,a=world[side+"_fore"];dx,dy=rotate_offset(0,length,a)
    return x+dx,y+dy

def solve_arm(world,side,target,upper,fore,bend=1):
    """Resolve o cotovelo entre ombro e mão, conservando ambos os comprimentos."""
    x,y,_=world[side+"_upper"];dx,dy=target[0]-x,target[1]-y
    angle=math.atan2(dy,dx)
    dist=max(abs(upper-fore)+.2,min(upper+fore-.3,math.hypot(dx,dy)))
    a=angle+bend*math.acos(max(-1.,min(1.,(upper*upper+dist*dist-fore*fore)/(2*upper*dist))))
    ex,ey=x+upper*math.cos(a),y+upper*math.sin(a)
    hx,hy=x+dist*math.cos(angle),y+dist*math.sin(angle)
    world[side+"_upper"]=(x,y,math.degrees(math.atan2(ex-x,ey-y)))
    world[side+"_fore"]=(ex,ey,math.degrees(math.atan2(hx-ex,hy-ey)))
    return hx,hy

def pose(rig,state,sample,step):
    """Mantém pernas do clipe de movimento; resolve os braços em espaço do rig."""
    if state in ("idle_front","idle_gear"):state="idle"
    step=max(0,min(END,step))
    power=smooth(step/(RELEASE-1)) if step<RELEASE else 1-smooth((step-RELEASE)/(END-RELEASE))
    recoil=math.sin(math.pi*(step-RELEASE)/(END-RELEASE)) if step>=RELEASE else 0.
    local=rig.pose(state,sample)
    x,y,a=local["body"];local["body"]=(x-1.1*power+.9*recoil,y+.5*power,a+3*power-4*recoil)
    x,y,a=local["head"];local["head"]=(x,y,a-3*power+2*recoil)
    world=rig.world_pose(state,sample,local=local)
    ux=rig.bones["far_fore"]["offset"][1];fx=rig.bones["dagger"]["offset"][1]
    bx,by,_=world["body"]
    # O braço distante (à frente no perfil de três quartos) sustenta o arco.
    # Uma pequena flexão permanece mesmo completamente estendido.
    far=world["far_upper"];near=world["near_upper"]
    carry=(far[0]+6,far[1]+22)
    aim=(far[0]+24,by-8)
    grip=solve_arm(world,"far",mix(carry,aim,power),ux,fx,1)
    # Mão próxima acompanha a corda, recuando até perto da face.
    rest=(grip[0]-11,grip[1]+2)
    drawn=(bx+3,grip[1])
    follow=(bx-2,grip[1]-1)
    if step<RELEASE:
        target=mix(rest,drawn,power)
    else:
        target=mix(rest,follow,power)
    # Em repouso a mão próxima fica solta, sem fingir que há flecha armada.
    free=hand(world,"near",fx)
    engage=smooth(step/2) if step<RELEASE else power
    nock=solve_arm(world,"near",mix(free,target,engage),ux,fx,-1)
    tilt=-18*(1-power)
    # Corda repousa reta; durante a puxada seu centro acompanha os dedos.
    # Na soltura volta instantaneamente à posição neutra.
    tension=smooth(step/2) if 0<step<RELEASE else 0.
    return world,grip,nock,tilt,tension,0<step<RELEASE

def bow_tip(grip,tilt):
    dx,dy=rotate_offset(-12,-21,tilt);return grip[0]+dx,grip[1]+dy
