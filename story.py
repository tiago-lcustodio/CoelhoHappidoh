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
    Line("happidoh", "O bosque ficou para trás. Posso seguir pelas clareiras a leste ou descer até as dunas do sul."),
    Line("happidoh", "Ambas as trilhas levam à costa. Vou escolher pelo mapa e voltar se precisar explorar a outra."),
))


def forty_scene(stage_id):
    location = {2: "Clareiras de Oleakia", 3: "Dunas Meridionais"}[stage_id]
    return Scene("forty", "Um escudo para a jornada", location, (
        Line("forty", "Happidoh! Estou ajudando a proteger as comunidades daqui. As patrulhas estão chegando cada vez mais longe."),
        Line("happidoh", "Precisamos chegar ao estreito, mas não sabemos o que nos espera pelo caminho."),
        Line("forty", "Então conte comigo. Meu escudo pode segurar os inimigos mais pesados enquanto buscamos uma passagem."),
        Line("happidoh", "Vamos juntos. No mapa, podemos decidir quem lidera cada trecho."),
    ), "forty")


FORM = Scene("form", "O peso dos relatos", "Antes da fortaleza de Nogard", (
    Line("form", "Enfim encontrei vocês. Cruzei os relatos sobre a presença de Nogard: há uma guarnição adiante."),
    Line("forty", "Precisamos descobrir como passar pelas defesas da fortaleza."),
    Line("form", "Posso ajudar com meus dardos. À distância, consigo abrir oportunidades que não teríamos no combate próximo."),
    Line("happidoh", "Agora somos três. Vamos decidir quem lidera a investida."),
), "form")
ENDING = Scene("ending", "O primeiro arco", "Fortaleza de Nogard", (
    Line("forty", "A fortaleza foi vencida. Por enquanto, podemos respirar."),
    Line("form", "Ainda há muito a investigar. Precisamos verificar as cobranças, as retenções e as passagens contestadas."),
    Line("happidoh", "Vamos guardar o que aprendemos e voltar ao mapa. As outras trilhas ainda podem esconder respostas."),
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
        scene = {1: INTRO, 5: FORM}.get(stage_id)
        return scene if scene and scene.id not in self._seen else None

    def clear_scene(self, stage_id):
        if stage_id in (2, 3):
            scene = forty_scene(stage_id)
        else:
            scene = {1: ROUTES, 5: ENDING}.get(stage_id)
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
