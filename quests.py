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


NPC_NAMES = {"rima":"Rima Vel", "tima":"Tima Oren", "fisher":"Pescador da costa",
             "lookout":"Vigia do estreito", "refuge":"Refugiado oleake"}

# Cada registro contém título e anotação original de gameplay, não uma citação
# literal de documentos históricos. Ver LORE.md para as referências.
QUESTS = {
    1: Quest(1,"rima","O abrigo sob as raízes",
        "As famílias de Aurenval usam o bosque para coleta e abrigo. Localize uma galeria e traga o registro de caminhos que deixamos nas passarelas.",
        (("gallery","Explorar uma galeria"),("record:0","Localizar registro de caminhos")),30,65,
        (("Caminhos de Aurenval","Trilhas de coleta e refúgio devem continuar abertas às comunidades."),
         ("Memória do bosque","Rima Vel acolheu Maelis Varen durante suas observações de campo em 785."))),
    2: Quest(2,"tima","Reservas das tocas",
        "Cada comunidade sabe do que precisa. Há duas anotações de estoque dispersas: reúna ambas para que possamos discutir as reservas sem impor um depósito único.",
        (("record:0","Localizar primeira anotação"),("record:1","Localizar segunda anotação")),40,75,
        (("Contas de estoque","Famílias podem preferir depósitos próximos; reservas dispersas reduzem perdas."),
         ("Mandatos das tocas","A União articula assembleias e matriarcas, mas cada comunidade conserva competências."))),
    3: Quest(3,"fisher","Uma passagem segura",
        "Os barcos de pesca precisam de passagem. Afaste um lanceiro da patrulha e encontre a anotação deixada na gruta. Não confunda pescadores com soldados.",
        (("defeat:nogard_lancer","Derrotar um lanceiro"),("record:1","Localizar nota na gruta")),45,85,
        (("Caderno de marés","O acesso aos canais depende da maré e do conhecimento de quem navega."),
         ("Relato costeiro","Uma cobrança contestada deve ser registrada, sem tomar civis por combatentes."))),
    4: Quest(4,"lookout","Relatos do estreito",
        "A disputa pelos ancoradouros não é simples. Reúna os dois relatos de acesso; será preciso distinguir as ordens de patrulha dos acordos entre comunidades.",
        (("record:0","Localizar relato do convés"),("record:1","Localizar relato do porão")),50,95,
        (("Ancoradouros","Taxas, passagens e retenções de embarcações estão no centro da tensão naval."),
         ("Registros de acesso","O registro de uma cobrança não equivale à aceitação de sua legitimidade."))),
    5: Quest(5,"refuge","A rota dos refúgios",
        "As tropas pesadas dificultam nossa saída. Desarme uma delas e encontre o registro na galeria; quem vive da pesca não deve pagar pela disputa das guarnições.",
        (("defeat:nogard_heavy","Derrotar um infante pesado"),("record:1","Localizar registro da galeria")),60,110,
        (("Vozes do porto","Os interesses de comandos, comerciantes e moradores de Nogard não são idênticos."),
         ("Resguardar a passagem","A defesa das comunidades deve preservar acessos, refúgios e a circulação civil."))),
}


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
