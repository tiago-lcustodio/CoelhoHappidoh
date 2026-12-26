"""Peças originais das companheiras opcionais, integradas ao rig articulado."""
import pygame

def part(source,hero,name,region):
    out=source.copy()
    if hero=="liana" and name=="head":
        # Ranger elfa: perfil delicado, orelha pontuda, cabelo ondulado,
        # mecha branca na têmpora e pequena cicatriz no lábio inferior.
        w,h=out.get_size();out.fill((0,0,0,0))
        s=pygame.Surface((128,128),pygame.SRCALPHA);d=pygame.draw
        ink=(48,33,27);hair=(74,49,35);shade=(130,79,54)
        skin=(187,125,87);light=(218,161,112)
        front=region=="h_front"
        d.ellipse(s,ink,(20,9,87,113));d.ellipse(s,hair,(23,10,81,106))
        for x,y in ((23,37),(26,53),(29,71),(33,86)):
            d.arc(s,(113,77,50),(x-6,y-9,40,35),1.0,4.9,4)
        if front:
            d.polygon(s,skin,[(28,51),(8,39),(18,66),(34,77),(99,76),(118,42),(98,53)])
            d.ellipse(s,skin,(37,30,58,80))
            d.ellipse(s,light,(42,34,48,60))
            for x in (49,75):
                d.line(s,ink,(x,54),(x+12,52),3);d.ellipse(s,(226,199,153),(x,60,12,5));d.circle(s,ink,(x+6,62),3)
            d.line(s,shade,(67,64),(63,77),2);d.line(s,shade,(62,78),(69,78),2)
            d.arc(s,(113,65,52),(57,82,23,10),3.3,6.0,3)
            d.line(s,light,(70,88),(68,95),2)
        else:
            d.polygon(s,shade,[(42,48),(9,30),(19,62),(41,77),(47,61)])
            d.polygon(s,skin,[(41,51),(15,37),(23,60),(40,69)])
            face=[(40,30),(67,20),(89,30),(99,49),(100,61),(110,69),(101,74),(101,84),(91,90),(84,102),(63,103),(44,89),(38,64)]
            d.polygon(s,ink,face)
            d.polygon(s,skin,[(42,31),(67,23),(87,32),(97,49),(98,62),(106,69),(98,73),(98,83),(88,89),(82,100),(64,100),(46,87),(40,63)])
            d.polygon(s,light,[(68,32),(87,37),(95,52),(89,63),(97,69),(85,74),(74,65)])
            d.arc(s,shade,(63,60,27,26),.1,2.6,3)
            d.line(s,ink,(76,52),(94,53),3)
            d.ellipse(s,(232,204,165),(78,59,17,7));d.ellipse(s,(67,52,35),(88,58,5,9))
            d.line(s,ink,(79,58),(95,58),2);d.circle(s,(236,215,170),(89,60),1)
            d.line(s,(111,64,50),(84,85),(99,83),3)
            d.line(s,(225,168,127),(90,87),(87,94),2)
        # Soft side-swept waves; characteristic pale temple lock.
        d.polygon(s,hair,[(22,33),(35,14),(57,9),(78,14),(96,33),(86,31),(69,26),(50,37),(39,61),(31,79)])
        d.arc(s,(122,88,58),(31,16,66,40),.3,2.8,5)
        d.arc(s,(94,60,41),(27,34,47,55),1.2,4.1,4)
        d.polygon(s,(218,209,188),[(66,15),(73,17),(66,29),(56,41),(48,52),(52,35)])
        d.line(s,(244,232,208),(69,17),(58,37),2)
        d.ellipse(s,(183,142,79),(36,70,5,7),1)
        out=pygame.transform.smoothscale(s,(w,h))
    elif name=="body" or any(t in name for t in ("upper","fore","scarf")):
        out.fill((155,169,120,255) if hero=="liana" else (198,116,163,255),special_flags=pygame.BLEND_RGBA_MULT)
    elif hero=="neria" and name in ("head","near_ear","far_ear"):
        out.fill((186,201,221,255),special_flags=pygame.BLEND_RGBA_MULT)
    return out
