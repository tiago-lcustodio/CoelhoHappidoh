"""Peças originais para as duas companheiras opcionais, sobre o rig já homologado."""
import pygame

def part(source,hero,name,region):
    out=source.copy()
    if hero=="liana" and name=="head":
        # Face élfica, pele acobreada, cabelo escuro e mecha branca.
        w,h=out.get_size();out.fill((0,0,0,0))
        def p(x,y):return (round(w*x),round(h*y))
        def poly(c,pts):pygame.draw.polygon(out,c,[p(*pt) for pt in pts])
        poly((45,32,28),[(.14,.40),(.12,.12),(.38,.03),(.72,.12),(.85,.38),(.75,.92),(.26,.94)])
        poly((175,112,78),[(.29,.28),(.68,.24),(.78,.47),(.94,.56),(.78,.64),(.72,.86),(.44,.93),(.29,.72)])
        poly((175,112,78),[(.31,.54),(.02,.29),(.10,.61),(.35,.72)])
        poly((96,60,43),[(.12,.42),(.22,.59),(.29,.61)])
        poly((68,49,39),[(.17,.18),(.44,.07),(.72,.14),(.75,.32),(.54,.24),(.34,.42),(.28,.70)])
        poly((224,218,203),[(.49,.13),(.58,.13),(.52,.36),(.44,.47)])
        pygame.draw.line(out,(48,39,30),p(.60,.45),p(.74,.45),max(1,w//15))
        pygame.draw.line(out,(109,63,51),p(.66,.76),p(.76,.76),max(1,w//20))
        pygame.draw.line(out,(226,159,127),p(.69,.73),p(.67,.81),max(1,w//26))
    elif name=="body" or any(t in name for t in ("upper","fore","scarf")):
        out.fill((135,194,117,255) if hero=="liana" else (198,116,163,255),special_flags=pygame.BLEND_RGBA_MULT)
    elif hero=="neria" and name in ("head","near_ear","far_ear"):
        out.fill((186,201,221,255),special_flags=pygame.BLEND_RGBA_MULT)
    return out
