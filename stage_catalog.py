"""Campanha de 786: locais de gameplay, não novos topônimos canônicos.

Posições no atlas original de 900 × 600; a visão aproxima a península
sem alterar suas costas. Cada bloco de cinco termina em uma fortaleza.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Stage:
    id: int
    key: str
    name: str
    subtitle: str
    theme: str
    position: tuple
    region: str


STAGES = (
    Stage(1,"aurenval","Bosque de Aurenval","Trilhas de coleta e refúgio","deep_forest",(253,167),"Interior de Oleakia"),
    Stage(2,"clareiras","Clareiras de Oleakia","Cultivos e terraços","meadow",(317,161),"Interior de Oleakia"),
    Stage(3,"margens","Margens das Tocas","Caminhos baixos junto às águas","meadow",(220,214),"Ocidente de Oleakia"),
    Stage(4,"depositos","Depósitos de Aurenval","Reservas, porões e passarelas","deep_forest",(296,223),"Interior de Oleakia"),
    Stage(5,"forte_aurenval","Fortaleza de Aurenval","Posto avançado da patrulha","dark_castle",(350,215),"Interior de Oleakia"),
    Stage(6,"trilhas","Trilhas Orientais","Bosque entre os acessos","deep_forest",(378,178),"Leste de Oleakia"),
    Stage(7,"cais_leste","Cais Orientais","Embarcações ancoradas na península","ships",(427,203),"Costa oriental"),
    Stage(8,"baixios","Baixios de Oleakia","Prados úmidos e canais","wetland",(392,258),"Leste de Oleakia"),
    Stage(9,"estrada_leste","Estrada dos Ancoradouros","Passagens e cargas contestadas","meadow",(442,263),"Costa oriental"),
    Stage(10,"forte_leste","Fortaleza dos Ancoradouros","Guarnição costeira","dark_castle",(472,297),"Leste de Oleakia"),
    Stage(11,"bosque_sul","Bosque Meridional","Refúgios e trilhas antigas","deep_forest",(325,286),"Sul de Oleakia"),
    Stage(12,"dunas","Dunas Meridionais","Arenito e ventos costeiros","desert",(383,319),"Sul de Oleakia"),
    Stage(13,"cais_oeste","Pequenos Cais","Travessias locais entre depósitos","ships",(340,326),"Costa meridional"),
    Stage(14,"ruinas","Ruínas Costeiras","Passagens sob o arenito","desert",(425,342),"Sul de Oleakia"),
    Stage(15,"forte_sul","Fortaleza Meridional","Pátio militar fortificado","dark_castle",(458,354),"Sul de Oleakia"),
    Stage(16,"brejos","Brejos da Ponta","Vegetação baixa e canais interiores","wetland",(485,321),"Ponta meridional"),
    Stage(17,"estaleiros","Estaleiros da Ponta","Passadiços e embarcações em reparo","ships",(520,345),"Costa da ponta"),
    Stage(18,"falésias","Falésias da Ponta","Acessos entre dunas e rochas","desert",(472,386),"Costa da ponta"),
    Stage(19,"vigilia","Vigília da Costa","Últimos ancoradouros continentais","ships",(511,386),"Ponta de Oleakia"),
    Stage(20,"forte_ponta","Fortaleza da Ponta","Última guarnição antes do estreito","dark_castle",(546,371),"Ponta de Oleakia"),
)
STAGE_BY_ID = {s.id:s for s in STAGES}
# Dois caminhos alternativos por região, convergência antes do forte.
ROUTE_IDS = tuple(edge for start in (1,6,11,16) for edge in (
    (start,start+1),(start,start+2),(start+1,start+3),(start+2,start+3),(start+3,start+4)
)) + ((5,6),(10,11),(15,16))
FORTRESSES = tuple(s.id for s in STAGES if s.id%5==0)
# Cavalaria apenas onde há solo firme (nunca cais, brejos ou galerias).
CAVALRY_STAGES = (5,9,10,12,14,15,18,20)


def difficulty(stage):
    i=stage-1
    # Mantém o primeiro setor homologado. A partir da fase 6, a curva
    # desacelera: vida e dano ainda crescem, mas não tornam reservas inviáveis.
    early=min(i,4); late=max(0,i-4)
    return {"hp":round(1+.045*early+.031*late,3),
            "spd":round(1+.017*early+.012*late,3),
            "dmg":round(1+.034*early+.024*late,3),
            "windup":round(max(.75,1-.016*early-.012*late),3)}
