"""RPG narrativo de 786. Conteúdo original, não transcrição do Registro Geral.

As decisões locais ficam registradas; não reescrevem o desfecho histórico.
Os objetivos de jornada são reaproveitados das provas reais do mundo.
"""
from dataclasses import dataclass
from story import Scene, Line
from constants import CHARACTERS
from stage_catalog import STAGE_BY_ID
from quests import NPC_NAMES

VOICES={
 "happidoh":("Quero saber por onde uma família consegue passar.","Vou reconhecer o caminho antes de recomendar a rota.","O que costuma passar despercebido por aqui?"),
 "forty":("Quem ficará protegido se seguirmos por aí?","Não deixarei ninguém para trás em nome de uma vitória.","Onde a defesa das famílias está mais frágil?"),
 "form":("Que testemunho podemos confrontar com esse relato?","Distinguirei o que sabemos daquilo que supomos.","Quem guarda os registros originais?"),
 "neria":("Como podemos garantir que os viajantes consigam voltar?","Vou pensar também nos que não conseguem correr.","Quem precisa de auxílio neste caminho?"),
 "liana":("Que sinais devo procurar no terreno?","Rastros mentem menos quando sabemos interpretá-los.","Quem percorreu essa trilha antes de nós?"),
}
CONTEXT={
 "rima":("Em 785 mostrei a Maelis Varen trilhas que não pertenciam a uma única família. Não se aprende Aurenval olhando só as árvores.",
         "Uma marca no alto de um tronco costuma indicar um caminho de volta. O importante é que o viajante possa ler a marca nos dois sentidos."),
 "ima":("A União coordena o que as comunidades decidem juntas. Não posso prometer em nome de uma toca que ainda não deliberou.",
        "Pense nos que guardam reservas distantes: perder uma passagem pode significar perder a autonomia de decidir como alimentam seus filhos."),
 "tima":("Uma conta de estoque deve indicar quem conferiu a carga e quem ficou responsável por ela. Uma assinatura não vale todas as outras.",
         "Compare datas, quantidades e locais. Uma diferença entre dois registros pode ser erro, não necessariamente fraude."),
 "fisher":("O pescador que chega de Nogard precisa da mesma água que nós. Não é o povo da outra margem que deve pagar pela ordem de um comandante.",
           "O vento e a maré determinam onde uma embarcação pode esperar sem bloquear o canal. Os registros ajudam a distinguir espera de retenção."),
 "carrier":("Uma carga pode mudar de mãos muitas vezes. Se a ordem não identifica a entrega, quem responde pelas perdas?",
            "Os abrigos menores distribuem o risco; se uma rota é bloqueada, as demais ainda conseguem abastecer as comunidades."),
 "healer":("Não há recuperação sem descanso. Uma família em fuga não pode ser tratada como uma patrulha.",
           "Ervas e água limpa valem mais do que uma bolsa cheia de moedas quando se está longe do entreposto."),
 "tracker":("Os caminhos de coleta não são todos estradas. Alguns só se reconhecem pela mudança do solo ou pelo silêncio das aves.",
            "Desconfie de uma rota sem retorno. Um bom roteiro indica também a saída de uma galeria."),
 "lookout":("Uma vigília deve registrar o que observou, não aquilo que espera que o comando queira ouvir.",
            "Marcas de passagem, cobranças e nomes de embarcações são informações diferentes. Preservá-las evita acusações sem prova."),
 "refuge":("Não quero que tomem partido por mim. Quero que meus filhos consigam atravessar sem dever favores a uma tropa.",
            "Alguns abrigos não aparecem nas cartas de navegação. Quem os descobre precisa respeitar a privacidade dos moradores."),
 "farmer":("As hortas dependem das águas e da circulação de sementes. Os terraços são trabalho de gerações.",
           "Quando uma passagem fecha, a primeira perda pode ser a colheita, meses antes de alguém falar em batalha."),
 "carpenter":("Um barco de pesca e um barco de patrulha podem usar madeira do mesmo estaleiro. O trabalho não prova lealdade militar.",
              "Cordas, passadiços e contrapesos exigem manutenção; os compartimentos inferiores muitas vezes têm outra saída."),
 "dockworker":("Quem registra a carga vê o que falta, mas quem a descarrega sabe onde ficou retida.",
               "As listas de bordo devem separar provisões civis, reparos e solicitações militares."),
}
@dataclass(frozen=True)
class Choice:
    label:str
    reply:str
    key:str=""
    action:str="talk"
    testimony:int=-1

def memory_key(npc,text):
    from hashlib import sha256
    return "conversation:"+npc+":"+sha256(text.encode("utf-8")).hexdigest()[:24]

def heard(c,npc,text):
    key=memory_key(npc,text)
    return any(c.inventory.claimed(stage,key) for stage in range(1,31))

def remember(c,stage,npc,text):
    c.inventory.mark(stage,memory_key(npc,text))

# Perguntas específicas, não as mesmas frases do herói para todos os NPCs.
TOPICS={
 "rima":("Como Maelis conheceu estas trilhas?","Como reconhecer o caminho de volta?"),
 "ima":("Quem decide pelas comunidades?","Por que as reservas ficam separadas?"),
 "tima":("Como são conferidos os estoques?","Como distinguir um erro de uma fraude?"),
 "fisher":("Como vivem os pescadores da outra margem?","Como interpretar as esperas no canal?"),
 "carrier":("Quem responde por uma carga perdida?","Por que existem tantos abrigos pequenos?"),
 "healer":("Como cuidar das famílias em fuga?","Que provisões são mais úteis longe das vilas?"),
 "tracker":("Como reconhecer uma trilha de coleta?","Como evitar ficar preso numa galeria?"),
 "lookout":("O que deve constar numa vigília?","Que marcas precisamos conservar?"),
 "refuge":("O que sua família espera desta viagem?","Por que alguns abrigos não estão nos mapas?"),
 "farmer":("Como as hortas dependem das trilhas?","O que acontece quando uma rota fecha?"),
 "carpenter":("Quem trabalha nos estaleiros?","O que observar nos passadiços?"),
 "dockworker":("Quem acompanha as cargas retidas?","Como organizar as listas de bordo?"),
}
COMPANION_TOPICS={
 "happidoh":(("O que mais importa ao reconhecer uma rota?","Prefiro uma rota que possamos percorrer de volta. Um atalho sem saída não serve a ninguém."),("Como decidir entre explorar e avançar?","Se o grupo estiver ferido, guardamos a descoberta para outra viagem.")),
 "forty":(("Como proteger os outros sem atrasar a viagem?","Escolho onde firmar a guarda. Não precisamos travar todas as lutas."),("O que espera das assembleias?","Que decidam livremente. Meu escudo não substitui uma decisão coletiva.")),
 "form":(("Como examinar relatos contraditórios?","Primeiro separo o que a testemunha viu daquilo que lhe contaram."),("Quando vale usar magia?","Uma passagem estreita exige precisão. Força demais pode prejudicar quem está por perto.")),
 "neria":(("Como orientar famílias pelos abrigos?","Marco água, descanso e saída. A rota precisa funcionar para quem não pode correr."),("Qual é seu papel no grupo?","Abrir espaço e ajudar na retirada. Uma vitória não vale um companheiro abandonado.")),
 "liana":(("Como você interpreta rastros?","Observo profundidade, direção e o terreno. Um sinal isolado não basta."),("O que lhe trouxe até estas margens?","Investigo indícios de rotas interrompidas; ajudar vocês não encerra a busca das Guias Partidas.")),
}
MERCHANT_TOPICS={
 "merchant_forest":(("De onde vêm as provisões do bosque?","As tocas trazem ervas, âmbar e peças recuperadas. O estoque depende da coleta e das passagens abertas."),("Quem repara o equipamento usado?","Os artesãos do entorno reparam as peças que ainda servem a outros viajantes.")),
 "merchant_east":(("Por que as ordens militares têm tanto valor aqui?","Quem teve carga retida precisa conferir as ordens das patrulhas. Uma ordem pode ajudar a reconstituir o percurso."),("Que peças são procuradas nos ancoradouros?","Proteções reforçadas resistem melhor ao trabalho dos cais; o sal e a umidade exigem cuidado.")),
 "merchant_south":(("Por que os coletores trazem relíquias?","As ruínas e abrigos preservam objetos antigos. Nem todos têm o mesmo significado para quem os encontra."),("O que vale levar às trilhas meridionais?","Amuletos de vigor e ervas ajudam nos trechos longos entre um abrigo e outro.")),
 "merchant_tip":(("O que os estaleiros conseguem reparar?","Armas, armaduras e ferramentas passam por mãos de artesãos que também cuidam dos barcos."),("Como a interdição afeta o comércio?","Uma travessia adiada atrasa madeira, cordame e provisões. As famílias acabam negociando com o que têm à mão.")),
}
EXTRA_TOPICS={
 "rima":("Quem pode utilizar os abrigos?","Os abrigos não são postos de cobrança. Servem aos moradores que precisam se proteger ou descansar."),
 "ima":("O que significa defender a autonomia das tocas?","Uma decisão em comum não apaga as necessidades de cada comunidade. A coordenação deve preservar essa distinção."),
 "tima":("Como lidar com provisões de origem incerta?","Registre a procedência antes de misturar a carga com as reservas. Quem recebe precisa poder conferir a conta."),
 "fisher":("O que muda quando uma patrulha fecha a passagem?","Os pequenos barcos ficam sem espaço de espera e as famílias perdem tempo de pesca. A carga não pode simplesmente esperar para sempre."),
 "carrier":("O que você leva numa travessia longa?","Separo o necessário para regressar antes de carregar mercadoria. Uma rota segura não depende da sorte."),
 "healer":("O que uma comunidade precisa depois de uma retirada?","Um lugar seco, água, descanso e alguém que saiba quais famílias ainda não chegaram."),
 "tracker":("Como dividir conhecimento sobre as trilhas?","Ensino a reconhecer pontos de referência, não apenas coordenadas. O terreno muda com a chuva e com o vento."),
 "lookout":("O que faz quando recebe ordens contraditórias?","Guardo cópias e anoto quem as entregou. A divergência precisa ser esclarecida, não escondida."),
 "refuge":("O que se perde quando uma família deixa sua toca?","Além das reservas, perde os vizinhos, a rotina e o lugar onde sabe buscar ajuda."),
 "farmer":("O que precisa ser protegido para a próxima colheita?","As sementes, as águas e a passagem de quem trabalha. Uma patrulha não distingue uma horta de um ponto estratégico."),
 "carpenter":("Como a madeira chega aos estaleiros?","Passa por coletores, carregadores e oficinas. Uma única passagem interrompida atrasa todo o reparo."),
 "dockworker":("Como preservar a autonomia de quem trabalha no cais?","Quem descarrega deve saber a quem pertence a carga e poder confirmar o que entregou."),
}
def choices(scene,hero,stage,c=None,spoken=()):
    npc=next((l.speaker for l in reversed(scene.lines) if l.speaker not in CHARACTERS),None)
    if npc is None:npc=next((l.speaker for l in reversed(scene.lines) if l.speaker!=hero),None)
    if npc is None:return None
    identity=dict(scene.cast).get(npc,npc)
    opts=[]
    def add(label,reply,idx=-1,shown=None):
        if reply and (c is None or (not heard(c,identity,reply) and not heard(c,identity,shown or reply))):
            opts.append(Choice(label,shown or reply,memory_key(identity,reply),"talk",idx))
    from lore_questions import questions
    context=" ".join(l.text for l in (*scene.lines,*spoken))
    if npc=="rima" and scene.id.startswith(("site:","field:")):context+=" Maelis Varen"
    # Prioridade às referências que acabaram de aparecer, sem repetir respostas.
    for key,q,a in questions(context,npc):
        if c is None or not any(c.inventory.claimed(s,"lore:topic:"+key) for s in range(1,31)):
            opts.append(Choice(q,a,"lore:topic:"+key))
    if npc in CHARACTERS:
        for q,a in COMPANION_TOPICS[npc]:add(q,a)
    elif npc in CONTEXT:
        from human_dialogue import TOPIC_VOICES
        for idx,(q,a) in enumerate(zip(TOPICS[npc],CONTEXT[npc])):
            question,spoken=TOPIC_VOICES[npc][idx]
            add(question,a,idx,spoken)
        add(*EXTRA_TOPICS[npc])
    elif npc.startswith("merchant"):
        for q,a in MERCHANT_TOPICS.get(npc,(("O que procura neste entreposto?","Compro os materiais úteis a esta região e ofereço as peças disponíveis."),)):add(q,a)
    elif npc=="vigia":
        add("Qual é o objetivo da patrulha?","Reconhecer os caminhos e registrar a presença das tropas, sem hostilizar moradores.")
        add("A quem comunicamos as descobertas?","Às comunidades de Aurenval. Os registros devem servir à deliberação das famílias.")
    if scene.id.startswith(("civil:","house:")):
        from culture import culture
        title,history,voice,practice,sign,witness=culture(stage)
        add("Que costumes vocês preservam aqui?",witness)
        add("O que devo observar no caminho?",practice)
    if scene.id.startswith("field:"):
        from quests import QUESTS
        q=QUESTS[stage]
        add("O que você precisa que eu faça primeiro?","Prioridades: "+"; ".join(label for _,label in q.objectives)+".",shown=q.briefing+" Se ficar em dúvida, abra J: os passos que faltam estarão ali.")
        for title,body in q.records:add("O que sabe sobre "+title.lower()+"?",body)
    elif scene.id.startswith(("personal:","side:","arc:","lead:")):
        add("Onde posso consultar o que combinamos?","Anote os objetivos no Diário e volte ao contato quando os passos estiverem concluídos.",shown="Guarde nosso combinado no diário (J). Assim, se precisar cuidar de outra coisa no caminho, não terá de voltar só para perguntar de novo. Quando terminar, venha me contar.")
    # O contexto regional é uma fonte finita, com informações diferentes por fase.
    if npc in CHARACTERS and scene.id.startswith("group:"):
        from quests import QUESTS
        title,body=QUESTS[stage].records[0]
        add("O que sabemos sobre "+title.lower()+"?",body)
    if scene.recruit:
        add("O que espera da nossa viagem?","Posso contribuir com minhas habilidades, mas vamos respeitar as decisões das comunidades.")
    return npc,tuple(opts)

def with_companions(c,scene,stage):
    if not scene or len(c.story.party)<2 or scene.recruit or not scene.id.startswith(("site:","field:","civil:","house:")) or scene.id.endswith(":ledger"):
        return scene
    from dataclasses import replace
    npc=next((l.speaker for l in scene.lines if l.speaker not in CHARACTERS),None)
    if npc is None:return scene
    present={l.speaker for l in scene.lines}
    topic=" ".join(l.text.lower() for l in scene.lines)
    contributions={
        "happidoh":("trilha","caminho","passagem","bosque"),
        "forty":("patrulha","guarda","ferido","proteg","família","abrigo"),
        "form":("registro","documento","caderno","testemunho","conta"),
        "neria":("reserva","fonte","abrigo","família"),
        "liana":("trilha","marca","caminho","rastros","falésia"),
    }
    comments={
        "happidoh":"Se puder indicar o caminho de volta, vou conferi-lo antes de seguirmos.",
        "forty":"Se houver moradores em risco, vamos preservar a saída antes de qualquer confronto.",
        "form":"Nosso registro deve distinguir o que você viu do que lhe contaram.",
        "neria":"Também precisamos pensar em quem não consegue atravessar sozinho.",
        "liana":"Os sinais no terreno podem confirmar parte do relato; vou observá-los.",
    }
    extra=[Line(h,comments[h]) for h in c.story.party if h not in present and any(t in topic for t in contributions[h]) and not heard(c,h,comments[h])]
    if not extra:return scene
    # Uma fala de cada membro pertinente, preservando as falas originais.
    return replace(scene,lines=(*scene.lines,*extra,Line(npc,"Obrigado por escutarem. Espero que o relato ajude na viagem.")))

NO_NEWS="Por ora, não tenho novas notícias."

def finished_event(scene):
    return memory_key("scene",scene.id+":completed")

def prepare_scene(c,scene,stage):
    """Remove falas já lidas apenas em reencontros opcionais; roteiro principal intacto."""
    from dataclasses import replace
    if not scene or not scene.id.startswith(("site:","house:","civil:","group:","field:","personal:","side:","arc:","lead:")):return scene
    routine=scene.id.startswith(("site:","house:","civil:","group:"))
    cast=dict(scene.cast)
    lines=tuple(l for l in scene.lines if not heard(c,cast.get(l.speaker,l.speaker),scene.id+":"+l.text) and (not routine or not heard(c,cast.get(l.speaker,l.speaker),l.text)))
    if lines:return replace(scene,lines=lines)
    if not c.inventory.claimed(stage,finished_event(scene)):return replace(scene,lines=(scene.lines[-1],))
    npc=next((l.speaker for l in scene.lines if l.speaker not in CHARACTERS),scene.lines[-1].speaker)
    return replace(scene,lines=(Line(npc,NO_NEWS),))

def group_scene(c,hero,stage,other=None):
    others=[h for h in c.story.party if h!=hero and (other is None or h==other)]
    if not others:return None
    from quests import QUESTS
    title,body=QUESTS[stage].records[0]
    lines=[Line(hero,"Antes de seguirmos, queria ouvir vocês sobre "+STAGE_BY_ID[stage].name+". O que acham do que vimos até aqui?")]
    for h in others:
        lines.append(Line(h,body if h==others[0] else COMPANION_TOPICS[h][0][1]))
    return Scene("group:"+str(stage)+":"+str(other or "all"),"À volta da mesa","Conversa do grupo",tuple(lines))

# Encontros opcionais: pistas documentais + local realmente descoberto.
# Nenhuma heroína aparece no elenco antes do recrutamento.
RECRUITS={
 "neria":("refugio_raizes",2,6,"document:book","A guardatrilhas",
          "O bosque não termina na estrada. Tenho conduzido famílias entre os abrigos, mas preciso de companheiros que saibam lutar sem fechar as rotas.",
          "O caderno das Trilhas Orientais confirma o caminho que procurava. Posso acompanhar vocês e assegurar o retorno dos viajantes."),
 "liana":("posto_arenito",14,18,"document:book","A viajante de Thaelorien",
          "Sou Liana Meywood, ranger das florestas de Thaelorien. Procuro sinais de rotas interrompidas durante uma investigação; estas margens também guardam testemunhos.",
          "O registro das falésias confirma a rota. Não vim assumir a causa de uma assembleia nem abandonar minha investigação das Guias Partidas. Mas posso ajudar vocês por este trecho."),
}
def recruit_scene(c,site,hero):
    for recruit,(where,anchor,stage,event,title,intro,ready) in RECRUITS.items():
        if where!=site.id or recruit in c.story.party:continue
        if recruit=="liana" and "form" not in c.story.party:continue
        if c.inventory.claimed(stage,event):
            return Scene("recruit_"+recruit,title,site.name,(Line(recruit,intro),Line(hero,"Temos o registro. A passagem deve continuar aberta também para os civis."),Line(recruit,ready)),recruit)
        return Scene("lead:"+recruit,title,site.name,(Line(recruit,intro),Line(recruit,"Procure o livro em "+STAGE_BY_ID[stage].name+"; quando o tiver, retorne a este abrigo.")))
    return None

@dataclass(frozen=True)
class Arc:
    hero:str
    site:str
    stage:int
    objectives:tuple
    title:str
    brief:str
    reflection:str
    reward:str
    secret:tuple=()
    @property
    def event(self):return "arc:"+self.hero
    def anchor(self):
        from settlements import SITE_BY_ID
        return SITE_BY_ID[self.site].anchor
    def status(self,c):
        inv=c.inventory;a=self.anchor()
        if inv.claimed(a,self.event+":complete"):return "complete"
        if not inv.claimed(a,self.event+":accept"):return "open"
        return "ready" if all(check(c,st,event) for st,event,_ in self.objectives) else "active"

def check(c,stage,event):
    if event=="clear":return any(n.stage_id==stage and k in c.completed for k,n in c.nodes.items())
    if event in c.journal.facts[stage]:return True
    return c.inventory.claimed(stage,event)

ARCS=(
 Arc("happidoh","tocas_bosque",6,((2,"record:1","Conferir as contas das tocas"),(6,"gallery","Reconhecer uma galeria oriental"),(6,"document:book","Ler o caderno das trilhas")),
     "O caminho de volta","Rima pede um roteiro que não sirva apenas a um batedor: ligue a autonomia das tocas à segurança das trilhas.", "Não basta que eu consiga passar. Agora sabemos como orientar alguém que nunca saiu de casa.", "weapon_personal"),
 Arc("forty","refugio_sul",15,((14,"gallery","Encontrar uma passagem protegida"),(15,"clear","Liberar a passagem da guarnição"),(15,"record:1","Preservar o testemunho do refúgio")),
     "Escudo sem bandeira","Os carregadores precisam de passagem e de testemunhas, não de um protetor que decida tudo por eles.", "Meu escudo abre espaço para escolhas; não dá a mim o direito de fazer essas escolhas pelos outros.", "technique"),
 Arc("form","posto_bosque",10,((5,"record:0","Recolher a primeira prova"),(7,"record:1","Conferir as retenções"),(10,"record:1","Confrontar ordens da guarnição")),
     "A prova e a dúvida","Tima quer separar a conta de carga, o depoimento e a ordem militar. Confronte três registros antes de tirar conclusões.", "Uma diferença entre relatos é o começo da investigação, não o seu fim.", "technique"),
 Arc("neria","refugio_raizes",16,((8,"gallery","Reconhecer o caminho dos baixios"),(11,"gallery","Verificar um refúgio meridional"),(16,"document:letter","Recuperar a carta de provisões")),
     "Nenhum viajante sozinho","Reconheça três trechos para criar uma rota de regresso entre os refúgios. A defesa precisa servir também aos mais lentos.", "A melhor trilha é aquela de que todos conseguem voltar.", "technique",((8,"neria_skill"),(16,"neria_ultimate"))),
 Arc("liana","posto_arenito",24,((18,"record:0","Confrontar o esboço das falésias"),(22,"gallery","Ler os acessos inferiores da travessia"),(24,"document:book","Recuperar o registro da ilha")),
     "O rastro entre margens","A ranger segue indícios de circulação interrompida. Não confunda semelhanças de marcas com prova de uma mesma origem.", "O arco não responde a todas as perguntas. Às vezes a melhor decisão é admitir que ainda não sabemos.", "technique",((18,"liana_skill"),(24,"liana_ultimate"))),
)
def arc_scene(c,site,hero,npc):
    for arc in ARCS:
        if arc.site!=site.id or arc.hero not in c.story.party or arc.status(c)=="complete":continue
        status=arc.status(c)
        if status=="ready":
            return Scene(arc.event+":complete",arc.title,site.name,(Line(arc.hero,arc.reflection),Line(npc,"Conhecimento partilhado vale mais que uma promessa. Aceite este reconhecimento.")))
        return Scene(arc.event+(":reminder" if status=="active" else ":accept"),arc.title,site.name,(Line(npc,arc.brief),Line(arc.hero,"Vamos registrar os passos e voltar aqui com o que descobrirmos.")))
    return None

def finish(c,site,scene):
    inv=c.inventory
    if scene.recruit:
        c.story.finish(scene);c.progress.catch_up(c.story.party)
        return CHARACTERS[scene.recruit]["name"]+" entrou no grupo! Missão concluída • J"
    if scene.id.startswith("house:") and scene.id.endswith(":ledger"):
        inv.mark(site.anchor,scene.id);return "Registro doméstico guardado no Diário • J"
    if scene.id.startswith("lead:"):
        first=not inv.claimed(site.anchor,scene.id)
        inv.mark(site.anchor,scene.id)
        return "Missão secundária registrada • J" if first else "Missão secundária em andamento • J"
    for arc in ARCS:
        a=arc.anchor()
        if scene.id==arc.event+":accept":
            inv.mark(a,scene.id);return "Jornada pessoal registrada • J"
        if scene.id==arc.event+":complete" and arc.status(c)=="ready":
            if inv.collect(a,scene.id,"coin",85):
                c.progress.award(arc.hero,a,arc.event,150)
                inv.grant_equipment(arc.reward,arc.hero,c.story.party)
                for st,secret in arc.secret:inv.mark(st,"chest:"+secret)
                from hero_gear import SECRET_GEAR
                for gear in SECRET_GEAR:
                    if gear.hero==arc.hero:inv.mark(gear.stage,gear.event)
                return "Jornada concluída • recompensa e técnica"
    return ""

def journal(c):
    from journal_entries import Entry
    from settlements import SITE_BY_ID
    from field_documents import documents
    for h,(site,a,st,event,title,_,_) in RECRUITS.items():
        recruited=h in c.story.party
        # O evento lead já existia nos saves anteriores. A mera descoberta do
        # local ou coleta prévia do livro não revela a personagem.
        if not recruited and not c.inventory.claimed(a,"lead:"+h):continue
        found=recruited or c.inventory.claimed(st,event)
        status="complete" if recruited else "ready" if found else "active"
        name=CHARACTERS[h]["name"]
        location=SITE_BY_ID[site].name
        book=documents(st)[event].title
        body=(f"Contato: {name} • {location} (Fase {a})\n"
              f"{'Concluído' if found else 'Pendente'}: encontre o livro «{book}» "
              f"em {STAGE_BY_ID[st].name} (Fase {st}).\n"
              f"{'Concluído' if recruited else 'Pendente'}: retorne à casa em {location} "
              f"e converse com {name}.")
        if recruited:body+=f"\nRecompensa: {name} integra o grupo."
        elif found:body+="\nLivro encontrado. Retorne ao contato."
        yield Entry("Secundárias",st,title,body,status,kind="recruit")
    for arc in ARCS:
        status=arc.status(c)
        if status=="open":continue
        body=arc.brief+"\n"+"\n".join(("OK: " if check(c,s,e) else "Pendente: ")+label+" (Fase "+str(s)+")" for s,e,label in arc.objectives)
        body+="\nRetorne a "+SITE_BY_ID[arc.site].name+"."
        yield Entry("Pessoais",arc.stage,arc.title,body,status,arc.hero)
