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
    from lore_texts import TEXTS
    title,body,hint=TEXTS[stage-1]
    place=STAGE_BY_ID[stage].name
    return {
      "document:book":Document("Livro",title,body+"\n\n"+hint+"\n\nNota de viagem — "+place+", 786 da III Era."),
      "document:letter":Document("Carta",title,body+"\n\n"+hint+"\n\nPara quem prosseguir: leve a notícia, não uma acusação sem prova."),
      "document:scroll":Document("Pergaminho",title,body+"\n\n"+hint),
    }

def regional(stage):
    from lore_texts import TEXTS
    title,body,hint=TEXTS[stage-1]
    return Document("Pergaminho",title,body+"\n\n"+hint)

def dispatch(stage):
    from stage_catalog import STAGE_BY_ID
    return Document("Ordem militar","Registro de fiscalização • "+STAGE_BY_ID[stage].name,
       "Ao responsável pela passagem: anote as cargas retidas, condições de ancoragem e cobranças contestadas. Encaminhe as divergências ao posto competente.\n\nAnotação do grupo: esta ordem descreve a fiscalização, não as intenções dos moradores. Preserve-a para confrontar com os depoimentos civis.")

def install(level):
    import pygame
    from exploration import choose_access
    from entities import Pickup
    sid=level["stage_id"];used=[o for k in ("gear_caches","quest_actions","hatches","cavern_exits","cavern_links","springs") for o in level.get(k,())]
    events=[("document:book",.67,("upper","ground"))] if sid%3==0 else [("document:letter",.36,("ground","upper"))] if sid%3==1 else [("document:scroll",.75,("upper","ground"))]
    if sid>=11:events.append(("document:scroll" if events[0][0]!="document:scroll" else "document:letter",.24,("upper","ground")))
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
