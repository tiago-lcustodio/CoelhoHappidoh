"""Identidade corporal e locomotora dos três Aurenval; só apresentação do rig."""
from copy import deepcopy

# Escalas locais, não da figura inteira: cintura, ombros, pernas e braços
# mudam independentemente. Equipamentos permanecem com suas dimensões originais.
PROFILES = {
    "happidoh": {
        "body": (.77, 1.10), "head": (.90, 1.02), "ear": (.90, 1.06),
        "upper": (.78, 1.05), "fore": (.80, 1.06),
        "thigh": (.79, 1.15), "boot": (.84, 1.08),
        "tail": (.90, 1.0), "scarf": (.92, 1.0),
        "stride": 1.18, "swing": 1.15, "lean": -7, "bounce": 1.6,
        "cycle": .48, "air": 1.16, "crouch_lean": -5,
    },
    "form": {
        "body": (.99, 1.02), "head": (1., 1.), "ear": (1., 1.),
        "upper": (.97, 1.0), "fore": (.97, 1.0),
        "thigh": (.97, 1.03), "boot": (.98, 1.0),
        "stride": .95, "swing": .76, "lean": -3, "bounce": 1.,
        "cycle": .56, "air": .95, "crouch_lean": 0,
    },
    "forty": {
        "body": (1.28, 1.04), "head": (1.06, 1.), "ear": (1.05, .96),
        "upper": (1.25, 1.0), "fore": (1.24, 1.0),
        "thigh": (1.22, .98), "boot": (1.15, 1.0),
        "tail": (1.12, 1.), "scarf": (1.05, 1.),
        "stride": .76, "swing": .52, "lean": 1, "bounce": .55,
        "cycle": .68, "air": .77, "crouch_lean": 3,
    },
}


def personalize_rig(rig, hero):
    profile = PROFILES[hero]
    scales = {}
    for name in rig.bones:
        part = name.removeprefix("near_").removeprefix("far_")
        scales[name] = profile.get(part, (1., 1.))
    rig.part_scales = scales
    # Reposiciona articulações juntamente com a peça do pai. Compensa o
    # comprimento das pernas no quadril, não na âncora de chão/collision box.
    for name, bone in rig.bones.items():
        parent = bone.get("parent")
        if parent:
            sx, sy = scales[parent]
            x, y = bone["offset"]
            bone["offset"] = [x*sx, y*sy]
    foot_shift = (8*(scales["body"][1]-1) +
                  12*(scales["near_thigh"][1]-1) +
                  19.5*(scales["near_boot"][1]-1))
    rig.bones["body"]["offset"][1] -= foot_shift

    walk = rig.clips["walk"]
    old_duration = walk["duration"]
    walk["duration"] = profile["cycle"]
    for frame in walk["frames"]:
        frame["t"] = round(frame["t"]/old_duration*walk["duration"], 8)
        p = frame["pose"]
        p["body"] = [0, p["body"][1]*profile["bounce"], profile["lean"]]
        p["head"] = [0, 0, -profile["lean"]*.6]
        for side in ("near", "far"):
            for part in ("thigh", "boot"):
                key = side+"_"+part
                p[key][2] *= profile["stride"]
            key = side+"_upper"
            p.setdefault(key, [0,0,0])[2] *= profile["swing"]
        if hero == "forty":  # Escudo perto do tronco; passada firme e curta.
            p["near_upper"][2] += 12
            p["near_fore"] = [0,0,23]
            p["near_ear"] = [0,0,2]
        elif hero == "form":  # Lançador protegido, braços mais contidos.
            p["near_upper"][2] += 7
            p["near_fore"] = [0,0,19]
        else:
            p["scarf"][2] -= 8
    for state in ("jump", "fall", "dash"):
        for frame in rig.clips[state]["frames"]:
            p = frame["pose"]
            p["body"][2] *= profile["air"]
            for name in ("near_thigh","far_thigh","near_boot","far_boot"):
                p[name][2] *= profile["air"]
            if hero == "forty":
                p["near_upper"] = [0,0,28]
                p["near_fore"] = [0,0,32]
                p["scarf"][2] *= .55
            elif hero == "form":
                p["near_fore"] = [0,0,25]
    for frame in rig.clips["crouch"]["frames"]:
        p = frame["pose"]
        p["body"][1] -= 8  # Mantém as botas próximas do piso ao flexionar.
        p["body"][2] += profile["crouch_lean"]
        if hero == "forty":
            p["near_fore"] = [0,0,49]
    # Deslocamento agachado animado, sem mudar a máquina de estados física.
    base = rig.clips["crouch"]["frames"][0]["pose"]
    a, b = deepcopy(base), deepcopy(base)
    delta = 11*profile["stride"]
    for pose, sign in ((a,1),(b,-1)):
        pose["near_thigh"][2] += sign*delta
        pose["far_thigh"][2] += sign*delta
        pose["near_boot"][2] -= sign*delta
        pose["far_boot"][2] -= sign*delta
        pose["body"][1] += 1
    duration = profile["cycle"]*1.25
    rig.clips["crouch_walk"] = {"duration": duration, "loop": True, "frames": [
        {"t": 0, "pose": a}, {"t": duration/2, "pose": b},
        {"t": duration, "pose": deepcopy(a)}]}
    for frame in rig.clips["block"]["frames"]:
        p = frame["pose"]
        if hero == "forty":
            p["body"] = [0,4,3]
            p["near_thigh"] = [0,0,12]
            p["far_thigh"] = [0,0,-16]
            p["near_fore"] = [0,0,35]
        elif hero == "happidoh":
            p["body"] = [0,2,-4]
            p["near_thigh"] = [0,0,18]
            p["far_thigh"] = [0,0,-18]

    refine_motion(rig, hero, profile)
    project_three_quarter(rig, hero)


# Landing is a visual overlay only; never delays walking, input or collisions.
LANDING_TIME = {"happidoh": .12, "form": .16, "forty": .20}


def refine_motion(rig, hero, profile):
    from math import sin, cos, pi
    # Eight phases of a gait: opposing shoulders, knee flexion on the swing
    # leg, small pelvis oscillation and secondary ear/cloth follow-through.
    cycle = profile["cycle"]
    frames = []
    for i in range(9):
        phase = 2*pi*(i % 8)/8
        p = {"body": [0, -.25*profile["bounce"]*(1-cos(2*phase))/2,
                      profile["lean"]+1.3*sin(phase)],
             "head": [0,0,-profile["lean"]*.65-1.3*sin(phase)],
             "near_ear": [0,0,4+5*sin(phase-.7)],
             "far_ear": [0,0,9+4*sin(phase-1.1)],
             "scarf": [0,0,-8-5*sin(phase-.8)]}
        if hero == "forty":
            p["near_ear"][2] = 5+3*sin(phase-.8)
            p["scarf"][2] *= .6
        for side, shift in (("near",0),("far",pi)):
            q = phase+shift
            stride = 34*profile["stride"]*cos(q)
            swing = max(0.,sin(q))
            p[side+"_thigh"] = [0,-2*swing,stride]
            p[side+"_boot"] = [0,0,-stride*.82-24*swing*profile["stride"]]
            p[side+"_upper"] = [0,0,-24*profile["swing"]*cos(q)]
            p[side+"_fore"] = [0,0,10+7*swing]
        if hero == "forty":
            p["near_upper"][2] = 13+5*cos(phase)
            p["near_fore"][2] = 25+3*sin(phase)
        elif hero == "form":
            p["near_upper"][2] = 8+9*cos(phase)
            p["near_fore"][2] = 20+3*sin(phase)
        else:
            p["scarf"][2] -= 6
        frames.append({"t": cycle*i/8, "pose": p})
    rig.clips["walk"]["frames"] = frames
    # Air poses evolve from takeoff into a tucked/extended silhouette;
    # never alter jump impulse or air control.
    for state in ("jump", "fall", "dash"):
        clip = rig.clips[state]
        first = deepcopy(clip["frames"][0]["pose"])
        last = deepcopy(clip["frames"][-1]["pose"])
        amount = {"happidoh": 1.,"form": .8,"forty": .6}[hero]
        for side, sign in (("near",1),("far",-1)):
            last[side+"_thigh"][2] += sign*amount*(8 if state=="jump" else -5)
            last[side+"_boot"][2] -= sign*amount*7
        last["head"] = [0,0,-3*amount if state=="jump" else 3*amount]
        last["near_ear"][2] += 6*amount
        last["scarf"][2] -= 7*amount
        clip["frames"] = [{"t":0,"pose":first},{"t":clip["duration"],"pose":last}]
    # Stepping while guarding uses the same weight transfer but arms and
    # shield/weapon retain the guarded position instead of swinging freely.
    blocked = rig.clips["block"]["frames"][-1]["pose"]
    guard_frames = []
    for frame in frames:
        pose = deepcopy(blocked)
        for side in ("near","far"):
            for part in ("thigh","boot"):
                key = side+"_"+part
                x,y,a = frame["pose"][key]
                pose[key]=[x,y*.65,a*.55]
        pose["body"][1] += frame["pose"]["body"][1]*.35-2
        guard_frames.append({"t":frame["t"]*1.3,"pose":pose})
    rig.clips["guard_walk"] = {"duration":cycle*1.3,"loop":True,"frames":guard_frames}
    landing = deepcopy(rig.clips["idle"]["frames"][0]["pose"])
    flex = {"happidoh": 22,"form": 29,"forty": 37}[hero]
    soft = deepcopy(landing)
    soft.update(body=[0,3 if hero=="happidoh" else 5,-4],
                near_thigh=[0,0,flex],near_boot=[0,0,-flex],
                far_thigh=[0,0,-flex],far_boot=[0,0,flex],
                near_ear=[0,0,10],far_ear=[0,0,16])
    if hero == "forty":
        soft.update(near_upper=[0,0,16],near_fore=[0,0,25])
    duration = LANDING_TIME[hero]
    rig.clips["land"] = {"duration":duration,"loop":False,"frames":[
        {"t":0,"pose":soft},{"t":duration,"pose":landing}]}
    # Climbing and hanging retain hands above the head, with individual rhythm.
    for state in ("climb","hang"):
        clip=rig.clips[state]
        factor = cycle/.56
        clip["duration"] *= factor
        for frame in clip["frames"]:
            frame["t"] *= factor


def project_three_quarter(rig, hero):
    """A pose lateral mostra a frente do tronco, não a lateral das costas.

    O ombro próximo à câmera recua na projeção; o distante avança, atrás
    do tronco na ordem de pintura. As poses de frente continuam simétricas.
    A inversão horizontal é responsabilidade do renderizador.
    """
    prefix = {"happidoh":"h", "form":"f", "forty":"t"}[hero]
    sx, sy = rig.part_scales["body"]
    # Regiões frontais e laterais distintas, com o mesmo tamanho e pivô.
    # A peça lateral tem a gola, o peito e a fivela projetados para a frente.
    targets = {"near_upper":(-8*sx,-8*sy), "far_upper":(11*sx,-9*sy),
               "near_thigh":(-5*sx,8*sy), "far_thigh":(5*sx,8*sy)}
    for state, clip in rig.clips.items():
        if state in ("idle_front","victory"):
            continue
        rig.state_regions.setdefault(state,{})["body"] = prefix+"_body_side"
        for frame in clip["frames"]:
            # Alguns clipes reutilizam poses/listas (ex.: gesto de equipamento,
            # escalada). Cada quadro precisa de sua própria cópia antes de
            # aplicar a projeção, para não acumular deslocamentos de ombro.
            p = frame["pose"] = deepcopy(frame["pose"])
            for name,(x,y) in targets.items():
                tx,ty = x,y
                if name == "near_upper" and state in ("attack","block","guard_walk"):
                    # O movimento de ataque/guarda projeta o ombro à frente
                    # sem deslocar a arma para trás do personagem.
                    angle = abs(p.get(name,[0,0,0])[2])
                    tx += min(7*sx,angle*.11)
                ox,oy = rig.bones[name]["offset"]
                d = p.setdefault(name,[0,0,0])
                d[0] += tx-ox
                d[1] += ty-oy
            # Orelha próxima não deve tapar o olho nem o cabelo no perfil.
            for name,shift in (("near_ear",-5),("far_ear",7)):
                d=p.setdefault(name,[0,0,0])
                d[0] += shift*rig.part_scales["head"][0]
            # Mantém a cauda conectada à lateral arredondada do casaco.
            p.setdefault("tail",[0,0,0])[0] += 2.5*sx
            if hero == "forty" and state == "walk":
                p["near_upper"][2] += 11
                p["near_fore"][2] += 5
            if state in ("idle","land"):
                # Cotovelos relaxados, punho adiante do quadril e respiração.
                near = p.setdefault("near_fore",[0,0,0])
                far = p.setdefault("far_fore",[0,0,0])
                if hero == "happidoh":
                    p["near_upper"][2] -= 7
                    near[2] += 14
                    far[2] += 10
                elif hero == "form":
                    p["near_upper"][2] -= 3
                    near[2] += 13
                    far[2] += 8
                else:
                    p["near_upper"][2] += 30
                    near[2] += 20
                    far[2] += 6
                    p["dagger"] = [0,0,-p["near_upper"][2]-near[2]]

    if "idle_gear" in rig.clips:
        neutral = rig.clips["idle"]["frames"][0]["pose"]
        frames = rig.clips["idle_gear"]["frames"]
        frames[0]["pose"] = deepcopy(neutral)
        frames[-1]["pose"] = deepcopy(neutral)

LANDING_TIME.update(neria=LANDING_TIME["happidoh"],liana=LANDING_TIME["form"])
