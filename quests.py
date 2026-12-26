"""Missões opcionais e diário. Eventos de jogo separados do cânone de Virtude."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Quest:
    stage: int
    npc: str
    title: str
    briefing: str
    objectives: tuple
    coins: int
    xp: int
    records: tuple


NPC_NAMES = {"ima":"Ima Olek", "rima":"Rima Vel", "tima":"Tima Oren", "fisher":"Pescador da costa",
             "lookout":"Vigia costeiro", "refuge":"Refugiado oleake"}

NPC_NAMES.update({"merchant_forest":"Mercadora de Aurenval", "merchant_east":"Comerciante dos Cais",
                  "merchant_south":"Mercadora Meridional", "merchant_tip":"Comerciante dos Estaleiros"})

# Cada registro contém título e anotação original de gameplay, não uma citação
# literal de documentos históricos. Ver LORE.md para as referências.
QUESTS = {
    1: Quest(1,"rima","O abrigo sob as raízes",
        "As famílias de Aurenval usam o bosque para coleta e abrigo. Localize uma galeria e traga o registro de caminhos que deixamos nas passarelas.",
        (("gallery","Explorar uma galeria"),("record:0","Localizar registro de caminhos")),30,65,
        (("Caminhos de Aurenval","Viajantes reconhecem os sinais junto às raízes; ferramentas e mantas ficam em depósitos separados."),
         ("Memória do bosque","Rima Vel acolheu Maelis Varen durante suas observações de campo em 785."))),
    2: Quest(2,"tima","Reservas das tocas",
        "Cada comunidade sabe do que precisa. Há duas anotações de estoque dispersas: reúna ambas para que possamos discutir as reservas sem impor um depósito único.",
        (("record:0","Localizar primeira anotação"),("record:1","Localizar segunda anotação")),40,75,
        (("Contas de estoque","Famílias podem preferir depósitos próximos; reservas dispersas reduzem perdas."),
         ("Mandatos das tocas","A União articula assembleias e matriarcas, mas cada comunidade conserva competências."))),
    3: Quest(3,"fisher","Uma passagem segura",
        "Os barcos de pesca precisam de passagem. Afaste um lanceiro da patrulha e encontre a anotação deixada na galeria. Não confunda pescadores com soldados.",
        (("defeat:nogard_lancer","Derrotar um lanceiro"),("record:1","Localizar nota na galeria")),45,85,
        (("Caderno de marés","O acesso aos canais depende da maré e do conhecimento de quem navega."),
         ("Relato costeiro","Uma cobrança contestada deve ser registrada, sem tomar civis por combatentes."))),
    4: Quest(4,"lookout","Relatos dos depósitos",
        "A disputa pelos ancoradouros não é simples. Reúna os dois relatos de acesso; será preciso distinguir as ordens de patrulha dos acordos entre comunidades.",
        (("record:0","Localizar relato da passarela"),("record:1","Localizar relato da galeria")),50,95,
        (("Ancoradouros","Taxas, passagens e retenções de embarcações estão no centro da tensão naval."),
         ("Registros de acesso","O registro de uma cobrança não equivale à aceitação de sua legitimidade."))),
    5: Quest(5,"refuge","A rota dos refúgios",
        "As tropas pesadas dificultam nossa saída. Desarme uma delas e encontre o registro na galeria; quem vive da pesca não deve pagar pela disputa das guarnições.",
        (("defeat:nogard_heavy","Derrotar um infante pesado"),("record:1","Localizar registro da galeria")),60,110,
        (("Vozes do porto","Os interesses de comandos, comerciantes e moradores de Nogard não são idênticos."),
         ("Resguardar a passagem","A defesa das comunidades deve preservar acessos, refúgios e a circulação civil."))),
}

# Contatos locais sem atribuir novos personagens ao cânone.
NPC_NAMES.update({"carrier":"Carregador", "healer":"Curandeira", "dockworker":"Trabalhador do cais",
                  "tracker":"Guia das trilhas", "farmer":"Cultivadora", "carpenter":"Carpinteiro"})
NPC_NAMES.update({"nogard_fisher":"Pescadora nogard","nogard_carpenter":"Artífice nogard","nogard_keeper":"Guardião civil","nogard_sailor":"Marinheiro nogard"})
_EXTRA = (
    (6,"tracker","Trilhas interrompidas","Encontre os caminhos de refúgio fora da estrada principal.","Mapa das trilhas","Abrigos entre árvores","gallery"),
    (7,"dockworker","Cargas retidas","Reúna as anotações de carga sem hostilizar os trabalhadores.","Manifesto do cais","Lista de retenções","record:0"),
    (8,"healer","Passagem pelo brejo","Encontre a galeria que permite levar provisões durante as chuvas.","Caminho seco","Abrigo das provisões","gallery"),
    (9,"carrier","Estrada interrompida","Afaste um lanceiro e recupere a nota sobre a estrada.","Caderno de cargas","Interdição da estrada","defeat:nogard_lancer"),
    (10,"lookout","Ordens da guarnição","Reúna os dois relatos antes de levar notícias às assembleias.","Lista de patrulhas","Ordem de retenção","record:0"),
    (11,"tracker","Refúgios meridionais","Procure uma passagem protegida para quem deixou as trilhas.","Trilhas meridionais","Abrigo comunitário","gallery"),
    (12,"farmer","Reservas sob o vento","Localize os registros de provisões escondidos na costa.","Conta de provisões","Marca de abrigo","record:0"),
    (13,"fisher","Pequenos ancoradouros","Reúna os relatos de quem usa os cais locais.","Lista de embarcações","Passagem de pesca","record:0"),
    (14,"carrier","As pedras antigas","Procure uma passagem baixa junto às ruínas e recolha a nota.","Esboço das ruínas","Passagem sob as pedras","gallery"),
    (15,"refuge","Saída da guarnição","Afaste um infante pesado e localize o registro de refúgio.","Lista de abrigos","Relato meridional","defeat:nogard_heavy"),
    (16,"healer","Água e abrigo","Localize uma galeria protegida para o transporte de suprimentos.","Caminho dos brejos","Ponto de abrigo","gallery"),
    (17,"carpenter","Madeira e reparos","Recupere os registros de materiais dos estaleiros.","Conta de madeira","Lista de reparos","record:0"),
    (18,"tracker","Entre as falésias","Encontre a passagem baixa e a anotação do acesso costeiro.","Esboço das falésias","Trilha resguardada","gallery"),
    (19,"dockworker","Vigília dos cais","Reúna os últimos relatos de navegação antes da ponta.","Registro de saída","Retenções contestadas","record:0"),
    (20,"lookout","Antes do estreito","Afaste um infante pesado e recupere a nota final sobre a passagem.","Ordens da ponta","Relato para as assembleias","defeat:nogard_heavy"),
    (21,"dockworker","Provisões para a travessia","Reúna os manifestos de provisões e reparos antes da partida.","Manifesto de bordo","Lista de reparos","record:0"),
    (22,"fisher","Uma rota pelas águas","Explore um porão protegido e encontre o registro de navegação.","Sinais do estreito","Caderno de bordo","gallery"),
    (23,"lookout","Ordens de bloqueio","Afaste um invasor de convés e recolha o registro das ordens.","Ordens de patrulha","Relatos de retenção","defeat:nogard_boarder"),
    (24,"tracker","Passagens da ilha","Reúna os registros dos acessos sem hostilizar moradores.","Esboço da ilha","Relato de passagem","record:0"),
    (25,"carrier","Relatos para a volta","Afaste um infante pesado e recupere o relato costeiro.","Ordens costeiras","Testemunhos da travessia","defeat:nogard_heavy"),
    (26,"tracker","Os caminhos esquecidos","Reconheça as galerias usadas pelos moradores.","Esboço das ravinas","Rotas de abrigo","gallery"),
    (27,"healer","Água sob as pedras","Restabeleça a comporta e encontre a curandeira.","Contas da nascente","Registro das águas","gallery"),
    (28,"lookout","O mensageiro isolado","Restabeleça a sinalização e procure o mensageiro.","Ordens da vigília","Relação de sinais","record:0"),
    (29,"tracker","O passo das cristas","Localize uma passagem segura sob os cumes.","Carta dos ventos","Trilhas de retorno","gallery"),
    (30,"carrier","Testemunhos do estreito","Reúna os relatos que ajudarão as comunidades a negociar.","Registro de interdição","Testemunhos das duas margens","record:0"),
)
_EVENT_LABELS={"gallery":"Explorar uma galeria","record:0":"Recuperar registro da passarela",
               "defeat:nogard_boarder":"Derrotar um invasor de convés","defeat:nogard_lancer":"Derrotar um lanceiro","defeat:nogard_heavy":"Derrotar um infante pesado"}
from culture import culture
from lore_texts import TEXTS
for stage,npc,title,brief,r0,r1,event in _EXTRA:
    QUESTS[stage]=Quest(stage,npc,title,brief,
        ((event,_EVENT_LABELS[event]),("record:1","Recuperar registro da galeria")),
        45+stage*2,75+stage*3,
        ((r0,TEXTS[stage-1][1]),(r1,TEXTS[stage-1][2] if stage not in (6,14,16,18,24) else culture(stage)[5])))

# Os registros continuam colecionáveis; não são mais o único tipo de missão.
from quest_actions import ACTIONS
from dataclasses import replace
LEGACY_OBJECTIVES={s:q.objectives for s,q in QUESTS.items()}
for s,(title,brief,first,second) in ACTIONS.items():
    QUESTS[s]=replace(QUESTS[s],title=title,briefing=brief,objectives=(
        ("action:activate","Investigar a catacumba" if s==11 else "Ativar "+first),("action:contact","Encontrar "+second)))

MAIN_OBJECTIVES=(
"Reconheça as rotas de Aurenval","Verifique as reservas das tocas","Investigue a passagem fluvial",
"Reconheça os depósitos","Libere a fortaleza de Aurenval","Restabeleça as trilhas orientais",
"Investigue as retenções no cais","Localize a rota dos baixios","Reabra a estrada dos ancoradouros",
"Libere a guarnição oriental","Reconheça os refúgios do sul","Atravesse as dunas meridionais",
"Investigue os pequenos cais","Reconheça as ruínas costeiras","Libere a fortaleza meridional",
"Abra passagem pelos brejos","Verifique os estaleiros","Reconheça as falésias","Investigue a vigília costeira",
"Libere a fortaleza da Ponta","Garanta a partida de Oleakia","Atravesse o estreito",
"Rompa o bloqueio naval","Estabeleça acesso à ilha","Libere a fortaleza costeira",
"Reconheça os acessos interiores","Restabeleça a passagem das nascentes","Desative a vigília das torres",
"Alcance a cidadela pelas cristas","Interrompa o comando da interdição naval")
def main_objective(stage):return MAIN_OBJECTIVES[stage-1]

class QuestJournal:
    def __init__(self):
        self.accepted = set()
        self.completed = set()
        self.facts = {stage:set() for stage in QUESTS}

    def status(self,stage):
        return ("complete" if stage in self.completed else "active"
                if stage in self.accepted else "open")

    def accept(self,stage):
        if stage not in QUESTS or stage in self.accepted:
            return False
        self.accepted.add(stage)
        return True

    def observe(self,stage,event):
        if stage not in self.facts or event in self.facts[stage]:
            return False
        self.facts[stage].add(event)
        return True

    def ready(self,stage):
        return stage in self.accepted and stage not in self.completed and all(
            event in self.facts[stage] for event,_ in QUESTS[stage].objectives)

    def finish(self,stage):
        if not self.ready(stage):
            return False
        self.completed.add(stage)
        return True

    def records(self,stage):
        return tuple((i,*entry) for i,entry in enumerate(QUESTS[stage].records)
                     if f"record:{i}" in self.facts[stage])
