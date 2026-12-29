"""Arco de Happidoh: cinemática dos braços e relógio compartilhado com o disparo."""
import math
from animation import rotate_offset

RATE=60
RELEASE=9
END=13
LOW_CROUCH_HEIGHT=38
LOW_SHOT_OFFSET=23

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

def solve_chain(world,root,joint,target,upper,fore,bend=1):
    """Resolve articulação de duas peças, conservando seus comprimentos."""
    x,y,_=world[root];dx,dy=target[0]-x,target[1]-y
    angle=math.atan2(dy,dx)
    dist=max(abs(upper-fore)+.2,min(upper+fore-.3,math.hypot(dx,dy)))
    a=angle+bend*math.acos(max(-1.,min(1.,(upper*upper+dist*dist-fore*fore)/(2*upper*dist))))
    ex,ey=x+upper*math.cos(a),y+upper*math.sin(a)
    hx,hy=x+dist*math.cos(angle),y+dist*math.sin(angle)
    world[root]=(x,y,math.degrees(math.atan2(ex-x,ey-y)))
    world[joint]=(ex,ey,math.degrees(math.atan2(hx-ex,hy-ey)))
    return hx,hy

def solve_arm(world,side,target,upper,fore,bend=1):
    return solve_chain(world,side+"_upper",side+"_fore",target,upper,fore,bend)

def pose(rig,state,sample,step):
    """Mantém pernas do clipe de movimento; resolve os braços em espaço do rig."""
    if state in ("idle_front","idle_gear"):state="idle"
    step=max(0,min(END,step))
    power=smooth(step/(RELEASE-3)) if step<RELEASE else 1-smooth((step-RELEASE-1)/(END-RELEASE-1))
    draw=smooth((step-1)/(RELEASE-3)) if step<RELEASE else power
    recoil=math.sin(math.pi*(step-RELEASE)/(END-RELEASE)) if step>=RELEASE else 0.
    local=rig.pose(state,sample)
    x,y,a=local["body"];local["body"]=(x-1.1*power+.9*recoil,y+.5*power,a+4*power-3*recoil)
    x,y,a=local["head"];local["head"]=(x,y,a-4*power+2*recoil)
    low=state in ("crouch","crouch_walk")
    if low:
        # Baixa o quadril e a cabeça mantendo os apoios do clipe de agachamento.
        # Resolver novamente os joelhos evita soterrar as botas ou fazê-las flutuar.
        old=rig.world_pose(state,sample,local=local)
        x,y,a=local["body"];local["body"]=(x,y+6,a)
        x,y,a=local["head"];local["head"]=(x+1,y+1,a-3)
    world=rig.world_pose(state,sample,local=local)
    if low:
        for side in ("near","far"):
            thigh,boot=side+"_thigh",side+"_boot"
            length=19.5*rig.part_scales[boot][1]
            x,y,a=old[boot];dx,dy=rotate_offset(0,length,a)
            solve_chain(world,thigh,boot,(x+dx,min(y+dy,rig.ground_y-1)),
                        rig.bones[boot]["offset"][1],length,-1)
    ux=rig.bones["far_fore"]["offset"][1];fx=rig.bones["dagger"]["offset"][1]
    bx,by,_=world["body"]
    # O braço distante (à frente no perfil de três quartos) sustenta o arco.
    # Uma pequena flexão permanece mesmo completamente estendido.
    far=world["far_upper"];near=world["near_upper"]
    carry=(far[0]+6,far[1]+22)
    head_x,head_y,_=world["head"]
    # O pivô da cabeça é a base do pescoço; a mão ancora junto à mandíbula.
    aim_y=head_y-3.5
    reach=ux+fx-.35
    aim=(far[0]+math.sqrt(max(1.,reach*reach-(aim_y-far[1])**2)),aim_y)
    if low:
        carry=(far[0]+6,min(far[1]+22,rig.ground_y-26))
        aim=(far[0]+21,rig.ground_y-LOW_SHOT_OFFSET)
    grip=solve_arm(world,"far",mix(carry,aim,power),ux,fx,1)
    # Mão próxima acompanha a corda, recuando até perto da face.
    rest=(grip[0]-11,grip[1]+2)
    drawn=(head_x-1.,head_y-3.)
    follow=(head_x-6.,head_y-3.)
    if low:
        drawn=(bx+3,grip[1])
        follow=(bx-2,grip[1]-1)
    if step<RELEASE:
        target=mix(rest,drawn,draw)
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
