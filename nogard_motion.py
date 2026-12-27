"""Anatomia dos bípedes de Nogard, comum às duas fisionomias.

As proporções são aplicadas aos ossos e às peças em conjunto. O cavalo
e a física não participam dessa transformação.
"""
FOOT_SOLDIERS = frozenset(("nogard_scout", "nogard_archer", "nogard_guard",
                           "nogard_lancer", "nogard_heavy", "nogard_boss"))

def shin_length(actor):
    return 21. if actor in ("nogard_heavy", "nogard_boss") else 16.5

def humanize_rig(rig, actor):
    if actor not in FOOT_SOLDIERS:
        return
    bulky=actor in ("nogard_heavy", "nogard_boss")
    # Coxas e canelas compridas, pés estreitos, cintura e braços humanos.
    profile={"body": (.91 if bulky else .83, 1.15),
             "thigh": (.83 if bulky else .76, 1.65),
             "boot": (.80 if bulky else .74, 1.45),
             "upper": (.90 if bulky else .80, 1.12),
             "fore": (.90 if bulky else .82, 1.10)}
    rig.part_scales = {n:profile.get(n.removeprefix("near_").removeprefix("far_"),(1.,1.))
                       for n in rig.bones}
    hip_y=rig.bones["near_thigh"]["offset"][1]
    knee_y=rig.bones["near_boot"]["offset"][1]
    shift=(hip_y*(profile["body"][1]-1)+knee_y*(profile["thigh"][1]-1)
           +shin_length(actor)*(profile["boot"][1]-1))
    for name, bone in rig.bones.items():
        if bone.get("parent"):
            sx,sy=rig.part_scales[bone["parent"]]
            x,y=bone["offset"]
            bone["offset"]=[x*sx,y*sy]
    # Espaço para crista e armas em todos os clipes, com a sola na mesma
    # âncora relativa ao mundo; não aumenta a hitbox.
    padding=26
    rig.size=(rig.size[0],rig.size[1]+padding)
    rig.ground_y+=padding
    rig.bones["body"]["offset"][1]+=padding-shift
