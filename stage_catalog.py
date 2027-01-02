"""Campanha de 786: locais de gameplay, não novos topônimos canônicos.

Posições no atlas regional de 900 × 600; o desenho aproxima a geografia
do mapa original de Virtude. Cada bloco de cinco termina em uma fortaleza.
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
    Stage(1,"aurenval","Bosque de Aurenval","Trilhas de coleta e refúgio","deep_forest",(305,180),"Interior de Oleakia"),
    Stage(2,"clareiras","Clareiras de Oleakia","Cultivos e terraços","meadow",(390,207),"Interior de Oleakia"),
    Stage(3,"margens","Margens das Tocas","Caminhos baixos junto às águas","meadow",(255,234),"Ocidente de Oleakia"),
    Stage(4,"depositos","Depósitos de Aurenval","Reservas, porões e passarelas","deep_forest",(335,260),"Interior de Oleakia"),
    Stage(5,"forte_aurenval","Fortaleza de Aurenval","Posto avançado da patrulha","dark_castle",(405,269),"Interior de Oleakia"),
    Stage(6,"trilhas","Trilhas Orientais","Bosque entre os acessos","deep_forest",(430,310),"Leste de Oleakia"),
    Stage(7,"cais_leste","Cais Orientais","Embarcações ancoradas na península","ships",(485,345),"Costa oriental"),
    Stage(8,"baixios","Baixios de Oleakia","Prados úmidos e canais","wetland",(355,340),"Leste de Oleakia"),
    Stage(9,"estrada_leste","Estrada dos Ancoradouros","Passagens e cargas contestadas","meadow",(418,378),"Costa oriental"),
    Stage(10,"forte_leste","Fortaleza dos Ancoradouros","Guarnição costeira","dark_castle",(482,391),"Leste de Oleakia"),
    Stage(11,"bosque_sul","Bosque Meridional","Refúgios e trilhas antigas","deep_forest",(365,405),"Sul de Oleakia"),
    Stage(12,"dunas","Dunas Meridionais","Arenito e ventos costeiros","desert",(310,445),"Sul de Oleakia"),
    Stage(13,"cais_oeste","Pequenos Cais","Travessias locais entre depósitos","ships",(407,447),"Costa meridional"),
    Stage(14,"ruinas","Ruínas Costeiras","Passagens sob o arenito","desert",(355,488),"Sul de Oleakia"),
    Stage(15,"forte_sul","Fortaleza Meridional","Pátio militar fortificado","dark_castle",(410,526),"Sul de Oleakia"),
    Stage(16,"brejos","Brejos da Ponta","Vegetação baixa e canais interiores","wetland",(470,492),"Ponta meridional"),
    Stage(17,"estaleiros","Estaleiros da Ponta","Passadiços e embarcações em reparo","ships",(520,452),"Costa da ponta"),
    Stage(18,"falésias","Falésias da Ponta","Acessos entre dunas e rochas","desert",(475,548),"Costa da ponta"),
    Stage(19,"vigilia","Vigília da Costa","Últimos ancoradouros continentais","ships",(540,525),"Ponta de Oleakia"),
    Stage(20,"forte_ponta","Fortaleza da Ponta","Última guarnição antes do estreito","dark_castle",(575,490),"Ponta de Oleakia"),
    Stage(21,"partida","Partida de Oleakia","Cargas e passadiços rumo ao mar","ships",(608,521),"Ancoradouros da ponta"),
    Stage(22,"estreito","Estreito de Nogard","Conveses, porões e mar aberto","ships",(635,500),"Estreito de Nogard"),
    Stage(23,"bloqueio","Bloqueio naval","Travessia entre embarcações de patrulha","ships",(628,456),"Estreito de Nogard"),
    Stage(24,"desembarque","Desembarque em Nogard","Falésias e acessos da ilha","desert",(675,461),"Ilha de Nogard"),
    Stage(25,"forte_nogard","Fortaleza costeira","Posto de comando junto à passagem","dark_castle",(716,485),"Ilha de Nogard"),
    Stage(26,"ravinas_nogard","Ravinas de Nogard","Escarpas expostas e caminhos subterrâneos","desert",(655,285),"Ilha de Nogard"),
    Stage(27,"nascentes_nogard","Nascentes da ilha","Brejos, galerias e passagens inundadas","wetland",(730,285),"Ilha de Nogard"),
    Stage(28,"torres_nogard","Torres da Vigília","Muralhas, armadilhas e guardião de elite","dark_castle",(805,285),"Ilha de Nogard"),
    Stage(29,"cristas_nogard","Cristas de Nogard","Altos caminhos, ventos e abismos","deep_forest",(805,350),"Ilha de Nogard"),
    Stage(30,"cidadela_nogard","Cidadela do Estreito","O comando central da interdição naval","dark_castle",(730,350),"Ilha de Nogard"),
)
MARITIME_STAGES = (22, 23)
STAGE_BY_ID = {s.id:s for s in STAGES}
# Dois caminhos alternativos por região, convergência antes do forte.
ROUTE_IDS = tuple(edge for start in (1,6,11,16) for edge in (
    (start,start+1),(start,start+2),(start+1,start+3),(start+2,start+3),(start+3,start+4)
)) + ((5,6),(10,11),(15,16),(20,21),(21,22),(22,23),(23,24),(24,25),(25,26),(26,27),(27,28),(28,29),(29,30))
FORTRESSES = tuple(s.id for s in STAGES if s.id%5==0)
# Cavalaria apenas onde há solo firme (nunca cais, brejos ou galerias).
CAVALRY_STAGES = (5,9,10,12,14,15,18,20)


# Nível indicativo de entrada, não bloqueia a viagem e não escala com o jogador.
# Calibrado com as recompensas reais de uma rota mínima e 65% das patrulhas.
RECOMMENDED_LEVELS=(1,2,2,4,5,6,7,7,8,9,10,10,11,11,12,12,13,13,14,15,15,16,16,17,17,18,18,19,19,20)

def recommended_level(stage):
    if not 1<=stage<=len(STAGES):raise ValueError("Fase inválida")
    return RECOMMENDED_LEVELS[stage-1]

def readiness(stage,level):
    gap=level-recommended_level(stage)
    if gap<=-3:return "Desafio elevado"
    if gap<0:return "Abaixo da recomendação"
    if gap<=2:return "Preparação adequada"
    return "Acima da recomendação"

def difficulty(stage):
    # As primeiras três fases dão espaço para aprender; equipamento e
    # upgrades amortecem o crescimento nos setores posteriores.
    i=stage-1;early=min(i,4);late=max(0,i-4)
    island=max(0,stage-25)
    return {"level":recommended_level(stage),"hp":round((1+.045*early+.049*late+.0012*late*late)*(1+.02*island),3),
            "spd":round(1+.014*i+.00022*i*i,3),
            "dmg":round((1+.031*i+.00052*i*i)*(1+.012*island),3),
            "windup":round(max(.72,1-.0095*i),3)}
