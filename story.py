"""Diálogos e recrutamento, sem dependência de Pygame.

Texto de gameplay provisório para 786, baseado nas funções dos heróis já
definidas no jogo. O vigia é um NPC genérico, não um personagem canônico.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    speaker: str
    text: str


@dataclass(frozen=True)
class Scene:
    id: str
    title: str
    location: str
    lines: tuple
    recruit: str = ""


INTRO = Scene("intro", "O chamado da costa", "Bosque de Aurenval", (
    Line("vigia", "Happidoh! Os caminhos da costa já não são seguros. Chegaram relatos de patrulhas de Nogard nas trilhas."),
    Line("happidoh", "Vou conferir os acessos. Primeiro precisamos saber por onde ainda é possível passar."),
    Line("vigia", "As tocas têm suas próprias assembleias. Defenda os acessos, mas não ataque pescadores nem moradores."),
))
ROUTES = Scene("routes", "Uma decisão no caminho", "Saída de Aurenval", (
    Line("happidoh", "O bosque ficou para trás. Posso seguir pelas clareiras a leste ou seguir pelas margens das tocas."),
    Line("happidoh", "Ambas as trilhas levam à costa. Vou escolher pelo mapa e voltar se precisar explorar a outra."),
))


def forty_scene(stage_id):
    location = {2: "Clareiras de Oleakia", 3: "Margens das Tocas"}[stage_id]
    return Scene("forty", "Um escudo para a jornada", location, (
        Line("forty", "Happidoh! Estou ajudando a proteger as comunidades daqui. As patrulhas estão chegando cada vez mais longe."),
        Line("happidoh", "Precisamos chegar ao estreito, mas não sabemos o que nos espera pelo caminho."),
        Line("forty", "Então conte comigo. Meu escudo pode segurar os inimigos mais pesados enquanto buscamos uma passagem."),
        Line("happidoh", "Vamos juntos. No mapa, podemos decidir quem lidera cada trecho."),
    ), "forty")


FORM = Scene("form", "O peso dos relatos", "Antes da Fortaleza de Aurenval", (
    Line("form", "Enfim encontrei vocês. Cruzei os relatos sobre a presença de Nogard: há uma guarnição adiante."),
    Line("forty", "Precisamos descobrir como passar pelas defesas da fortaleza."),
    Line("form", "Posso ajudar com meus dardos. À distância, consigo abrir oportunidades que não teríamos no combate próximo."),
    Line("happidoh", "Agora somos três. Vamos decidir quem lidera a investida."),
), "form")
FORT_5 = Scene("forte5", "Aurenval resiste", "Fortaleza de Aurenval", (
    Line("forty", "A primeira guarnição recuou. As comunidades podem reabrir as trilhas."),
    Line("form", "Os relatos apontam para os ancoradouros do leste. Há outras patrulhas por lá."),
))
FORT_10 = Scene("forte10", "Os ancoradouros", "Fortaleza dos Ancoradouros", (
    Line("form", "Encontramos registros de retenções e cobranças. Precisamos conferir os acessos do sul."),
    Line("happidoh", "Seguiremos pela península. Os pescadores precisam voltar a circular."),
))
FORT_15 = Scene("forte15", "Rumo à ponta", "Fortaleza Meridional", (
    Line("forty", "A guarnição do sul recuou. Mas a ponta continua bloqueada."),
    Line("happidoh", "Vamos assegurar a última passagem antes do estreito."),
))
ENDING = Scene("ending", "O primeiro arco", "Fortaleza da Ponta", (
    Line("forty", "As trilhas e os refúgios estão mais seguros. Hoje, as famílias podem respirar um pouco."),
    Line("form", "Reunimos relatos sobre retenções, cobranças e acessos. São testemunhos que as assembleias precisam ouvir."),
    Line("happidoh", "Comecei sozinho no bosque. Agora somos três, e temos muito mais motivos para continuar."),
    Line("forty", "Para além da água está Nogard. A crise não acabou; ainda não atravessamos o estreito."),
    Line("happidoh", "Por hoje, voltaremos às comunidades. Há caminhos que ainda podemos descobrir. Depois, seguiremos para o estreito."),
))

DEPARTURE = Scene("departure", "Depois da ponta", "Partida de Oleakia", (
    Line("form", "Os relatos seguem para as assembleias. Precisamos verificar as passagens do outro lado."),
    Line("forty", "Protejam os barcos civis. Atravessemos sem confundir marinheiros e moradores com tropas."),
    Line("happidoh", "Seguiremos pelos conveses e passadiços. Cuidado com os vãos sobre a água."),
))
LANDING = Scene("landing", "À vista de Nogard", "Ilha de Nogard", (
    Line("form", "Chegamos à ilha. Há moradores que também dependem da circulação pelo estreito."),
    Line("forty", "O posto de comando costeiro está adiante. Nossa missão é garantir a passagem, não tomar a ilha."),
))
COASTAL_VICTORY = Scene("coastal_victory", "Além da fortaleza", "Fortaleza costeira", (
    Line("happidoh", "A guarnição recuou. Agora conhecemos os acessos das duas margens."),
    Line("form", "Levaremos os registros às comunidades. A passagem segura ainda depende de negociações."),
    Line("forty", "Não se trata de conquistar Nogard. As famílias devem poder navegar sem medo."),
    Line("happidoh", "Ainda faltam os postos do interior. Sigamos até a cidadela; precisamos das ordens que mantêm o estreito interditado."),
))


ISLAND = Scene("island", "O outro lado da crise", "Ravinas de Nogard", (
    Line("happidoh", "As trilhas daqui sobem muito além dos cais. Vamos procurar as passagens que os moradores usam."),
    Line("form", "As ordens da costa não explicam tudo. Se encontrarmos os registros do comando central, poderemos confrontar as versões."),
    Line("forty", "Os civis ficam fora da disputa. Abram caminho, mas não ataquem quem não estiver combatendo."),
))
TOWERS = Scene("towers", "A vigília interrompida", "Torres da Vigília", (
    Line("forty", "O guardião das torres caiu. As passagens interiores estão livres."),
    Line("form", "As ordens apontam para a cidadela. Levemos evidências, não promessas de conquista."),
))
CITADEL = Scene("citadel", "O último acesso", "Cidadela do Estreito", (
    Line("happidoh", "Do alto das cristas, vimos a última guarnição. É aqui que termina nossa busca pelas ordens."),
    Line("forty", "O comandante alterna investidas e projéteis. Observem seus sinais e usem os intervalos."),
    Line("form", "Quando ele recuar, reuniremos os registros para as comunidades das duas margens."),
))
FINALE = Scene("finale", "Passagens para a paz", "Cidadela do Estreito", (
    Line("forty", "O comando da interdição recuou. Não viemos governar Nogard; viemos abrir uma passagem."),
    Line("form", "Temos testemunhos e ordens de ambas as margens. Agora cabe às assembleias e aos interlocutores negociar condições de circulação."),
    Line("happidoh", "Comecei seguindo trilhas no bosque. Conhecemos vilas, atravessamos o mar e chegamos até aqui juntos."),
    Line("forty", "As famílias precisam de segurança e de tempo para reconstruir. Esse é o sentido da nossa jornada."),
    Line("happidoh", "Voltaremos por onde viemos. Ainda existem caminhos que ninguém nos contou e pessoas que precisam de ajuda."),
))


class StoryProgress:
    """Eventos vistos uma vez; membros recrutados ao concluir a conversa."""
    def __init__(self):
        self._seen = set()
        self._party = ["happidoh"]

    @property
    def seen(self):
        return frozenset(self._seen)

    @property
    def party(self):
        return tuple(self._party)

    def entry_scene(self, stage_id):
        scene = {1: INTRO, 5: FORM, 21: DEPARTURE, 24: LANDING, 26: ISLAND, 30: CITADEL}.get(stage_id)
        return scene if scene and scene.id not in self._seen else None

    def clear_scene(self, stage_id):
        if stage_id in (2, 3):
            scene = forty_scene(stage_id)
        else:
            scene = {1: ROUTES, 5: FORT_5, 10: FORT_10, 15: FORT_15, 20: ENDING, 25: COASTAL_VICTORY, 28: TOWERS, 30: FINALE}.get(stage_id)
        return scene if scene and scene.id not in self._seen else None

    def finish(self, scene):
        if scene.id in self._seen:
            return False
        if scene.recruit == "form" and "forty" not in self._party:
            raise ValueError("Forty deve integrar o grupo antes de Form")
        self._seen.add(scene.id)
        if scene.recruit and scene.recruit not in self._party:
            self._party.append(scene.recruit)
        return True
