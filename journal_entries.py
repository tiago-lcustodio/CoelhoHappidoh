"""Registro normalizado: somente fatos conhecidos pelo jogador."""
from dataclasses import dataclass
from quests import QUESTS,NPC_NAMES,main_objective
import npc_cast
from constants import CHARACTERS
from stage_catalog import STAGE_BY_ID

CATEGORIES=("Todos","Principal","Secundárias","Pessoais","Pistas","Lore","Mapas","Chaves")
STATUS={"active":"Em andamento","ready":"Retornar","complete":"Concluída","known":"Encontrado"}
@dataclass(frozen=True)
class Entry:
    category:str
    stage:int
    title:str
    body:str
    status:str="known"
    hero:str=""
    kind:str=""
    source:str=""
    @property
    def identity(self):
        return [self.category,self.stage,self.title,self.hero]
    @property
    def pinnable(self):
        return self.category in ("Secundárias","Pessoais") and self.status in ("active","ready")

def key_name(event):
    if event=="cavern:exit:key":return "Chave da saída alternativa"
    if event=="treasure:key":return "Chave do abrigo"
    if event.startswith("cavern:key:"):return "Chave da galeria "+event.split(":")[-1]
    if event.startswith("route:key:"):return "Chave de rota antiga"
    if event.startswith("underworld:"):return "Chave subterrânea"
    return "Chave de passagem"

def entries(c):
    from field_quests import QUESTS_FIELD
    from personal_quests import QUESTS_PERSONAL
    from discoveries import SECRETS
    from expeditions import EXPEDITIONS
    from settlements import SITE_BY_ID
    from caverns import TITLES
    inv=c.inventory;j=c.journal
    stage=c.nodes[c.focus].stage_id
    out=[Entry("Principal",0,"A Crise Naval de Nogard","Campanha concluída." if c.finished else "Reconheça passagens e reúna testemunhos sobre a interdição, as cobranças e a circulação entre as margens.","complete" if c.finished else "active",kind="campaign")]
    for key,node in c.nodes.items():
        if key in c.completed or c.available(key):
            out.append(Entry("Principal",node.stage_id,main_objective(node.stage_id),STAGE_BY_ID[node.stage_id].name,"complete" if key in c.completed else "active",kind="stage"))
    from narrative import journal
    out.extend(journal(c))
    from devotion import journal as devotion_journal
    out.extend(devotion_journal(c))
    for st in sorted(j.accepted):
        q=QUESTS[st]
        lines=[npc_cast.name(npc_cast.field(st))]+[("Concluído: " if event in j.facts[st] else "Pendente: ")+label for event,label in q.objectives]
        out.append(Entry("Secundárias",st,q.title,"\n".join(lines)+f"\nRecompensa: {q.coins} moedas • {q.xp} XP",j.status(st),kind="local"))
    for q in QUESTS_FIELD:
        st=q.status(c)
        if st in ("active","ready","complete"):
            out.append(Entry("Secundárias",q.stage,q.title,q.brief+"\nContato: "+npc_cast.name(npc_cast.street(q.site,q.npc))+" • "+SITE_BY_ID[q.site].name,st))
    for q in QUESTS_PERSONAL:
        st=q.status(c)
        if st in ("active","ready","complete"):
            out.append(Entry("Pessoais",q.stage,q.title,q.briefing+"\nContato: "+npc_cast.name(npc_cast.street(q.site,q.npc))+" • "+SITE_BY_ID[q.site].name,st,q.hero))
    for q in SECRETS:
        if (q.site and q.known(c)) or (q.hero and q.explored(c)):
            out.append(Entry("Pistas",q.stage,q.title,q.clue or "Passagem de classe explorada.", "complete" if q.explored(c) else "known",q.hero))
    for e in EXPEDITIONS:
        if e.discovered(c):out.append(Entry("Secundárias",e.anchor,e.name,e.lore if e.completed(c) else e.brief,"complete" if e.completed(c) else "active"))
    for sid in QUESTS:
        for _,title,body in j.records(sid):out.append(Entry("Lore",sid,title,body))
        claims={e for st,e in inv._claimed if st==sid}
        from field_documents import documents
        for event,doc in documents(sid).items():
            if event in claims:out.append(Entry("Lore",sid,doc.kind+" • "+doc.title.removeprefix(doc.kind+" • "),doc.text))
        if inv.has_dispatch(sid) or any(e.endswith(":dispatch") for e in claims):
            from field_documents import dispatch
            body=dispatch(sid).text
            out.append(Entry("Lore",sid,"Ordem militar de Nogard",body))
        if inv.has_chart(sid):out.append(Entry("Pistas",sid,"Croqui do abrigo","Abrigo já aberto." if inv.claimed(sid,"chest:surface") else "Procure a chave na galeria e o abrigo trancado."))
        if any(e.startswith("chest:") and e.endswith(":lore") for e in claims):
            body={"deep_forest":"Reservas ficam entre raízes e patamares; procure fendas.","meadow":"Os cultivos ligam abrigos comunitários.","wetland":"Galerias sob baixios protegem trabalhadores da chuva.","desert":"Marcas no arenito indicam refúgios e depósitos.","dark_castle":"Anotações de vigília registram rotas e câmaras.","ships":"Cargas circulam entre conveses e compartimentos inferiores."}.get(STAGE_BY_ID[sid].theme,"Explore caminhos e câmaras da região.")
            from field_documents import regional
            doc=regional(sid)
            out.append(Entry("Lore",sid,doc.title,doc.text))
        from field_documents import map_title
        for event in sorted(e for e in claims if e.endswith((":map",":chart"))):
            out.append(Entry("Mapas",sid,map_title(event),"Croqui de passagem" if event.endswith(":chart") else "Traçado recuperado durante a exploração.",kind="map",source=event))
        for event in sorted(claims):
            from house_culture import journal_record
            record=journal_record(event)
            if record:out.append(Entry("Lore",sid,*record))
            if event.startswith("lore:topic:"):
                from lore_questions import BY_ID
                topic=BY_ID.get(event.removeprefix("lore:topic:"))
                if topic:out.append(Entry("Lore",sid,*topic))
            if event.startswith("testimony:") and event.count(":")==2:
                from narrative import CONTEXT
                _,npc,index=event.split(":")
                role=npc_cast.role_of(npc)
                if role in CONTEXT and index in ("0","1"):
                    out.append(Entry("Lore",sid,"Testemunho • "+npc_cast.name(npc)+(" — contexto" if index=="0" else " — detalhes"),CONTEXT[role][int(index)]))
            if event.startswith("cavern:quest:") and event.endswith(":accept"):
                kind=event.split(":")[2]
                if kind in TITLES:
                    done=event.removesuffix(":accept")+":complete" in claims
                    body={"aid":"Entregue curativo ao viajante.","search":"Recupere o pertence no outro piso e retorne.","rescue":"Derrote o guarda e fale com o prisioneiro."}.get(kind,"Explore a galeria.")
                    out.append(Entry("Secundárias",sid,TITLES[kind],body,"complete" if done else "active"))
            if event=="treasure:key" or event=="cavern:exit:key" or event.startswith(("cavern:key:","route:key:","underworld:key:")):
                used=(event=="treasure:key" and not inv.has_key(sid)) or (event=="cavern:exit:key" and "cavern:alternate" in claims)
                out.append(Entry("Chaves",sid,key_name(event),"Encontrada nesta fase. "+("Já utilizada." if used else "Procure a passagem ou baú correspondente."),"complete" if used else "known"))
        if any(e.startswith("cavern:discover:") for e in claims):
            out.append(Entry("Pistas",sid,"Galerias descobertas",f"{sum(e.startswith('cavern:discover:') for e in claims)} galerias encontradas."))
        if "cavern:alternate" in claims:out.append(Entry("Pistas",sid,"Saída alternativa","Destino secreto revelado no mapa.","complete"))
        if any(e.endswith(":artifact") for e in claims):
            names={14:"Selo de arenito",18:"Fragmento do farol",20:"Insígnia da vigília",24:"Marca da travessia",25:"Emblema do estreito"}
            for event in sorted(e for e in claims if e.endswith(":artifact")):
                site=SITE_BY_ID.get(event.split(":")[1]) if event.startswith("site:") else None
                title=site.name if site else names.get(sid,"Artefato regional")
                out.append(Entry("Lore",sid,"Artefato singular • "+title,"Achado preservado no acervo."))
    return sorted(out,key=lambda e:(e.category!="Principal",e.stage,e.category,e.title))
