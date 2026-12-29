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
    # Silhueta humana: ombros e braços menos largos, pernas proporcionais.
    profile={"body": (.74 if bulky else .68, 1.15),
             "thigh": (.84 if bulky else .79, 1.52),
             "boot": (.82 if bulky else .77, 1.38),
             "upper": (.77 if bulky else .71, 1.12),
             "fore": (.82 if bulky else .76, 1.10)}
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
    # O pescoço fica acima das ombreiras, em vez de enterrado na couraça.
    # A largura do tronco também corrige a distância entre as articulações.
    rig.bones["head"]["offset"][1]-=1.8 if bulky else 1.5
    # A recuperação não é uma postura de agachamento permanente. Conservar
    # a antecipação e os golpes, mas endireitar o tronco depois do ataque.
    if "recover" in rig.clips:
        clip=rig.clips["recover"]
        for frame in clip["frames"]:
            pose=frame["pose"]
            progress=frame["t"]/clip["duration"]
            settle=progress*progress*(3-2*progress)
            x,y,a=pose.get("body",(0,0,0))
            pose["body"]=[x*(1-settle),y*.55*(1-settle),a*.5*(1-settle)]
            hx,hy,ha=pose.get("head",(0,0,0))
            pose["head"]=[hx,hy,(ha-a*.25)*(1-settle)]
            # O braço retorna à posição de repouso sem mudar o golpe.
            for bone in ("near_upper","near_fore","far_upper","far_fore"):
                if bone in pose:
                    pose[bone]=[v*(1-settle) for v in pose[bone]]
    # Espaço para crista e armas em todos os clipes, com a sola na mesma
    # âncora relativa ao mundo; não aumenta a hitbox.
    padding=26
    rig.size=(rig.size[0],rig.size[1]+padding)
    rig.ground_y+=padding
    rig.bones["body"]["offset"][1]+=padding-shift
