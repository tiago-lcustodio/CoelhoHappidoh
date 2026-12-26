"""Achados de campo (texto breve provisório, ampliação narrativa na 0.90)."""
from dataclasses import dataclass
from stage_catalog import STAGE_BY_ID

@dataclass(frozen=True)
class Document:
    kind:str
    title:str
    text:str

# Conteúdo diegético de gameplay; não atribui eventos novos a personagens canônicos.
REGIONS={
 "deep_forest":("Caderno de caminhos","As trilhas sob as raízes são usadas para guardar provisões e evitar as patrulhas. Procure caminhos acima e abaixo do solo."),
 "meadow":("Livro das reservas","As comunidades registram estoques e rotas de abastecimento separadamente. Algumas passagens ligam os terraços ao subsolo."),
 "wetland":("Caderno dos baixios","A água esconde acessos de manutenção. Patamares e passagens secas ajudam a transportar as provisões."),
 "desert":("Memória do arenito","O registro descreve refúgios entre rochas e caminhos de retorno. Examine trechos interrompidos da trilha."),
 "ships":("Registro de bordo","Os acessos dos porões ligam compartimentos de carga. As rotas marítimas transportam pessoas e suprimentos, não apenas soldados."),
 "dark_castle":("Livro de vigília","O registro de guarda distingue os pátios externos dos corredores internos. Observe avisos de mecanismos e procure caminhos protegidos."),
}
def documents(stage):
    from culture import culture
    from lore_texts import TEXTS
    title,history,voice,practice,sign,witness=culture(stage)
    _,old_body,hint=TEXTS[stage-1]
    place=STAGE_BY_ID[stage].name
    if stage==1:
        history+="\n\nNem todos os oleakes têm o mesmo aspecto: há famílias de focinho e pelagem marcantes, outras de rosto mais humanoide, sempre com grande diversidade de orelhas e biotipos. Nenhuma dessas feições define a identidade ou os costumes de uma toca."
    return {
      "document:book":Document("Livro",title,history+"\n\n"+("Nota do viajante: "+hint if stage in (6,14,16,18,24) else "O registro foi preservado por moradores de "+place+".")+"\n\n"+("Exemplar levado durante a viagem de 786. Os costumes de cada família podem diferir dos descritos neste livro.")),
      "document:letter":Document("Carta","Carta de "+place,voice+("\n\n"+hint if stage in (6,14,16,18,24) else "\n\nCorrespondência recolhida em "+place+".")),
      "document:scroll":Document("Pergaminho","Notas de caminho • "+place,practice+("\n\n"+hint if stage in (6,14,16,18,24) else "")),
    }

def map_title(event):
    parts=event.split(":")
    area=parts[1] if len(parts)>2 else parts[0]
    label={"upper":"mirante","surface":"abrigo","gallery":"galeria","depth":"galeria profunda",
           "rock":"passagem rochosa","sky":"rota elevada","extra":"rota secundária","cavern":"caverna",
           "altitude":"patamares","site":"localidade"}.get(area,"rota explorada")
    if parts[0]=="site":
        from settlements import SITE_BY_ID
        site=SITE_BY_ID.get(area)
        if site:label=site.name
    # Identificadores extras diferenciam vários baús na mesma categoria.
    suffix=parts[2:-1] if area in ("rock","altitude","cavern","extra") else parts[1:-1] if parts[0] not in ("chest","site") else []
    if suffix:label+=" • "+" / ".join(t.replace("_"," ") for t in suffix)
    return ("Croqui do abrigo • " if parts[-1]=="chart" else "Mapa • ")+label

def regional(stage):
    from culture import culture
    title,history,voice,practice,sign,witness=culture(stage)
    return Document("Pergaminho","Costumes locais • "+STAGE_BY_ID[stage].name,witness+"\n\nRegistro de costume recolhido durante a viagem.")

def dispatch(stage):
    from culture import culture
    _,_,_,practice,sign,_=culture(stage)
    return Document("Ordem militar","Registro de fiscalização • "+STAGE_BY_ID[stage].name,
        "Ao responsável pelo setor: "+sign+". Registre o estado do acesso antes de transmitir a próxima ordem.\n\nAnotação de campo: "+practice)

def install(level):
    import pygame
    from exploration import choose_access
    from entities import Pickup
    sid=level["stage_id"];used=[o for k in ("gear_caches","quest_actions","hatches","cavern_exits","cavern_links","springs") for o in level.get(k,())]
    events=[("document:book",.67,("upper","ground"))] if sid%3==0 else [("document:letter",.36,("ground","upper"))] if sid%3==1 else [("document:scroll",.75,("upper","ground"))]
    if events[0][0]!="document:book":events.append(("document:book",.58,("upper","ground")))
    if sid>=11:events.append((next(k for k in documents(sid) if k not in {e[0] for e in events}),.24,("upper","ground")))
    for event,fraction,kinds in events:
        point=None
        for kind in (*kinds,"ground"):
            for f in (fraction,fraction-.08,fraction+.08,fraction-.16,fraction+.16,.5,.85,.2):
                try:x,y=choose_access(level,f,(kind,),reserved=used)
                except ValueError:continue
                body=pygame.Rect(x-30,y-85,60,85)
                if any(body.colliderect(r) for r in level["platforms"]):continue
                if any(body.colliderect(p.rect) for p in level["pickups"]):continue
                if any(body.colliderect(t.rect) for t in level.get("terrain_challenges",())):continue
                point=x,y;break
            if point:break
        if point is None:continue
        x,y=point
        pk=Pickup(x-11,y-35,"lore");pk.xp_key=event;pk.document_type=event.split(":")[-1];pk.route="document";pk.t=0
        level["pickups"].append(pk)
        # choose_access accepts objects with x/feet.
        from types import SimpleNamespace
        used.append(SimpleNamespace(x=x,feet=y))
