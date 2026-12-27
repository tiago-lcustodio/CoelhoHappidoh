"""Missões comunitárias opcionais. Estado salvo no livro de eventos da bolsa."""
from dataclasses import dataclass
from story import Scene,Line
from stage_catalog import STAGE_BY_ID

@dataclass(frozen=True)
class FieldQuest:
    id:str
    title:str
    site:str
    npc:str
    anchor:int
    stage:int
    kind:str
    brief:str
    target:str
    coins:int
    xp:int
    destination:str=""
    dest_npc:str=""
    note_stage:int=0

    def event(self,step):return f"side:{self.id}:{step}"
    def status(self,c):
        i=c.inventory
        if i.claimed(self.anchor,self.event("complete")):return "complete"
        if i.claimed(self.stage,self.event("objective")):return "ready"
        if i.claimed(self.anchor,self.event("accept")):return "active"
        if self.note_stage:return "hidden"
        from settlements import SITE_BY_ID
        return "open" if SITE_BY_ID[self.site].available(c) else "locked"

QUESTS_FIELD=(
 FieldQuest("lost_tracker","O coletor desaparecido","posto_bosque","tima",1,2,"find",
 "Um coletor não voltou. Procure vestígios junto às passagens baixas das Clareiras e fale com ele; volte para me contar.","Coletor abrigado",45,70),
 FieldQuest("root_prisoner","Atrás das grades","tocas_bosque","farmer",2,4,"rescue",
 "Uma patrulha reteve um trabalhador nos depósitos. Encontre a entrada baixa, derrote os guardas e solte o prisioneiro.","Trabalhador detido",65,100),
 FieldQuest("dock_letter","Correspondência dos cais","posto_leste","dockworker",6,9,"deliver",
 "Leve esta notícia ao pescador no Pátio dos Ancoradouros, depois volte para confirmar a entrega.","Pescador",45,60,"patio_leste","fisher"),
 FieldQuest("marsh_aid","Socorro nos baixios","patio_leste","healer",9,8,"aid",
 "Há um viajante ferido nas galerias dos baixios. Leve um kit de curativos, ajude-o e volte aqui.","Viajante ferido",60,90),
 FieldQuest("southern_search","O guia do arenito","posto_sul","tracker",11,12,"find",
 "Um guia refugiou-se sob as dunas. Descubra a passagem baixa e pergunte por sua caravana.","Guia desaparecido",65,100),
 FieldQuest("caravan_captive","Prisioneiro das ruínas","refugio_sul","carrier",14,14,"rescue",
 "Um carregador está sob guarda numa câmara oculta. Liberte-o e confirme a segurança aqui.","Carregador detido",80,130),
 FieldQuest("shipwright_order","Madeira e notícias","posto_ponta","carpenter",16,19,"deliver",
 "Entregue esta lista de reparos ao carpinteiro da Aldeia dos Estaleiros; volte com a resposta.","Carpinteiro",70,100,"aldeia_ponta","carpenter"),
 FieldQuest("coast_aid","O vigia ferido","aldeia_ponta","lookout",19,24,"aid",
 "Na outra margem há um vigia ferido perto de uma passagem baixa. Leve um curativo e volte com notícias.","Vigia ferido",95,150),
 FieldQuest("hidden_roots","As marcas sob as raízes","tocas_bosque","rima",2,3,"find",
 "O bilhete encontrado descreve uma passagem abaixo das Margens. Encontre o guardião do abrigo e leve a notícia a Rima.","Guardião do abrigo",70,100,note_stage=2),
 FieldQuest("hidden_cargo","A carga esquecida","posto_sul","tracker",11,14,"find",
 "Um croqui aponta para uma testemunha nas galerias das ruínas. Fale com ela e procure o guia meridional.","Testemunha da caravana",95,135,note_stage=12),
 FieldQuest("hidden_watch","A última vigília","aldeia_ponta","lookout",19,25,"rescue",
 "Um bilhete aponta para um vigia retido nas galerias da fortaleza de Nogard. Abra a saída e retorne à aldeia.","Vigia detido",140,180,note_stage=20),
)
BY_ID={q.id:q for q in QUESTS_FIELD}

def contacts(c,site,resident):
    return [q for q in QUESTS_FIELD if (q.site,q.npc)==(site.id,resident.key)
            and q.status(c) in ("open","active","ready") or
            q.kind=="deliver" and (q.destination,q.dest_npc)==(site.id,resident.key) and q.status(c)=="active"]

def contact(c,site,resident):
    qs=contacts(c,site,resident)
    return min(qs,key=lambda q:({"ready":0,"open":1,"active":2}[q.status(c)],q.id)) if qs else None

def dialogue(c,site,resident,hero):
    q=contact(c,site,resident)
    if not q:return None
    status=q.status(c)
    if (site.id,resident.key)==(q.destination,q.dest_npc):
        step="deliver";line="Que bom que você conseguiu chegar até aqui. Vou confirmar que a mensagem foi recebida; pode levar a resposta de volta?"
    elif status=="open":step="accept";line=q.brief
    elif status=="ready":step="complete";line="Você conseguiu! Estávamos esperando por essa notícia. Quero lhe agradecer pelo tempo e pelo risco que correu."
    else:step="reminder";line=q.brief
    return Scene(f"side:{q.id}:{step}",site.name,"Missão secundária • "+q.title,
                 (Line(resident.key,line),Line(hero,"Certo, vou registrar o pedido no diário e volto quando tiver notícias." if step in ("accept","reminder") else "Fico contente de ter ajudado. Cuide-se.")))

def finish(c,site,resident,hero,scene):
    if not scene.id.startswith("side:"):return None
    _,ident,step=scene.id.split(":")
    q=BY_ID.get(ident)
    if not q:return None
    status=q.status(c);i=c.inventory
    if step=="deliver" and status=="active" and (site.id,resident.key)==(q.destination,q.dest_npc):
        i.mark(q.stage,q.event("objective"))
        return "Mensagem entregue • retorne ao contato"
    if (site.id,resident.key)!=(q.site,q.npc):return None
    if step=="accept" and status=="open":
        i.mark(q.anchor,q.event("accept"))
        return "Missão secundária iniciada • "+q.title
    if step=="complete" and status=="ready":
        if i.collect(q.anchor,q.event("complete"),"coin",q.coins):
            c.progress.award(hero,q.stage,q.event("xp"),q.xp)
            return f"Missão concluída • +{q.coins} moedas / {q.xp} XP"
    return None

def discover_note(c,stage):
    for q in QUESTS_FIELD:
        if q.note_stage==stage and q.status(c)=="hidden":
            c.inventory.mark(q.anchor,q.event("accept"))
            return q
    return None

def install_actor(room,c):
    if room.get("room_id")!="depth":return
    from entities import Enemy
    import pygame
    from enemy_design import PROFILES,fit_nogard_hitbox
    quests=[q for q in QUESTS_FIELD if q.stage==room["stage_id"] and q.kind!="deliver" and q.status(c)=="active"]
    room["field_actors"]=[]
    for n,q in enumerate(quests):
        x=890+n*100;y=room["ground"][-1].top
        room["field_actors"].append((q.id,pygame.Rect(x-24,y-82,48,82)))
        if q.kind=="rescue":
            for j in range(2):
                kind="nogard_scout";ex=470+j*120
                e=Enemy(kind,ex,y-PROFILES[kind].height,420+j*120,540+j*120)
                e.xp_key=f"side:{q.id}:guard:{j}"
                e.side_guard=q.id
                fit_nogard_hitbox(e,room["platforms"])
                room["enemies"].append(e)

def nearby_actor(level,p,c):
    return next(((BY_ID[ident],rect) for ident,rect in level.get("field_actors",())
                 if BY_ID[ident].status(c)=="active" and rect.inflate(92,30).colliderect(p.rect)),None)

def resolve(c,level,p):
    actor=nearby_actor(level,p,c)
    if actor is None:return None
    q,_=actor
    if q.kind=="rescue" and any(getattr(e,"side_guard",None)==q.id for e in level["enemies"]):
        return "Derrote os guardas antes de abrir a cela."
    if q.kind=="aid":
        if c.inventory.supplies["bandage"]<1:return "É necessário um kit de curativos."
        c.inventory.supplies["bandage"]-=1
    c.inventory.mark(q.stage,q.event("objective"))
    return "Objetivo cumprido • retorne ao contato no vilarejo (J)"

def objective_text(q):
    if q.kind=="deliver":
        from settlements import SITE_BY_ID
        return "Entregar mensagem em "+SITE_BY_ID[q.destination].name
    return f"Fase {q.stage} • {STAGE_BY_ID[q.stage].name} • {q.target}"
