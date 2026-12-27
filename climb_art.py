"""Vista posterior dos três oleakes na escada, com apoios em degraus reais.

A pose é exclusivamente visual. Os 36 px do ciclo correspondem a dois
degraus de 18 px; o pé/mão apoiado permanece imóvel no espaço durante
metade do ciclo, enquanto o membro oposto procura o próximo degrau.
"""
import math
import pygame

RUNG_SPACING=18
CYCLE_DISTANCE=2*RUNG_SPACING
SCALE=3
# Paleta da arte vetorial original de Aurenval, não da versão de contingência.
PALETTES={
    "happidoh":((161,117,77),(204,162,117),(91,59,43),(128,85,53),(101,75,53),(148,116,75),(48,59,73),12,13,26),
    "form":((196,191,180),(236,230,215),(149,144,136),(198,192,181),(61,76,102),(101,116,141),(54,73,94),14,14,24),
    "forty":((189,113,73),(220,157,111),(148,75,43),(198,116,65),(82,92,69),(120,129,102),(56,68,93),16,16,23),
}
PALETTES.update(neria=((142,125,108),(228,209,181),(69,51,40),(108,78,50),(103,55,76),(143,86,110),(190,151,78),12,13,23),
    liana=((174,113,77),(224,160,118),(64,45,34),(218,213,198),(61,89,56),(107,130,77),(76,68,43),13,12,0))
INK=(52,41,34)
BOOT=(61,49,39)
BOOT_LIGHT=(133,109,77)
BELT=(76,54,38)
METAL=(200,169,106)

def phase_at(top,feet):
    return ((top-feet)%CYCLE_DISTANCE)/CYCLE_DISTANCE

def contact(phase,side,hand=False):
    """y relativo aos pés físicos. q<.5: ponto de contato fixo no mundo."""
    q=(phase+(.5 if side>0 else 0)+(.5 if hand else 0))%1
    # Durante a recuperação, deslocar suavemente o membro ao novo degrau.
    if q<.5:return (-72 if hand else -18)+q*CYCLE_DISTANCE,True
    t=(q-.5)*2
    ease=t*t*(3-2*t)
    return (-54 if hand else 0)-18*ease,False

def render(hero,phase,size=(144,122),ground=102,top_clearance=None,directory=None):
    # Poses traseiras desenhadas em alta resolução e reduzidas uma vez.
    surf=pygame.Surface((size[0]*SCALE,size[1]*SCALE),pygame.SRCALPHA)
    d=pygame.draw
    fur,light,hair,hairlight,coat,coatlight,scarf,shoulder,headw,earlen=PALETTES[hero]
    cx=size[0]/2; cy=ground
    from character_art import rear_parts
    rear_head,rear_body=rear_parts(directory,hero) if directory is not None else (None,None)
    earlen=min(earlen,ground-68)
    # Adaptação de âncora para o fallback, preservando a mesma escala lógica.
    def xy(p):return round((cx+p[0])*SCALE),round((cy+p[1])*SCALE)
    def pts(ps):return [xy(p) for p in ps]
    def poly(ps,color,outline=INK,width=1):
        pl=pts(ps);d.polygon(surf,color,pl)
        if outline:d.lines(surf,outline,True,pl,max(1,round(width*SCALE)))
    def line(ps,color,width=1):
        d.lines(surf,color,False,pts(ps),max(1,round(width*SCALE)))
    def ellipse(x,y,w,h,color,outline=INK,width=1):
        r=pygame.Rect(*xy((x,y)),round(w*SCALE),round(h*SCALE))
        d.ellipse(surf,color,r)
        if outline:d.ellipse(surf,outline,r,max(1,round(width*SCALE)))
    def limb(a,b,c,w,color,bright):
        # Segmentos afunilados, junta preenchida: nenhum braço solto.
        for p,q in ((a,b),(b,c)):
            line((p,q),INK,w+2)
            ellipse(p[0]-w/2-1,p[1]-w/2-1,w+2,w+2,INK,None)
        for p,q in ((a,b),(b,c)):
            line((p,q),color,w)
            ellipse(p[0]-w/2,p[1]-w/2,w,w,color,None)
            line(((p[0]-.8,p[1]),(q[0]-.8,q[1])),bright,1)
    sway=1.3*math.sin(phase*math.tau)
    bob=.7*math.cos(phase*math.tau*2)
    torso_y=-48+bob
    hip_y=-29+bob
    if hero=="liana":
        torso_y-=12;hip_y-=6
    # As botas apontam para a escada. Solas e mãos são apoiadas em rungs.
    for s in (-1,1):
        fy,planted=contact(phase,s)
        footx=s*(9 if planted else 7.5)
        knee=(s*(13 if hero!="forty" else 16)+sway*.35,(hip_y+fy)/2-3)
        hip=(s*(shoulder*.43)+sway,hip_y)
        ankle=(footx,fy-5)
        limb(hip,knee,ankle,8 if hero!="forty" else 10,(99,87,69),(148,130,97))
        poly([(footx-5,fy-12),(footx+4,fy-12),(footx+5,fy-3),(footx+5,fy-1),(footx-5,fy-1),(footx-6,fy-4)],BOOT)
        line([(footx-4,fy-8),(footx+4,fy-8)],BOOT_LIGHT,2)
        line([(footx-4,fy-2),(footx+4,fy-2)],(39,35,31),2)
    # Braços vêm de ombros visíveis e terminam sobre as laterais dos degraus.
    hands=[]
    for s in (-1,1):
        hy,planted=contact(phase,s,True)
        if top_clearance is not None:
            # Últimos degraus: os punhos passam a segurar as extensões dos
            # montantes, sem procurar um degrau acima da escada.
            hy=max(hy,-top_clearance-30)
        hx=s*(15 if planted else 13)
        sh=(s*shoulder+sway,torso_y-7)
        elbow=(s*(21 if hero=="forty" else 19), (sh[1]+hy)/2+7)
        wrist=(hx,hy+3)
        limb(sh,elbow,wrist,8 if hero!="forty" else 10,coat,coatlight)
        line([(elbow[0]-3,elbow[1]+1),(elbow[0]+3,elbow[1]+1)],(196,181,151),2.5)
        hands.append((hx,hy,planted))
    # Casaco e equipamento vistos de costas, em vez de peito de perfil.
    sw=shoulder
    if rear_body is not None:
        # Peça pintada por cima dos membros; as mãos continuam ancoradas
        # aos degraus, calculados pela função contact.
        w,h=(2*sw+4),int(hip_y-torso_y+23)
        image=pygame.transform.smoothscale(rear_body,(round(w*SCALE),round(h*SCALE)))
        surf.blit(image,xy((sway-w/2,torso_y-13)))
    else:
        poly([(-sw+sway,torso_y-10),(-sw-2+sway,torso_y+2),(-sw+1+sway,hip_y+2),
              (-sw+sway,hip_y+9),(-3+sway,hip_y+7),(0+sway,hip_y+3),
              (3+sway,hip_y+7),(sw+sway,hip_y+9),(sw-1+sway,hip_y+2),
              (sw+2+sway,torso_y+2),(sw+sway,torso_y-10),
              (7+sway,torso_y-13),(-7+sway,torso_y-13)],coat)
        poly([(-sw+sway,torso_y-8),(-sw+4+sway,torso_y+1),(-sw+3+sway,hip_y+5),
              (-sw+sway,hip_y+8)],coatlight,None)
        line([(sway,torso_y-9),(sway,hip_y-1)],coatlight,.8)
        line([(-sw+2+sway,hip_y-1),(sw-2+sway,hip_y-1)],BELT,5)
        for sign in (-1,1):
            line([(sign*(sw-4)+sway,torso_y-8),(sign*(sw-5)+sway,hip_y-3)],BELT,3)
            line([(sign*(sw-4)+sway,torso_y-8),(sign*(sw-5)+sway,hip_y-3)],BOOT_LIGHT,.8)
    # Equipamentos guardados: deixam as duas mãos livres.
    if hero=="forty":
        poly([(-10,torso_y-4),(0,torso_y-7),(10,torso_y-4),(9,hip_y+1),(0,hip_y+9),(-9,hip_y+1)],(90,112,83))
        poly([(-7,torso_y-2),(0,torso_y-4),(7,torso_y-2),(6,hip_y),(0,hip_y+5),(-6,hip_y)],(114,134,101))
        ellipse(-3,torso_y+5,6,6,METAL)
    elif hero=="liana":
        # Capa curta bordada e aljava nas costas, em vez da bolsa oleake.
        poly([(-12+sway,torso_y-11),(9+sway,torso_y-11),(11+sway,hip_y+9),
              (1+sway,hip_y+12),(-13+sway,hip_y+8)],(72,82,45))
        line([(-12+sway,torso_y-8),(-13+sway,hip_y+7),(1+sway,hip_y+10),(10+sway,hip_y+7)],(182,147,71),1.5)
        for y in range(round(torso_y),round(hip_y+5),5):
            line([(-12+sway,y),(-8+sway,y-2)],(163,132,65),1)
        poly([(0+sway,torso_y-7),(6+sway,torso_y-9),(17+sway,hip_y+4),(10+sway,hip_y+8)],BELT)
        line([(5+sway,torso_y-9),(15+sway,hip_y+5)],BOOT_LIGHT,2)
        for k in range(3):
            line([(2+k*2+sway,torso_y-8),(k*2+sway,torso_y-22+k)],(213,195,153),1.6)
    elif hero=="neria":
        line([(-12,torso_y-23),(12,hip_y+15)],(58,39,26),4)
        line([(-12,torso_y-23),(12,hip_y+15)],(158,112,66),2.2)
        line([(-10,torso_y-19),(-7,torso_y-14)],(201,167,100),3)
    elif hero=="form":
        poly([(3,torso_y-6),(9,torso_y-7),(13,hip_y+5),(7,hip_y+6)],(126,103,71))
        for k in range(3):line([(5+k*2,torso_y-6),(4+k*2,torso_y-13)],(153,172,181),1.5)
    else:
        poly([(5,torso_y+2),(9,torso_y),(16,hip_y+8),(12,hip_y+10)],BELT)
        line([(5,torso_y+2),(2,torso_y-5)],(167,133,82),3)
        line([(1,torso_y+1),(8,torso_y-3)],METAL,2)
    # Cabeça e orelhas posteriores; sem olhos ou focinho voltados à câmera.
    hy=-65+bob; hx=sway*.7; ear_sway=.8*math.sin(phase*math.tau-.6)
    if rear_head is not None:
        # A cabeça traseira já incorpora orelhas e cabelo, sem rosto visível.
        h=43 if hero!="forty" else 40
        w=min(2*headw+8,h*rear_head.get_width()/rear_head.get_height())
        image=pygame.transform.smoothscale(rear_head,(round(w*SCALE),round(h*SCALE)))
        surf.blit(image,xy((hx-w/2,hy+10-h)))
    else:
        if hero=="liana":
            hy-=14
            for sign in (-1,1):
                poly([(hx+sign*8,hy-3),(hx+sign*17,hy-7),(hx+sign*12,hy+5)],fur)
            ellipse(hx-12,hy-13,24,26,hair)
            for sign in (-1,1):
                for i in range(3):
                    x=hx+sign*(5+i*3); y=hy-5+i*4
                    ellipse(x-5,y,10,20,hair)
                    line([(x-1,y+1),(x+2,y+6),(x-2,y+11),(x+1,y+15)],(102,72,47),1.4)
            line([(hx-8,hy-10),(hx-12,hy-5),(hx-10,hy+1)],hairlight,2)
        for s in (() if hero=="liana" else (-1,1)):
            ex=hx+s*7
            poly([(ex-4,hy-5),(ex-6+s*2+ear_sway,hy-earlen+5),
                  (ex-4+s*2+ear_sway,hy-earlen),(ex+3+s*2+ear_sway,hy-earlen-1),
                  (ex+5+s*2+ear_sway,hy-earlen+5),(ex+4,hy-5)],fur)
            line([(ex-2+s*2+ear_sway,hy-earlen+4),(ex-1,hy-9)],light,2)
        if hero!="liana":
            ellipse(hx-headw,hy-11,headw*2,23,fur)
            poly([(hx-headw,hy-4),(hx-headw+1,hy-10),(hx-8,hy-13),
                  (hx-5,hy-15),(hx,hy-12),(hx+5,hy-15),(hx+9,hy-11),
                  (hx+headw,hy-8),(hx+headw,hy+2),(hx+8,hy+8),
                  (hx+4,hy+5),(hx,hy+10),(hx-5,hy+5),(hx-9,hy+7),(hx-headw,hy+2)],hair)
            line([(hx-9,hy-8),(hx-4,hy-10),(hx-6,hy-3),(hx+1,hy-8)],hairlight,1.5)
            line([(hx+2,hy-9),(hx+6,hy-6),(hx+4,hy-1),(hx+10,hy-5)],hairlight,1.2)
            poly([(hx-11,hy+8),(hx+11,hy+8),(hx+10,hy+15),(hx-10,hy+15)],scarf)
            poly([(hx-7,hy+12),(hx+1,hy+13),(hx-4+sway,hy+31),(hx-12+sway,hy+27)],scarf)
            line([(hx-7,hy+15),(hx-8+sway,hy+27)],(124,138,143),1)
    # Dedos sobre a madeira; durante o avanço a mão se afasta discretamente.
    for x,y,planted in hands:
        ellipse(x-4,y-4,8,8,fur)
        line([(x-2,y-1),(x-2,y+2)],light,1)
        line([(x+1,y-1),(x+1,y+2)],hair,1)
    return pygame.transform.smoothscale(surf,size)
