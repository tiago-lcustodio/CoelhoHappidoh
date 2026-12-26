"""Patamares encadeados e galerias interligadas; IDs de loot independentes."""
import random
import pygame
from exploration import Ladder,Vine,Portal
from treasure import Chest

def install(level,theme):
    if level.get("maritime") or level["stage_id"]<4:return
    rng=random.Random(level["seed"]^0x4A12)
    level["vertical_routes"]=[]
    # Dois conjuntos com quatro patamares, um vão de cipó e retorno por
    # escada. Instalar somente onde a coluna inteira está livre.
    options=[]
    air_corridors=[]
    for r in level["lookouts"]:
        base=next(g for g in level["ground"] if g.left<=r.left and r.right<=g.right)
        air_corridors.append(pygame.Rect(r.left-230,base.top-460,r.width+430,460))
    if not level.get("classic_layout") and "sky_route" in level:
        a,b=level["sky_route"]
        air_corridors.append(pygame.Rect(a.left-30,a.top-265,b.right-a.left+60,350))
    for base in level["ground"][1:-1]+level["ground"][:1]:
        if base.height<=36 or base.width<780:continue
        for x in range(base.left+150,base.right-150-480+1,40):
            y=base.top
            a=pygame.Rect(x,y-165,140,22)
            b=pygame.Rect(x,y-365,125,22)
            c=pygame.Rect(b.right+205,y-365,130,22)
            lower=pygame.Rect(c.left-8,y-180,148,22)
            # Bases das escadas apoiadas nos patamares inferiores.
            a.width=188; lower.x=c.left-62;lower.width=202
            ls=(Ladder(a.left-29,a.top,y,a.left+25),
                Ladder(b.right+29,b.top,a.top,b.right-25),
                Ladder(c.left-29,c.top,lower.top,c.left+25))
            shaft=[pygame.Rect(l.x-21,l.top-72,42,l.bottom-l.top+72) for l in ls]
            rects=(a,b,c,lower)
            clear=pygame.Rect(x-70,y-625,c.right-x+125,625)
            # Espaço livre também nas áreas de balanço e de salto.
            if any(clear.colliderect(p) for p in level["platforms"]):continue
            if any(r.colliderect(corridor) for r in rects for corridor in air_corridors):continue
            if clear.colliderect(level["camp"]):continue
            if any(any(sh.colliderect(p) for p in rects) for sh in shaft):continue
            if any(abs(o.x-x)<160 and abs(o.feet-y)<90 for o in (*level["portals"],*level["hatches"],*level["secret_doors"])):continue
            options.append((base,rects,ls,clear))
    rng.shuffle(options)
    for base,rects,ls,clear in options:
        if any(clear.colliderect(p) for p in level["platforms"]):continue
        a,b,c,lower=rects
        # Rope bends between the high platforms and falls onto the lower tier.
        v=Vine((b.right+c.left)//2,b.top-210,165,b.top,theme in ("deep_forest","meadow","wetland"))
        level["platforms"].extend(rects)
        level["ledges"].extend((p,base.top,"patamar") for p in rects)
        level["ladders"].extend(ls)
        level["sky_vines"].append(v)
        i=len(level["vertical_routes"])
        level["chests"].append(Chest("chest:tier:"+str(i),c.centerx,c.top,(("coin",14+level["stage_id"]),("tonic",1))))
        level["vertical_routes"].append((a,b,c,lower,v))
        if len(level["vertical_routes"])>=(1 if level["stage_id"]<7 else 2):break
    if not level["vertical_routes"] and "sky_route" in level:
        _,b=level["sky_route"]
        roof=pygame.Rect(b.left-42,b.top-275,125,22)
        ladder=Ladder(roof.right+29,roof.top,b.top,roof.right-25)
        clear=pygame.Rect(roof.left-15,roof.top-72,roof.width+15,94)
        shaft=pygame.Rect(ladder.x-21,ladder.top-72,42,ladder.bottom-ladder.top+72)
        if not any(clear.colliderect(p) or shaft.colliderect(p) for p in level["platforms"]):
            base_y=next(y for r,y,_ in level["ledges"] if r is b)
            if any(r.left+150<=roof.left and roof.right<=r.right-150 and r.top==base_y for r in level["ground"]):
                level["platforms"].append(roof)
                level["ledges"].append((roof,base_y,"mirante alto"))
                level["ladders"].append(ladder)
                level["chests"].append(Chest("chest:tier:roof",roof.centerx,roof.top,(("coin",22),("bandage",1))))
                level["sky_extension"]=roof

def build_inner(stage,portal,seed,theme):
    # Entrada alta, descida num poço e patamar inferior; escada de retorno.
    top=pygame.Rect(0,370,330,22)
    floor=pygame.Rect(0,850,1280,160)
    variant=(seed+stage)%3
    mid_y=(610,565,665)[variant]
    high_y=(450,380,510)[variant]
    right_y=(700,675,735)[variant]
    mid=pygame.Rect(450,mid_y,240,22)
    high=pygame.Rect(800,high_y,200,22)
    right=pygame.Rect(760,right_y,290,22)
    ps=[top,floor,mid,high,right]
    ladders=[Ladder(360,370,850,295),Ladder(420,mid_y,850,475),
             Ladder(1030,high_y,right_y,970),Ladder(1080,right_y,850,1010)]
    # Saída alternativa em estágios selecionados, sem marcar a missão
    # principal como concluída. Nas demais, a galeria guarda apenas loot.
    from settlements import SECRET_BY_STAGE
    site=SECRET_BY_STAGE.get(stage)
    portals=[Portal("exit",90,370,"Retornar à câmara anterior")]
    if site:portals.append(Portal("site:"+site.id,900,high_y,"Saída alternativa • local secreto"))
    loot=(("coin",30+stage*2),("relic" if stage>=10 else "amber",1),("tonic" if stage%2 else "bandage",1))
    return dict(stage_id=stage,width=1280,ground_y=370,seed=seed,fall_limit=1030,
        segments=(),tunnels=[],lookouts=[],discovered_tunnels=set(),platforms=ps,ground=[top,floor],
        ledges=[(p,850,"galeria") for p in ps[2:]],transition_steps=[],moving_plats=[],crumble_plats=[],
        hazards=[],props=[],enemies=[],pickups=[],npc=None,checkpoint=pygame.Rect(-200,0,0,0),
        checkpoint_active=False,goal=pygame.Rect(-200,0,0,0),spawn=(145,298),
        ladders=ladders,vines=[],sky_vines=[],portals=portals,
        chests=[Chest("chest:inner",1100,850,loot)],room_id="inner",room_name=portal.name)
