"""Identidade corporal e locomotora dos três Aurenval; só apresentação do rig."""
from copy import deepcopy

# Escalas locais, não da figura inteira: cintura, ombros, pernas e braços
# mudam independentemente. Equipamentos permanecem com suas dimensões originais.
PROFILES = {
    "happidoh": {
        "body": (.77, 1.10), "head": (.90, 1.02), "ear": (.90, 1.06),
        "upper": (.78, 1.05), "fore": (.80, 1.06),
        "thigh": (.79, 1.12), "boot": (.84, 1.08),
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
