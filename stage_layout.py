"""Planta determinística de trechos; sem dependência de Pygame."""
from dataclasses import dataclass, replace
import random
from itertools import combinations
from stage_catalog import CAVALRY_STAGES, MARITIME_STAGES

LEVEL_WIDTH = 15600
LEGACY_WIDTH = 10400
GROUND_Y = 550
LOWER_Y = 692
DECK_DEPTH = 22
MAX_GAP = 116
MAX_STEP = 76
MAX_ESCARPMENT = 144
MAX_CLIFF = 1100
VERTICAL_RATIO = 1/3
TUNNEL_DEPTH = LOWER_Y - GROUND_Y
TUNNEL_STEP = 14
RUNWAY = 150
MIN_HEADROOM = 88

TUNNEL_NAMES = {
    "deep_forest": "Galeria de raízes",
    "meadow": "Passagem sob os terraços",
    "desert": "Gruta de arenito",
    "ships": "Passagem pelo porão",
    "dark_castle": "Galeria da fortaleza",
    "wetland": "Refúgio sob os baixios",
}


@dataclass(frozen=True)
class Segment:
    index: int
    x: int
    width: int
    y: int
    gap: int
    kind: str
    lift: bool = False

    @property
    def right(self):
        return self.x + self.width


def legacy_base_layout(stage_id, theme, seed):
    """Sorteia dimensões e módulos, com entradas e saídas reservadas.

    O caminho principal não depende de nenhum módulo opcional. Todas
    as variações preservam a mesma faixa de saltos e desníveis.
    """
    rng = random.Random(seed)
    tunnels = {rng.choice((2, 3))}
    if stage_id >= 3:
        tunnels.add(rng.choice((6, 7)))
    fixed = {0: "quiet", 1: "bridge", 4: "ruins" if stage_id >= 3 else "terraces", 5: "lookout"}
    if stage_id >= 11:
        tunnels.add(9)
    if stage_id in CAVALRY_STAGES:
        fixed[8] = "quiet"  # faixa de carga, sem teto baixo
    modules = ("quiet", "terraces", "bridge", "lookout")
    if stage_id >= 3:
        modules += ("ruins", "terraces")
    if stage_id >= 11:
        modules += ("ruins","ruins","bridge")
    result = []
    x, y, i = 0, GROUND_Y, 0
    while x < LEGACY_WIDTH - 1900:
        width = rng.randint(680 if i == 1 else 650, 820)
        y = max(530, min(560, y + rng.choice((-12, 0, 0, 12)))) if i else GROUND_Y
        kind = "tunnel" if i in tunnels else fixed.get(i, rng.choice(modules))
        tunnel_gap = i in tunnels or i + 1 in tunnels
        if tunnel_gap:
            gap = 96 if theme == "desert" else 112
        else:
            gap = rng.randint(85, MAX_GAP) if theme == "ships" else rng.randint(64, 96 if theme == "desert" else MAX_GAP)
            if i == 0:
                gap = 96 if theme == "desert" else 108
        lift = not tunnel_gap and gap >= (90 if theme == "desert" else 100) and (i == 0 or rng.random() < .55)
        result.append(Segment(i, x, width, y, gap, kind, lift))
        x += width + gap
        i += 1
    final_y = GROUND_Y if abs(y-GROUND_Y) <= 18 else y
    result.append(Segment(i, x, LEGACY_WIDTH-x, final_y, 0, "arena"))
    return tuple(result)


def legacy_make_layout(stage_id, theme, seed):
    """Relevo por setor, sem alterar identidades de módulos ou recompensas.

    Uma subida/descida contínua é composta de patamares. As bordas dos
    túneis conservam desnível pequeno e o maior salto obrigatório é limitado.
    """
    layout = legacy_base_layout(stage_id, theme, seed)
    rng = random.Random(seed ^ 0x21A17 ^ (stage_id*0x9E37))
    limit = min(MAX_STEP, 34 + 3*stage_id)
    if theme == "desert":
        limit = min(limit, 52)  # vento desfavorável + herói de um salto
    turn = len(layout)//2 + rng.choice((-1, 0, 1))
    direction = rng.choice((-1, 1))
    # Escarpas em setores mais avançados: um patamar intermediário
    # preenche o vão e divide a diferença em dois saltos curtos.
    eligible = [i for i in range(2,len(layout)-1)
                if not layout[i-1].lift and
                "tunnel" not in (layout[i-1].kind,layout[i].kind)]
    rng.shuffle(eligible)
    escarpments = set(eligible[:min(3,(stage_id-1)//5)])
    y = GROUND_Y
    result = [layout[0]]
    for i, seg in enumerate(layout[1:], 1):
        previous = layout[i-1]
        bound = min(TUNNEL_STEP, 10+stage_id) if "tunnel" in (previous.kind,seg.kind) else limit
        if i in escarpments:
            bound = min(MAX_ESCARPMENT, 96+stage_id*3)
            magnitude = rng.randint(max(MAX_STEP+2,bound-16),bound)
        else:
            magnitude = rng.randint(max(4, bound*3//4), bound)
        sign = direction if i <= turn else -direction
        y = max(140, min(980, y + sign*magnitude))
        result.append(replace(seg,y=y))
    return tuple(result)

# Cada fase tem uma assinatura topográfica, não apenas um tema visual.
# -1 = subida, +1 = descida; os setores tardios têm maior amplitude.
PROFILES = (
    (-1,-1,1,1), (1,1,-1,1,-1), (-1,1,1,-1,-1), (1,-1,-1,-1,1),
    (-1,-1,1,-1,1), (1,1,1,-1,-1), (-1,1,-1,1), (1,1,-1,-1,1),
    (-1,-1,-1,1,1), (1,-1,-1,1,-1), (-1,-1,1,1,-1),
    (1,1,1,-1,-1,-1), (1,-1,1,1,-1), (-1,-1,1,-1,-1,1),
    (1,1,-1,-1,-1), (-1,1,1,1,-1,-1), (1,-1,1,-1,1),
    (-1,-1,-1,1,1,1), (1,1,-1,1,-1,-1), (-1,-1,1,-1,1,-1),
    (1,-1,1,-1), (1,-1,1,-1), (-1,1,-1,1), (-1,-1,1,-1,1), (1,-1,-1,1,-1),
    (1,1,-1,-1,1,-1), (1,-1,1,1,-1,-1), (-1,-1,1,-1,1), (-1,-1,-1,1,-1,1), (1,-1,-1,1,-1,-1),
)


def base_layout(stage_id, theme, seed, classic=False):
    rng = random.Random(seed ^ (stage_id*0x9E3779B1))
    sea = stage_id in MARITIME_STAGES
    # Cada identidade alterna extensões de terreno, não só alturas.
    # L=clareira/pátio, M=plataforma ampla, S=degrau de terreno compacto.
    patterns = (
        "LSSMLLSM", "LMLSSSML", "LMMLSSLM", "LSSMSSLL", "LMLSMSML",
        "LSSSMLML", "LMLMSSML", "LMLLSSML", "LSSLLMSM", "LMSMSSLL",
        "LSSSLLMS", "LMSSMLSS", "LMLSLMML", "LSSMSSLM", "LMSLSSML",
        "LLSMLMLS", "LMLMLSML", "LSSSSMLL", "LMLMSLML", "LSSMLSSM",
        "LMLMLMSL", "LMLMMLML", "MLMLMLML", "LSSSSMLM", "LSSMLMSL",
        "LSSMLSLM", "LLMSLSSM", "LMLSSMLS", "LSSSMLSL", "LSMLMLSS",
    )
    from stage_identity import identity, sector, module_pool
    design=identity(stage_id)
    pattern=patterns[stage_id-1]
    dimensions=[]
    x=0
    while x < LEVEL_WIDTH-2900:
        i=len(dimensions)
        group=design.widths[sector(x/(LEVEL_WIDTH-2900))]
        token=pattern[i%len(pattern)] if classic else group[i%len(group)]
        if i==0 and not classic and not sea:
            w=rng.randint(*( (1130,1330) if stage_id==1 else {"L":(950,1280),"M":(650,880),"S":(490,690)}[token] ))
        elif sea:
            w=rng.randint(650,870) if classic else rng.randint(*({"L":(900,1200),"M":(650,850),"S":(520,640)}[token]))
        elif i==0 or i==8 and stage_id in CAVALRY_STAGES:
            w=rng.randint(800,1080)
        else:
            w=rng.randint(*( {"L":(900,1280),"M":(650,870),"S":(310,480)}[token] ))
        gap=rng.randint(64,96 if theme=="desert" else MAX_GAP) if token!="S" or sea else rng.randint(64,88)
        if not classic and i%4==3 and w<650:w=rng.randint(660,820)
        dimensions.append((x,w,gap))
        x+=w+gap
    n=len(dimensions)
    # Reservar um acesso elevado inicial, mas sem repetir posições fixas.
    wide=[i for i,(_,w,_) in enumerate(dimensions) if w>=650 and i>0]
    first=next(i for i in wide if i>=1)
    wanted=1 if stage_id<3 else 2 if stage_id<11 else 3
    candidates=[i for i in wide if i>first and i<n-1 and not (stage_id in CAVALRY_STAGES and i==8)]
    choices=[group for group in combinations(candidates,wanted)
             if all(b-a>1 for a,b in zip(group,group[1:]))]
    if not choices:
        candidates=[i for i in range(first+1,n-1) if not (stage_id in CAVALRY_STAGES and i==8)]
        choices=[group for group in combinations(candidates,wanted)
                 if all(b-a>1 for a,b in zip(group,group[1:])) and
                 len(set(wide)-set(group)-{first,8})>=2]
    if classic:
        tunnels=set(rng.choice(choices))
    else:
        # Preferências por setor, com pequena variação de semente.
        targets=design.galleries
        tunnels=set(min(choices,key=lambda g:sum(abs(dimensions[i][0]/LEVEL_WIDTH-t) for i,t in zip(g,targets))+rng.random()*.14))
    free=[i for i in wide if i>first and i not in tunnels]
    bridge,lookout=rng.sample(free,2)
    fixed={0:"quiet",first:("terraces" if stage_id<=5 else ("quiet","terraces","ruins","lookout","bridge")[stage_id%5]),bridge:"bridge",lookout:"lookout"}
    if not classic:fixed[first]=design.modules[0] if design.modules[0]!="quiet" else ("quiet" if stage_id>1 else "terraces")
    if stage_id in CAVALRY_STAGES:
        fixed[8]="quiet"
        if 8 in tunnels:
            # A patrulha de cavalaria necessita de chão firme.
            tunnels.remove(8)
            replacement=next(i for i in free if i not in fixed and all(abs(i-j)>1 for j in tunnels))
            tunnels.add(replacement)
        if bridge==8 or lookout==8:
            fixed[next(i for i in free if i not in fixed and i not in tunnels)]="bridge" if bridge==8 else "lookout"
    pool=["quiet","terraces","bridge","lookout","terraces","quiet"]
    if stage_id>=3:pool+=["ruins","terraces"]
    if stage_id>=6:pool+=["lookout" if theme in ("deep_forest","ships","dark_castle") else "terraces","ruins"]
    result=[]
    for i,(x,w,gap) in enumerate(dimensions):
        kind="tunnel" if i in tunnels else fixed.get(i,"quiet" if i<first or w<650 else rng.choice(pool if classic else module_pool(stage_id,x/LEVEL_WIDTH)))
        tunnel_gap=i in tunnels or i+1 in tunnels
        # Lifts only bridge actual wide gaps, never placed in open terrain.
        if tunnel_gap:desired=96 if theme=="desert" else 112
        elif i==0:desired=96 if theme=="desert" else 108
        else:desired=gap
        # Recalculate x after gap adjustments.
        x=result[-1].right+result[-1].gap if result else 0
        lift=not tunnel_gap and (i==0 or sea or w>=650 and dimensions[min(i+1,n-1)][1]>=650) and desired>=(90 if theme=="desert" else 100) and (i==0 or rng.random()<.38)
        result.append(Segment(i,x,w,GROUND_Y,desired,kind,lift))
    x=result[-1].right+result[-1].gap
    result.append(Segment(n,x,LEVEL_WIDTH-x,GROUND_Y,0,"arena"))
    return tuple(result)


def make_layout(stage_id, theme, seed, legacy=False, classic=False):
    if legacy:return legacy_make_layout(stage_id,theme,seed)
    layout=base_layout(stage_id,theme,seed,classic)
    if stage_id in MARITIME_STAGES:
        # Conveses quase nivelados, sem escarpas sólidas no mar aberto.
        rng=random.Random(seed ^ 0xB047)
        result=[layout[0]]
        for seg in layout[1:]:
            prev=result[-1]
            y=max(510,min(590,prev.y+rng.randint(-12,12) if "tunnel" in (prev.kind,seg.kind)
                         else GROUND_Y+rng.randint(-35,35)))
            result.append(replace(seg,y=y))
        return tuple(result)
    from difficulty_curve import relief
    scale=relief(stage_id)
    # A topografia da rota principal distingue planícies, falésias e muralhas.
    if not classic and stage_id>=6:
        scale*= {"ships":.63,"wetland":.72,"meadow":.78,"dark_castle":.87,"desert":.96,"deep_forest":1.0}[theme]
    rng=random.Random(seed ^ 0x21A17 ^ (stage_id*0x9E37))
    profile=PROFILES[stage_id-1]
    # Terreno de verdade: encostas com degraus curtos, ravinas, planaltos
    # e mudanças de direção em diferentes trechos. Passo intermediário
    # divide escarpas; poços de galerias continuam com bordas alinhadas.
    limit=110 if theme=="desert" else 138
    y=GROUND_Y
    result=[layout[0]]
    for i,seg in enumerate(layout[1:],1):
        prev=result[-1]
        sign=profile[min(len(profile)-1,(i-1)*len(profile)//(len(layout)-1))]
        if "tunnel" in (prev.kind,seg.kind):
            magnitude=rng.randint(4,TUNNEL_STEP)
        elif prev.lift:
            magnitude=rng.randint(18,46)
        elif theme=="ships":
            magnitude=rng.randint(24,72)
        elif prev.width<650 or seg.width<650:
            magnitude=rng.randint(85,limit)
        else:
            magnitude=rng.randint(52,100 if theme!="desert" else 76)
        if "tunnel" not in (prev.kind,seg.kind):magnitude=max(3,round(magnitude*(.45+.55*scale)))
        new_y=y+sign*magnitude
        # Não saturar a inclinação: refletir nas cotas-limite.
        if new_y<60 or new_y>1180:
            new_y=y-sign*magnitude
        y=new_y
        result.append(replace(seg,y=y))
    # Patamares de altitude: desloca blocos completos, preservando os
    # desníveis locais de túneis e elevadores. O perfil varia por fase.
    edges=[i for i in range(2,len(result)-2) if not result[i-1].lift
           and "tunnel" not in (result[i-1].kind,result[i].kind)]
    n=len(edges)
    if n>=2:
        sign=rng.choice((-1,1))
        if n>=6:
            outer=max(1,n//4)
            middle=n-2*outer
            amplitude=min(1550,850*outer,425*middle)
            legs=((outer,sign*amplitude),(middle,-sign*amplitude),(outer,0))
        else:
            first=n//2
            amplitude=min(1550,850*first)
            legs=((first,sign*amplitude),(n-first,0))
        offsets=[0];prev=0
        for count,target in legs:
            target=round(target*scale)
            offsets.extend(round(prev+(target-prev)*i/count) for i in range(1,count+1))
            prev=target
        group=0
        for i,seg in enumerate(result):
            if group<n and i==edges[group]:group+=1
            result[i]=replace(seg,y=seg.y+offsets[group])
    return tuple(result)
