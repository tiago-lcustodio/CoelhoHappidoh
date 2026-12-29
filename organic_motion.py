"""Camada visual compartilhada, determinística e independente da física.

Cada pose depende somente do clipe e do tempo amostrado: o cache de sprites
continua eficaz mesmo com vários inimigos da mesma espécie na tela.
"""
import math
from locomotion import constrain_pose
from nogard_motion import FOOT_SOLDIERS

# Peso, balanço e inclinação individuais (em pixels/graus lógicos).
PROFILES = {
    "happidoh": (3.6, 6.0, 6.0),
    "form": (2.5, 4.5, 4.5),
    "forty": (1.8, 3.6, 3.6),
    "nogard_scout": (2.6, 5.5, 4.5),
    "nogard_archer": (2.2, 3.7, 4.0),
    "nogard_guard": (1.7, 3.4, 3.4),
    "nogard_lancer": (2.2, 4.0, 4.0),
    "nogard_heavy": (1.5, 3.0, 3.0),
    "nogard_boss": (2.2, 4.4, 4.0),
    "wolf": (2.8, 5.5, 6.0),
    "scorpion": (1.5, 2.6, 3.5),
    "nogard_cavalry": (3.2, 4.0, 5.0),
}
LOCOMOTION = frozenset(("walk", "patrol", "chase", "retreat", "crouch_walk", "guard_walk"))
# Cadência da marcha de cada inimigo, independente do timing de combate.
CADENCE = {"nogard_scout": .85, "nogard_archer": 1.0, "nogard_guard": 1.12,
           "nogard_lancer": .96, "nogard_heavy": 1.25, "nogard_boss": 1.18,
           "wolf": .92, "scorpion": 1., "nogard_cavalry": .85}
START_TIME = .14
STOP_TIME = .16


def configure_motion(rig, actor):
    if actor not in PROFILES:
        return
    rig.organic_actor = actor
    factor=CADENCE.get(actor,1.)
    for state in ("patrol","chase","retreat"):
        if state in rig.clips and factor != 1.:
            clip=rig.clips[state]
            rig.clips[state]={**clip,"duration":clip["duration"]*factor,
                              "frames":[{**f,"t":f["t"]*factor} for f in clip["frames"]]}
    # Perseguição sem clipe próprio deve caminhar, não deslizar na pose idle.
    if "patrol" in rig.clips and "chase" not in rig.clips:
        rig.clips["chase"] = rig.clips["patrol"]
    if "patrol" in rig.clips and "retreat" not in rig.clips:
        rig.clips["retreat"] = rig.clips["patrol"]
    if actor in FOOT_SOLDIERS and "guard" in rig.clips:
        rig.clips["guard_walk"]={**rig.clips["guard"],"loop":True}
        if "guard" in rig.state_regions:
            rig.state_regions["guard_walk"]=rig.state_regions["guard"]
    # Transições curtas e pré-amostradas; não interferem nos tempos de ataques.
    for moving in ("walk", "patrol", "chase", "retreat"):
        if moving not in rig.clips:
            continue
        idle = rig.pose("idle", 0)
        duration = rig.clip(moving)["duration"]
        entrance = rig.pose(moving, START_TIME)
        rig.clips[moving+"_start"] = _transition(idle, entrance, START_TIME)
        if moving == "walk":
            for phase in range(4):
                outgoing = rig.pose(moving, duration*phase/4)
                rig.clips[f"walk_stop_{phase}"] = _transition(outgoing, idle, STOP_TIME)
        # Transições laterais conservam o mesmo atlas e a mesma projeção.
        if moving in rig.state_regions:
            mapping = rig.state_regions[moving]
            rig.state_regions[moving+"_start"] = mapping
            if moving == "walk":
                for phase in range(4):
                    rig.state_regions[f"walk_stop_{phase}"] = mapping


def _transition(a,b,duration):
    # Amostras de smoothstep dão aceleração/desaceleração visual, não física.
    frames=[]
    for i in range(5):
        t=i/4
        u=t*t*(3-2*t)
        frames.append({"t":duration*t,
                       "pose":{k:[x+(y-x)*u for x,y in zip(a[k],b[k])] for k in a}})
    return {"duration":duration,"loop":False,"frames":frames}


def organic_pose(rig,state,t,local):
    actor = getattr(rig,"organic_actor",None)
    if actor is None or "_start" in state or "_stop_" in state:
        return local
    bob, sway, follow = PROFILES[actor]
    duration = rig.clip(state)["duration"]
    phase=2*math.pi*t/duration
    def add(bone,x=0.,y=0.,angle=0.):
        if bone in local:
            a,b,c=local[bone]
            local[bone]=(a+x,b+y,c+angle)
    if actor in FOOT_SOLDIERS and state in ("patrol","chase","retreat","guard_walk"):
        guarded=state=="guard_walk"
        if not guarded:
            # Um único motor de marcha: não empilhar o antigo clipe de
            # patrulha com a cinemática dos pés. Partir da pose de repouso.
            idle=rig.clips["idle"]["frames"][0]["pose"]
            for bone in local:
                local[bone]=tuple(idle.get(bone,(0,0,0)))
            # A mão que carrega a arma tem arco menor; o braço livre
            # acompanha a perna oposta com amplitude própria da classe.
            arm={"nogard_scout":(9.,22.),"nogard_archer":(6.,12.),
                 "nogard_guard":(6.,11.),"nogard_lancer":(5.,18.),
                 "nogard_heavy":(6.,15.),"nogard_boss":(7.,17.)}[actor]
            swing=math.cos(phase-.12)
            add("near_upper",0,0,-arm[0]*swing)
            add("far_upper",0,0,arm[1]*swing)
            add("near_fore",0,0,3*math.sin(phase-.35))
            add("far_fore",0,0,-5*math.sin(phase-.35))
            add("cape",0,0,follow*1.3*math.sin(phase-.8))
        constrain_pose(rig,state,t/duration,local,actor)
        # Cabeça estabiliza o olhar ao invés de balançar junto à armadura.
        add("head",0,0,-local["body"][2]*.8+.8*math.sin(phase-.5))
        return local
    if state in LOCOMOTION:
        # Dois apoios por ciclo, alternância do ombro/pelve a cada passo.
        # Afundamento positivo mantém orelhas e armas dentro do canvas.
        step=math.sin(phase)
        weight=(1-math.cos(phase*2))/2
        compact=.55 if state in ("crouch_walk","guard_walk") else 1.
        upright=state=="walk" and actor in ("happidoh","form","forty")
        # A inclinação do tronco já está no clipe personalizado; não
        # duplicá-la na marcha ereta. Respiração/transferência mais leves.
        add("body", .7*step*compact, bob*weight*compact*(.35 if upright else 1.),
            sway*.55*step*compact*(.40 if upright else 1.))
        # Cabeça responde com atraso e compensa parte do giro do tronco.
        add("head", .6*math.sin(phase-.45), -.75*weight*compact,
            -sway*.55*step + follow*.62*math.sin(phase-.55))
        if actor=="nogard_cavalry":
            # Cavalo e cavaleiro transferem peso independentemente.
            add("rider",0,-bob*.48*weight,-sway*.8*step)
            add("rider_head",0,.65*weight,follow*.8*math.sin(phase-.5))
        if actor=="wolf":
            add("tail",0,0,follow*1.6*math.sin(phase-.9))
            add("head",0,0,3*math.cos(phase*2))
        elif actor=="scorpion":
            add("tail1",0,0,follow*math.sin(phase-.4))
            add("tail2",0,0,follow*math.sin(phase-.9))
            add("tail3",0,0,follow*math.sin(phase-1.4))
            add("claw_near",0,0,3*step)
            add("claw_far",0,0,-3*step)
        else:
            add("near_thigh",0,-.65*max(0.,step),-sway*.72*step)
            add("far_thigh",0,-.65*max(0.,-step),-sway*.72*step)
            if actor in FOOT_SOLDIERS:
                # Ombros contrapostos às pernas; mão armada tem arco menor.
                # Exploradores são mais soltos; pesados economizam o balanço.
                arm_swing={"nogard_scout":12., "nogard_archer":7.,
                           "nogard_guard":8., "nogard_lancer":6.,
                           "nogard_heavy":5., "nogard_boss":7.}[actor]
                add("near_upper",0,0,-arm_swing*math.cos(phase-.18))
                add("far_upper",0,0,arm_swing*.55*math.cos(phase-.18))
                add("near_fore",0,0,3*math.sin(phase-.4))
                add("far_fore",0,0,-2*math.sin(phase-.4))
            elif upright:
                # Contrabalanço dos braços em relação à perna próxima,
                # com pequena defasagem de ombro e antebraço.
                swing=sway*1.05*math.cos(phase-.18)
                add("near_upper",0,0,-swing*compact)
                add("far_upper",0,0,swing*.70*compact)
                add("near_fore",0,0,3*math.sin(phase-.5)*compact)
                add("far_fore",0,0,-2*math.sin(phase-.5)*compact)
            else:
                add("near_upper",0,0,-sway*.6*step)
                add("far_upper",0,0,sway*.6*step)
        for bone,delay,factor in (("near_ear",.7,1.),("far_ear",1.05,.8),
                                  ("scarf",1.3,1.45),("cape",1.1,1.4),("tail",1.2,.6)):
            add(bone,0,0,follow*factor*math.sin(phase-delay)*compact)
        constrain_pose(rig,state,t/duration,local,actor)
    elif state in ("idle","idle_front","idle_gear","guard","block","hang","climb"):
        # Respiração e pequenas compensações, sem tremor.
        pulse=(1-math.cos(phase))/2
        add("body",0,bob*.5*pulse,sway*.30*math.sin(phase))
        add("head",0,-.6*pulse,-sway*.32*math.sin(phase-.35))
        add("rider",0,-.6*pulse,-sway*.25*math.sin(phase))
        add("rider_head",0,0,follow*.3*math.sin(phase-.4))
        for bone in ("scarf","cape","near_ear","far_ear","tail","tail2"):
            add(bone,0,0,follow*.45*math.sin(phase-.6))
    elif state in ("jump","fall","dash","land","recover") or state.startswith(("windup","attack")):
        # Pequeno seguimento durante a ação, zero nos extremos: preserva
        # a pose-chave que anuncia o golpe e sua direção.
        envelope=math.sin(math.pi*min(1.,t/duration))
        strength=.55 if state.startswith(("windup","attack")) else 1.
        add("body",0,bob*.7*envelope,sway*.8*envelope*strength)
        add("head",0,0,-sway*.55*envelope*strength)
        add("rider",0,-.5*envelope,-sway*.5*envelope)
        add("rider_head",0,0,-sway*.3*envelope)
        for bone in ("near_ear","far_ear","scarf","cape","tail","tail2"):
            add(bone,0,0,follow*1.1*envelope)
    return local
