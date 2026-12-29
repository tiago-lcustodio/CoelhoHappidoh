"""Locomoção visual por distância e apoio, sem alterar o movimento físico.

O ciclo é finito e normalizado. A animação ainda usa o cache de quadros;
nenhum alvo de IK individual é conservado a cada frame.
"""
import math
from nogard_motion import FOOT_SOLDIERS, shin_length

# Distância (px) percorrida em um ciclo completo, fração de apoio, altura da passada.
GAITS = {
    "happidoh": (148., .26, 9.),
    "form": (145., .26, 8.),
    "forty": (140., .29, 6.),
    "nogard_scout": (64., .56, 8.),
    "nogard_archer": (52., .60, 6.),
    "nogard_guard": (60., .59, 6.),
    "nogard_lancer": (62., .58, 7.),
    "nogard_heavy": (72., .62, 7.),
    "nogard_boss": (76., .58, 8.),
    "wolf": (44., .32, 6.),
    "scorpion": (22., .60, 3.),
    "nogard_cavalry": (74., .36, 9.),
}
ALIASES = {"neria":"happidoh","liana":"form","nogard_boarder":"nogard_lancer", "nogard_mariner":"nogard_archer","camouflage_guard":"nogard_scout"}
GAIT_STATES = frozenset(("walk","patrol","chase","retreat","guard_walk","crouch_walk"))


def gait_spec(actor,state):
    d,stance,lift = GAITS[ALIASES.get(actor,actor)]
    if state in ("guard_walk","crouch_walk"):
        return d*.46,.65,lift*.38
    # Marcha ereta dos heróis: retorno do pé rente ao chão, sem puxar
    # os joelhos para cima como no salto/agachamento.
    if state=="walk" and ALIASES.get(actor,actor) in ("happidoh","form","forty"):
        return d,.5,lift*.38
    return d,stance,lift


def advance_phase(actor,state,phase,dx,facing,previous_facing,horizontal_scale=1.):
    """Integra só a distância real relativa ao chão/plataforma, nunca a entrada."""
    distance,stance,_=gait_spec(actor,state)
    if previous_facing != facing:
        # Espelha a trajetória de apoio dos soldados no ponto correspondente.
        phase = ((stance if ALIASES.get(actor,actor) in FOOT_SOLDIERS else .5)-phase)%1
    return (phase+dx*facing/(distance*horizontal_scale))%1


def foot_path(phase,distance,stance,lift):
    """Apoio linear: x + deslocamento do corpo = constante durante o apoio."""
    p=phase%1
    reach=distance*stance/2
    if p < stance:
        return reach-distance*p,0.
    u=(p-stance)/(1-stance)
    smooth=u*u*(3-2*u)
    return -reach+2*reach*smooth,-lift*math.sin(math.pi*u)


def _rotate(x,y,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return x*c+y*s,-x*s+y*c


def _angle(x,y):
    return math.degrees(math.atan2(x,y))


def _clamp(x,lo,hi):
    return min(hi,max(lo,x))


def _root(rig,local):
    x,y=rig.bones["body"]["offset"]
    dx,dy,a=local["body"]
    return x+dx,y+dy,a


def _joint(rig,local,key,root):
    x,y=rig.bones[key]["offset"]
    dx,dy,_=local[key]
    rx,ry=_rotate(x+dx,y+dy,root[2])
    return root[0]+rx,root[1]+ry


def constrain_pose(rig,state,phase,local,actor):
    """IK de duas peças nos bípedes; apoio analítico das patas de uma peça.

    A âncora do solo é a do rig existente, não a hitbox. Pé em apoio
    percorre para trás exatamente a distância prevista do corpo. A amplitude
    é limitada pelo alcance anatômico (pode sobrar leve deslizamento).
    """
    distance,stance,lift=gait_spec(actor,state)
    if "near_thigh" in rig.bones:
        if state=="walk" and actor in ("happidoh","form","forty"):
            return _upright_walk(rig,phase,local,actor,state)
        if actor in FOOT_SOLDIERS and state in ("patrol","chase","retreat","guard_walk"):
            return _nogard_walk(rig,phase,local,actor,state)
        return _biped(rig,state,phase,local,distance,stance,lift,actor)
    return _creature(rig,phase,local,distance,stance,lift,actor)


def _nogard_walk(rig,phase,local,actor,state):
    """Ciclo humano de apoio duplo: cada sola tem alvo próprio no chão.

    O alvo recua linearmente durante o apoio, passa pelo outro pé no
    balanço e toca o chão adiante. O quadril acompanha o alcance dos
    membros, em vez de levantar a coxa inteira ou deslizar a bota.
    """
    distance,stance,lift=gait_spec(actor,state)
    theta=2*math.pi*phase
    guarded=state=="guard_walk"
    # Inclinação leve à frente e contrarrotação, nunca marcha agachada.
    pitch=(5. if guarded else -3. if actor=="nogard_scout" else -1.8)
    ba=pitch+1.7*math.sin(theta)
    bx=.65*math.sin(theta)
    local["body"]=(bx,0.,ba)
    root=_root(rig,local)
    neutral=rig.clips["idle"]["frames"][0]["pose"]
    targets=[]
    for side,offset in (("near",0.),("far",.5)):
        thigh,boot=side+"_thigh",side+"_boot"
        px,py,_=neutral.get(thigh,(0,0,0))
        local[thigh]=(px,py,0.)
        hx,hy=_joint(rig,local,thigh,root)
        l1=math.hypot(*rig.bones[boot]["offset"])
        l2=shin_length(actor)*rig.part_scales[boot][1]
        x,y=foot_path(phase+offset,distance,stance,lift)
        # O centro da trajetória não segue a oscilação do quadril.
        tx=rig.bones["body"]["offset"][0]+rig.bones[thigh]["offset"][0]+px+x
        ty=rig.ground_y-1+y
        targets.append((thigh,boot,px,py,hx,hy,tx,ty,l1,l2))
    # A perna mais estendida define a altura da pelve. Nos contatos
    # duplos as duas solas permanecem apoiadas; no balanço a outra
    # perna dobra o joelho de verdade, sem transladar o encaixe.
    down=max(ty-hy-math.sqrt(max(1.,(l1+l2-.25)**2-(tx-hx)**2))
             for _,__,px,py,hx,hy,tx,ty,l1,l2 in targets)
    local["body"]=(bx,down,ba)
    for thigh,boot,px,py,hx,hy,tx,ty,l1,l2 in targets:
        dx,dy=tx-hx,ty-hy-down
        dist=_clamp(math.hypot(dx,dy),abs(l1-l2)+.1,l1+l2-.05)
        angle=_angle(dx,dy)
        bend=math.degrees(math.acos(_clamp((l1*l1+dist*dist-l2*l2)/(2*l1*dist),-1.,1.)))
        a=angle+bend
        kx,ky=_rotate(0,l1,a)
        fx,fy=_rotate(0,dist,angle)
        b=_angle(fx-kx,fy-ky)
        local[thigh]=(px,py,a-ba)
        local[boot]=(0.,0.,b-a)
    return local


def _upright_walk(rig,phase,local,actor,state):
    """Passada pendular: pernas quase estendidas, sem IK de agachamento.

    A fase continua vinculada ao deslocamento. A passada tem duas metades
    simétricas e a altura segue a sola mais baixa. Isso troca a antiga
    marcha com longa suspensão por alternância visual de apoio e balanço.
    """
    bx,by,ba=local["body"]
    enemy=actor in FOOT_SOLDIERS
    ba*=.72 if enemy else .60
    # Alternância discreta de peso, sem baixar os dois joelhos.
    bx+=.55*math.sin(2*math.pi*phase)
    local["body"]=(bx,by,ba)
    root=_root(rig,local)
    scales=rig.part_scales
    soles=[]
    distance,stance,lift=gait_spec(actor,state)
    # Heróis mantêm a alternância homologada; soldados prolongam o apoio
    # conforme o peso da armadura. A trajetória de retorno é arredondada.
    neutral=rig.clips["idle"]["frames"][0]["pose"]
    for side,offset in (("near",0.),("far",.5)):
        thigh,boot=side+"_thigh",side+"_boot"
        # Conservar a articulação do quadril na posição neutra do rig.
        px,py,_=neutral.get(thigh,(0,0,0))
        local[thigh]=(px,py,0.)
        hx,hy=_joint(rig,local,thigh,root)
        p=(phase+offset)%1.
        # Pernas em oposição exata: uma vai à frente enquanto a outra
        # retorna. O pé em apoio recua durante meia fase, não só 23%.
        u=max(0.,(p-stance)/(1-stance))
        swing=math.sin(math.pi*u) if p>=stance else 0.
        # Flexão progressiva e elevação curta só no pé em retorno.
        knee=-math.radians(3.+(min(22.,12.+lift*1.5) if enemy else 22.)*swing)
        py-=min(4.,lift)*swing
        local[thigh]=(px,py,0.)
        hx,hy=_joint(rig,local,thigh,root)
        l1=math.hypot(*rig.bones[boot]["offset"])
        l2=(shin_length(actor) if enemy else 19.5)*scales.get(boot,(1.,1.))[1]
        # Dois segmentos com flexão pequena e definida, como um pêndulo.
        vx=l2*math.sin(knee)
        vy=l1+l2*math.cos(knee)
        length=math.hypot(vx,vy)
        reach=min((gait_spec(actor,"patrol")[0]*.28 if enemy else 16.),length*.48)
        # Trajeto mais próximo de velocidade constante no apoio, com
        # transição desacelerada nas extremidades (sem trancos).
        if p<stance:
            u=p/stance
            travel=1-2*u
            rounded=math.cos(math.pi*u)
        else:
            u=(p-stance)/(1-stance)
            travel=2*u-1
            rounded=-math.cos(math.pi*u)
        dx=reach*(.65*travel+.35*rounded)
        a=math.asin(_clamp(dx/length,-.86,.86))-math.atan2(vx,vy)
        local[thigh]=(px,py,math.degrees(a)-ba)
        local[boot]=(0.,0.,math.degrees(knee))
        soles.append(hy+length*math.cos(a+math.atan2(vx,vy)))
    local["body"]=(bx,by+rig.ground_y-1-max(soles),ba)
    return local


def _biped(rig,state,phase,local,distance,stance,lift,actor):
    root=_root(rig,local)
    scales=getattr(rig,"part_scales",{})
    targets=[]
    center=rig.size[0]/2
    for side,offset in (("near",0.),("far",.5)):
        thigh=side+"_thigh";boot=side+"_boot"
        b=rig.bones[boot]
        l1=math.hypot(*b["offset"])
        # Centro da sola, no sistema local da peça (não sua caixa).
        l2=(19.5 if actor in ("happidoh","form","forty") else
            21.0 if actor in ("nogard_heavy","nogard_boss") else 16.5)
        l2*=scales.get(boot,(1.,1.))[1]
        x,l=foot_path(phase+offset,distance,stance,lift)
        hx,hy=_joint(rig,local,thigh,root)
        targets.append((thigh,boot,center+x+(2 if side=="far" else -2),
                        rig.ground_y-1+l,l1,l2,hx,hy))
    # A postura compacta e a IA conservam o IK original de apoio.
    down=0.
    for _,__,x,y,l1,l2,hx,hy in targets:
        if y>=rig.ground_y-2:
            reach=max(1.,l1+l2-.8)
            available=math.sqrt(max(0.,reach*reach-(x-hx)**2))
            down=max(down,y-hy-available)
    down=_clamp(down,0.,8.)
    bx,by,ba=local["body"]
    local["body"]=(bx,by+down,ba)
    for thigh,boot,x,y,l1,l2,hx,hy in targets:
        hy+=down
        dx,dy=x-hx,y-hy
        dist=_clamp(math.hypot(dx,dy),abs(l1-l2)+.2,l1+l2-.15)
        theta=_angle(dx,dy)
        # Joelho avança naturalmente, enquanto a sola retorna ao piso.
        bend=math.degrees(math.acos(_clamp((l1*l1+dist*dist-l2*l2)/(2*l1*dist),-1,1)))
        a=theta+bend
        kx,ky=_rotate(0,l1,a)
        tx,ty=_rotate(0,dist,theta)
        b=_angle(tx-kx,ty-ky)
        px,py,_=local[thigh]
        local[thigh]=(px,py,a-ba)
        local[boot]=(0,0,b-a)
    return local


def _creature(rig,phase,local,distance,stance,lift,actor):
    root=_root(rig,local)
    if actor=="scorpion":
        # Trípodes alternados. Cada pata é uma peça, não um joelho humano.
        legs=[(f"{side}{i}",(i%2)*.5+(0 if side=="near" else .5))
              for side in ("near","far") for i in range(3)]
        length=12.
    else:
        # Lobo: pares diagonais. Cavalo: posteriores e anteriores defasados.
        legs=[("near_hind",0.),("far_front",.5 if actor=="nogard_cavalry" else 0.),
              ("far_hind",.5),("near_front",.20 if actor=="nogard_cavalry" else .5)]
        length=34.5 if actor=="nogard_cavalry" else 17.5
    for key,offset in legs:
        x,l=foot_path(phase+offset,distance,stance,lift)
        hx,hy=_joint(rig,local,key,root)
        # O apoio é medido a partir do ponto neutro da pata (posição do osso
        # sem a oscilação corporal), para não somar o balanço à trajetória.
        neutral=rig.bones["body"]["offset"][0]+rig.bones[key]["offset"][0]
        dx=neutral+x-hx
        dy=rig.ground_y-1+l-hy
        a=_clamp(_angle(dx,dy),-55.,55.)
        tipx,tipy=_rotate(0,length,a)
        # Pequena flexão simulada na articulação da peça única.
        cx,cy=_rotate(_clamp(dx-tipx,-3.,3.),_clamp(dy-tipy,-6.,4.),-root[2])
        ox,oy,_=local[key]
        local[key]=(ox+cx,oy+cy,a-root[2])
    return local
