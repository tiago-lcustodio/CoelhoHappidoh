"""Rede de altitude proporcional à largura, construída em superfícies transitáveis."""
import random
import math
import pygame
from exploration import Ladder,Portal,Vine
from stage_layout import RUNWAY,VERTICAL_RATIO
from treasure import Chest

# Patamares de 260–350 px: não exigem saltos impossíveis; cada escada
# começa sobre a plataforma anterior e termina com desembarque livre.
def install(level,theme):
    from difficulty_curve import altitude_ratio,districts
    sid=level["stage_id"]
    if level.get("maritime") or not altitude_ratio(sid):return
    rng=random.Random(level["seed"]^0xA173)
    platforms=level["platforms"]
    level["altitude_routes"]=[]
    lowest=max(p.top for p in platforms)
    target=lowest-math.ceil(level["width"]*altitude_ratio(sid))
    bases=[r for r in level["ground"][1:-1] if r.width>=450 and r.height>36]
    # Preservar o corredor de salto duplo e de balanço dos mirantes
    # anteriores. Escadas sem colisão podem atravessar este espaço.
    air_corridors=[]
    for r in level["lookouts"]:
        base=next(g for g in level["ground"] if g.left<=r.left and r.right<=g.right)
        air_corridors.append(pygame.Rect(r.left-230,base.top-460,r.width+430,460))
    if not level.get("classic_layout"):
        # A rota em patamares já possui cipó e área de salto; torres
        # posteriores não podem invadir a trajetória até a plataforma distante.
        if "sky_route" in level:
            a,b=level["sky_route"]
            air_corridors.append(pygame.Rect(a.left-30,a.top-265,b.right-a.left+60,350))
        for a,b,c,lower,v in level.get("vertical_routes",()):
            air_corridors.append(pygame.Rect(b.left-30,b.top-310,c.right-b.left+60,400))
    def options():
        result=[]
        for base in bases:
            for x in range(base.left+RUNWAY+35,base.right-RUNWAY-215+1,65):
                result.append((base,base,x,1))
            # Uma rota já elevada pode continuar muito além do mirante.
            for r,_,_ in level["ledges"]:
                if r.width<110 or not(base.left<=r.left and r.right<=base.right):continue
                for sign in (-1,1):
                    x=r.left+sign*70
                    if base.left+RUNWAY<=x and x+140<=base.right-RUNWAY:
                        result.append((base,r,x,sign))
        return result

    def ladder_corridors():
        return [r for l in level["ladders"] for r in
                (pygame.Rect(l.x-21,l.top-72,42,l.bottom-l.top+72),
                 pygame.Rect(l.landing_x-21,l.top-72,42,72))]
    def plan(option,end_y):
        base,source,x,direction=option
        result=[];lower=source;step=rng.randint(280,335)
        reserved_ladders=ladder_corridors()
        # A largura de cada patamar varia, mas a escada apoia na superfície
        # inferior, nunca fica suspensa sem desembarque.
        while lower.top>end_y:
            y=max(end_y,lower.top-step)
            if lower.top-y<145:
                y=lower.top-145
            upper=pygame.Rect(x,y,140,22)
            if upper.left<base.left+RUNWAY or upper.right>base.right-RUNWAY:break
            if source is lower and source is base:
                lx=upper.left-29;landing=upper.left+25
            elif upper.left>lower.left:
                lx=upper.left-29;landing=upper.left+25
            else:
                lx=upper.right+29;landing=upper.right-25
            if not lower.left+20<=lx<=lower.right-20:break
            shaft=pygame.Rect(lx-21,y-72,42,lower.top-y+72)
            head=pygame.Rect(upper.left-8,y-82,upper.width+16,82+upper.height)
            if any(upper.colliderect(r) for r in (*air_corridors,*reserved_ladders)):break
            if any(shaft.colliderect(p) or head.colliderect(p) for p in platforms):break
            if any(shaft.colliderect(p) or head.colliderect(p) for p,_ in result):break
            # Não tapar a saída principal de um portal ou acampamento.
            if any(abs(o.x-lx)<55 and y<=o.feet<=lower.top+45
                   for o in (*level["portals"],*level["hatches"],*level["secret_doors"])):break
            result.append((upper,Ladder(lx,y,lower.top,landing)))
            lower=upper
            x-=direction*70;direction=-direction
        return result

    def commit(option,route,ident):
        base,source,_,_=option
        for p,l in route:
            platforms.append(p);level["ledges"].append((p,base.top,"patamar de altitude"))
            level["ladders"].append(l)
        level["altitude_routes"].append(tuple(p for p,_ in route))
        # Recompensa intermediária e passagem de altura, com IDs persistentes.
        peak=route[-1][0]
        level["portals"].append(Portal("altitude:"+ident,peak.centerx,peak.top,"Abrigo elevado"))
        if len(route)>=3:
            hub=route[len(route)//2][0]
            level["chests"].append(Chest("chest:altitude:"+ident,hub.centerx,hub.top,
                                          (("coin",18+level["stage_id"]),("map",1))))
        # Com espaço suficiente, uma extensão exige o balanço do cipó;
        # o restante da rota continua acessível pelas escadas.
        for sign in (1,-1):
            x=peak.right+205 if sign==1 else peak.left-205-130
            far=pygame.Rect(x,peak.top,130,22)
            if far.left<base.left+RUNWAY or far.right>base.right-RUNWAY:continue
            gap=pygame.Rect(min(peak.left,far.left)-5,peak.top-245,max(peak.right,far.right)-min(peak.left,far.left)+10,245)
            if any(gap.colliderect(p) for p in platforms):continue
            if not level.get("classic_layout") and any(gap.colliderect(r) for r in air_corridors):continue
            if any(far.colliderect(p) for p in (*platforms,*air_corridors,*ladder_corridors())):continue
            v=Vine((peak.right+far.left)//2 if sign==1 else (far.right+peak.left)//2,peak.top-210,165,peak.top,theme in ("deep_forest","meadow","wetland"))
            platforms.append(far);level["ledges"].append((far,base.top,"travessia elevada"))
            level["sky_vines"].append(v)
            level["chests"].append(Chest("chest:altitude:rope:"+ident,far.centerx,far.top,(("ore",2),("coin",20))))
            break

    # Pico principal: a altura é aferida nos pisos reais, não no fundo
    # visual do terreno. Escolher a primeira cadeia completa mais curta.
    candidates=options()
    candidates.sort(key=lambda q:(q[1].top,abs(q[1].centerx-level["width"]*.5)))
    best=None
    for option in candidates:
        route=plan(option,target)
        if route and route[-1][0].top<=target:
            best=(option,route);break
    if best:commit(*best,"summit")
    else:
        # Uma falha geométrica é detectável pelos testes de sementes.
        # Não fabricar plataformas inacessíveis para cumprir a métrica.
        level["altitude_target_missing"]=True
    # Outros polos menores espalhados horizontalmente, sem transformar
    # toda a exploração vertical numa única torre no meio da fase.
    for i,(lo,hi) in enumerate(((.08,.32),(.34,.64),(.67,.89))[:districts(sid)]):
        candidates=[q for q in options() if lo*level["width"]<=q[1].centerx<=hi*level["width"]]
        rng.shuffle(candidates)
        for option in candidates:
            if any(abs(option[1].centerx-r[0].centerx)<420 for r in level["altitude_routes"]):continue
            end=round(max(target,option[1].top-rng.randint(850,1400)*min(1.,sid/8)))
            route=plan(option,end)
            if len(route)<3 or route[-1][0].top>end:continue
            commit(option,route,"district"+str(i));break
    # Terraços junto às escarpas: interrompem longas quedas no lado
    # aberto e oferecem pontos de descanso/saída lateral da escada.
    level["cliff_shelves"]=[]
    for index,l in enumerate(level["cliffs"]):
        if l.bottom-l.top<440:continue
        pair=next(((a,b) for a,b in zip(level["ground"],level["ground"][1:])
                   if a.right<l.x<b.left),None)
        if not pair:continue
        a,b=pair;low=a if a.top>b.top else b
        sign=1 if low is b else -1
        for y in range(l.top+220,l.bottom-180,245):
            x=max(low.left+12,l.x+36) if sign==1 else min(low.right-12,l.x-36)-130
            shelf=pygame.Rect(x,y,130,22)
            approach=pygame.Rect(shelf.left-8,y-90,shelf.width+16,112)
            if shelf.left<low.left or shelf.right>low.right:continue
            if any(approach.colliderect(p) for p in platforms):continue
            if any(shelf.colliderect(r) for r in ladder_corridors()):continue
            if any(shelf.colliderect(p) for p in air_corridors):continue
            platforms.append(shelf);level["cliff_shelves"].append(shelf)
    if level["cliff_shelves"]:
        shelf=rng.choice(level["cliff_shelves"])
        level["chests"].append(Chest("chest:cliff:rest",shelf.centerx,shelf.top,(("bandage",1),("coin",10))))
    level["vertical_span"]=max(p.top for p in platforms)-min(p.top for p in platforms)
