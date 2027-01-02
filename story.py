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
    cast: tuple = ()  # (papel mecânico, identidade narrativa)


INTRO = Scene("intro", "O chamado da costa", "Bosque de Aurenval", (
    Line("vigia", "Happidoh! Ainda bem que chegou. Os carregadores que vieram da costa ontem trouxeram notícias preocupantes: patrulhas de Nogard começaram a impedir algumas passagens. Não sabemos até onde chegaram, e as famílias daqui estão receosas de sair para colher."),
    Line("happidoh", "Então vou pelo bosque primeiro. Conheço parte das trilhas, mas quero ver com meus próprios olhos o que mudou. Se encontrarmos uma rota segura, as tocas poderão decidir como continuar levando suas provisões."),
    Line("vigia", "Ótimo. Uma coisa: os caminhos não ficam todos na altura da estrada. Use A e D para andar, Espaço para saltar e W/S nas escadas. Se tiver curiosidade sobre o que há embaixo de um patamar, segure S para agachar e olhar para baixo. Procure as placas de madeira e aperte R perto delas: nossos viajantes marcam a ida e a volta."),
    Line("happidoh", "Vou ficar de olho nas marcas. E se cruzar alguém no caminho, quero ouvir o que tem a dizer antes de tirar a adaga."),
    Line("vigia", "Isso mesmo. R serve para conversar e interagir de perto. F ou o botão esquerdo atacam; o direito usa a técnica secundária no controle padrão. Use Q ou E para se defender ou esquivar. Se pedirem sua ajuda, o diário (J) guarda o combinado. E não confunda pescadores ou moradores de Nogard com os soldados. Vá com cuidado, Happidoh."),
))

ROUTES = Scene("routes", "Uma decisão no caminho", "Saída de Aurenval", (
    Line("happidoh", "O bosque ficou para trás. Tanto as clareiras a leste quanto as margens das tocas levam à costa. Vou escolher pelo mapa e voltar se precisar explorar a outra trilha."),
))


def forty_scene(stage_id):
    location = {2: "Clareiras de Oleakia", 3: "Margens das Tocas"}[stage_id]
    return Scene("forty", "Um escudo para a jornada", location, (
        Line("forty", "Happidoh! Que bom ver você inteiro. Estou fazendo o que posso por aqui; as famílias me pediram ajuda para proteger a passagem. Ontem ainda achei que a patrulha não sairia da costa, mas parece que me enganei."),
        Line("happidoh", "Também encontrei sinais delas no bosque. Quero chegar ao estreito e entender o que está acontecendo, mas sozinho não consigo guardar todos os caminhos."),
        Line("forty", "Então vamos juntos. Se encontrarmos uma patrulha pesada, deixe que eu segure a frente com meu escudo. Você pode procurar uma maneira de contornar a defesa."),
        Line("happidoh", "Combinado, Forty. Entre uma viagem e outra, decidimos pelo mapa quem vai liderar. Não precisamos enfrentar todos os perigos do mesmo jeito."),
    ), "forty")


FORM = Scene("form", "O peso dos relatos", "Antes da Fortaleza de Aurenval", (
    Line("form", "Finalmente! Ouvi dizer que estavam seguindo pela trilha. Passei a manhã comparando as histórias dos carregadores com os avisos dos vigias. Tudo aponta para uma guarnição adiante, embora alguns dos relatos se contradigam."),
    Line("forty", "Pelo menos já sabemos onde procurar. Tem gente esperando para usar essas passagens; não podemos deixar a fortaleza fechar todo o caminho."),
    Line("form", "Posso ajudar. Meus dardos alcançam pontos que vocês talvez não consigam atingir de perto. E quero ver quais das ordens realmente foram emitidas pelo comando."),
    Line("happidoh", "Faz tempo que não viajamos os três juntos. Bem, cada um tem seu jeito de lutar. Vamos escolher quem segue à frente antes de entrar."),
), "form")
FORT_5 = Scene("forte5", "Aurenval resiste", "Fortaleza de Aurenval", (
    Line("forty", "Ufa. Por enquanto ninguém mais vai impedir a passagem por aqui. Vamos deixar que as comunidades decidam quando é seguro mandar os carregadores de volta."),
    Line("form", "Enquanto vocês lutavam, consegui conferir alguns relatos. Não termina aqui: os ancoradouros a leste aparecem mais de uma vez. Quero saber se as retenções vêm da mesma ordem."),
))
FORT_10 = Scene("forte10", "Os ancoradouros", "Fortaleza dos Ancoradouros", (
    Line("form", "Agora tenho em mãos mais que notícias de boca em boca. Estas anotações falam de cobranças e de barcos impedidos de seguir. Se compararmos com o que ocorre no sul, teremos uma visão melhor da crise."),
    Line("happidoh", "Vamos pela península, então. Lembro daquele pescador que nem conseguiu sair para trabalhar. Quero que ele possa voltar ao mar quando tudo isso passar."),
))
FORT_15 = Scene("forte15", "Rumo à ponta", "Fortaleza Meridional", (
    Line("forty", "Conseguimos abrir mais um caminho, mas não me sinto pronto para comemorar. Ouvi que a ponta ainda está sob vigilância; é a última saída para quem precisa cruzar o estreito."),
    Line("happidoh", "Então é para lá que vamos. Depois poderemos ver como ajudar quem está preso do outro lado da água."),
))
ENDING = Scene("ending", "O primeiro arco", "Fortaleza da Ponta", (
    Line("forty", "As trilhas e os refúgios estão mais seguros. Hoje, as famílias podem respirar um pouco."),
    Line("form", "Reunimos relatos sobre retenções, cobranças e acessos. São testemunhos que as assembleias precisam ouvir."),
    Line("happidoh", "Comecei sozinho no bosque. Agora somos três, e temos muito mais motivos para continuar."),
    Line("forty", "Para além da água está Nogard. A crise não acabou; ainda não atravessamos o estreito."),
    Line("happidoh", "Por hoje, voltaremos às comunidades. Há caminhos que ainda podemos descobrir. Depois, seguiremos para o estreito."),
))

DEPARTURE = Scene("departure", "Depois da ponta", "Partida de Oleakia", (
    Line("form", "Deixamos com as comunidades o que reunimos até aqui. Agora quero descobrir o que dizem do outro lado do estreito; seria um erro ouvir apenas quem mora nesta margem."),
    Line("forty", "Lembrem-se de que há marinheiros civis entre esses barcos. Se encontrarmos uma patrulha, cuidado para não tirar a possibilidade de volta de quem não tem nada a ver com ela."),
    Line("happidoh", "Vou de olho nas tábuas e nos acessos aos porões. Em terra firme dá para procurar outro caminho, mas aqui um salto mal calculado pode nos custar caro."),
))
LANDING = Scene("landing", "À vista de Nogard", "Ilha de Nogard", (
    Line("form", "Finalmente, terra firme. Não deixem que a vista de uma fortaleza faça esquecer que também vivem famílias nesta ilha; elas dependem das mesmas rotas que as nossas."),
    Line("forty", "Concordo. O posto costeiro está adiante. Vamos até lá para entender a interdição, mas não viemos tomar a ilha nem mandar na vida de quem mora aqui."),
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
    Line("forty", "As torres já não seguram a passagem. Vou procurar se os outros estão bem; não quero que a pressa de chegar à cidadela nos faça deixar ninguém para trás."),
    Line("form", "Os registros confirmam o que suspeitávamos: o comando central está na cidadela. Quando voltarmos, quero levar provas que possam ser discutidas, não uma simples história de vitória."),
))
CITADEL = Scene("citadel", "O último acesso", "Cidadela do Estreito", (
    Line("happidoh", "Olhem lá embaixo. Depois de todas essas trilhas, finalmente encontramos a cidadela. Se as ordens que procuramos estão mesmo lá, é a nossa chance de entender o que mantém o estreito fechado."),
    Line("forty", "Não se apressem. Observem o comandante: quando prepara uma investida, ele abre espaço depois. Se disparar, mantenham a distância ou esperem a oportunidade de passar pela guarda."),
    Line("form", "E quando pudermos passar, não se esqueçam dos registros. São eles que permitirão às pessoas das duas margens discutir o que aconteceu."),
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
        self.testing_all_heroes = False

    @property
    def seen(self):
        return frozenset(self._seen)

    @property
    def party(self):
        if self.testing_all_heroes:
            from constants import HERO_ORDER
            return tuple(HERO_ORDER)
        return tuple(self._party)

    def entry_scene(self, stage_id):
        if stage_id==5 and "forty" not in self._party:return None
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
