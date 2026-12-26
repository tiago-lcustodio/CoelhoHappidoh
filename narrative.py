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

def choices(scene,hero,stage):
    # Último interlocutor não-herói, ou companheiro em discussão interna.
    npc=next((l.speaker for l in reversed(scene.lines) if l.speaker not in CHARACTERS),None)
    if npc is None:
        npc=next((l.speaker for l in reversed(scene.lines) if l.speaker!=hero),hero)
    a,b,hint=VOICES[hero]
    if npc in CHARACTERS:
        context=VOICES[npc]
        return npc,(Choice(a,context[1]+" Não precisamos concordar em tudo para continuar juntos."),
                    Choice(hint,context[0]+" Vamos comparar o que cada um encontrou."))
    default=("A crise não começou com uma batalha. São as condições de circulação, as taxas e o acesso aos ancoradouros que precisamos esclarecer.",
             "Um registro vale pelo que permite conferir. Observe as passagens e escute quem depende delas.")
    first,second=CONTEXT.get(npc,default)
    if scene.id.startswith(("field:","personal:","side:","arc:")):
        second=scene.lines[0].text+" Registre somente o que conseguir verificar."
    return npc,(Choice(a,first),Choice(hint,second),Choice(b,"Concordo. Preserve os testemunhos e não confunda a defesa de uma passagem com o direito de governar quem nela vive."))

def group_scene(c,hero,stage):
    others=[h for h in c.story.party if h!=hero]
    lines=[Line(hero,"Antes de seguirmos por "+STAGE_BY_ID[stage].name+", quero ouvir o que vocês perceberam.")]
    for h in others:
        lines.append(Line(h,VOICES[h][1]))
    if not others:lines.append(Line(hero,"Por enquanto sigo sozinho, mas cada interlocutor pode mudar o que sei sobre esta viagem."))
    return Scene("group:"+str(stage),"À volta da mesa","Conversa do grupo",tuple(lines))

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
        return Scene(arc.event+":accept",arc.title,site.name,(Line(npc,arc.brief),Line(arc.hero,"Vamos registrar os passos e voltar aqui com o que descobrirmos.")))
    return None

def finish(c,site,scene):
    inv=c.inventory
    if scene.recruit:
        c.story.finish(scene);c.progress.catch_up(c.story.party)
        return CHARACTERS[scene.recruit]["name"]+" entrou no grupo!"
    if scene.id.startswith("lead:"):
        inv.mark(site.anchor,scene.id);return "Pista registrada no Diário."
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
    for h,(site,a,st,event,title,_,_) in RECRUITS.items():
        if c.inventory.claimed(a,"lead:"+h) or h in c.story.party:
            yield Entry("Pistas",st,title,"Leia o livro em "+STAGE_BY_ID[st].name+" e volte a "+SITE_BY_ID[site].name+".","complete" if h in c.story.party else "known")
    for arc in ARCS:
        status=arc.status(c)
        if status=="open":continue
        body=arc.brief+"\n"+"\n".join(("OK: " if check(c,s,e) else "Pendente: ")+label+" (Fase "+str(s)+")" for s,e,label in arc.objectives)
        body+="\nRetorne a "+SITE_BY_ID[arc.site].name+"."
        yield Entry("Pessoais",arc.stage,arc.title,body,status,arc.hero)
