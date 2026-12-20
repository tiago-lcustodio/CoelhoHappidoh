"""Grafo de campanha independente do Pygame.

A cartografia de referência é de 788; os pontos jogáveis de 786 são
interpretações de gameplay, não novos assentamentos canônicos.
"""
from dataclasses import dataclass
import math
import random
from story import StoryProgress
from progression import Progression
from inventory import Inventory
from quests import QuestJournal


@dataclass(frozen=True)
class CampaignNode:
    id: str
    stage_id: int
    position: tuple
    short_name: str
    region: str
    description: str
    fortress: bool = False
    requires_all: bool = False
    label_offset: tuple = (0, 24)


@dataclass(frozen=True)
class Route:
    source: str
    target: str
    bends: tuple = ()


NODES = (
    CampaignNode("aurenval", 1, (286, 215), "Aurenval", "Interior de Oleakia",
                 "O bosque ocupa o interior da península. A jornada começa nas trilhas da União das Tocas.",
                 label_offset=(-18, -31)),
    CampaignNode("clareiras", 2, (405, 248), "Clareiras", "Leste de Oleakia",
                 "Caminho por terrenos abertos na direção da costa oriental. Rota terrestre alternativa.",
                 label_offset=(12, -32)),
    CampaignNode("dunas", 3, (471, 361), "Dunas", "Sul de Oleakia",
                 "Desça pelo interior até as praias meridionais. As dunas são uma interpretação da costa.",
                 label_offset=(-16, 24)),
    CampaignNode("estreito", 4, (572, 414), "Estreito", "Estreito de Nogard",
                 "As rotas de Oleakia convergem na passagem marítima que separa a península de Nogard.",
                 label_offset=(-16, -32)),
    CampaignNode("nogard", 5, (628, 471), "Fortaleza", "Ilha de Nogard",
                 "Fortaleza do arco provisório. A travessia precisa ser concluída antes de enfrentar o comandante.",
                 fortress=True, label_offset=(12, 23)),
)
ROUTES = (
    Route("aurenval", "clareiras", ((332,225),(363,242))),
    Route("aurenval", "dunas", ((303,254),(344,287),(400,316),(449,340))),
    Route("clareiras", "estreito", ((445,282),(491,303),(538,354),(547,387))),
    Route("dunas", "estreito", ((509,375),(545,403))),
    Route("estreito", "nogard", ((598,437),(618,447))),
)


class Campaign:
    """Desbloqueio por grafo; recorde por fase evita acumular pontos repetidos."""
    def __init__(self, nodes=NODES, routes=ROUTES, start="aurenval", goal="nogard", seed=None):
        nodes = tuple(nodes)
        self.nodes = {n.id:n for n in nodes}
        self.routes = tuple(routes)
        self.start, self.goal = start, goal
        if len(self.nodes)!=len(nodes) or len({n.stage_id for n in nodes})!=len(nodes):
            raise ValueError("Identificadores ou fases duplicados")
        if start not in self.nodes or goal not in self.nodes:
            raise ValueError("Início/final inexistente")
        self.incoming = {n.id:[] for n in nodes}
        self.outgoing = {n.id:[] for n in nodes}
        for r in self.routes:
            if r.source not in self.nodes or r.target not in self.nodes:
                raise ValueError("Rota para ponto inexistente")
            if r.target in self.outgoing[r.source]:
                raise ValueError("Rota duplicada")
            self.incoming[r.target].append(r.source)
            self.outgoing[r.source].append(r.target)
        visited, stack = set(),set()
        def visit(key):
            if key in stack:raise ValueError("Ciclo na campanha")
            if key in visited:return
            stack.add(key)
            for nxt in self.outgoing[key]:visit(nxt)
            stack.remove(key);visited.add(key)
        visit(start)
        if visited != set(self.nodes) or self.incoming[start] or self.outgoing[goal]:
            raise ValueError("Grafo deve ser alcançável desde o início e ter final sem saída")
        self.seed = random.SystemRandom().getrandbits(64) if seed is None else int(seed)
        self.records = {}
        self.story = StoryProgress()
        self.progress = Progression()
        self.inventory = Inventory()
        self.journal = QuestJournal()
        self.focus = start

    def seed_for_stage(self, stage_id):
        return random.Random(f"{self.seed}:{stage_id}").getrandbits(32)

    @property
    def completed(self):
        return frozenset(self.records)

    @property
    def total_score(self):
        return sum(self.records.values())

    @property
    def finished(self):
        return self.goal in self.records

    def available(self, key):
        if key not in self.nodes:return False
        if key == self.start or key in self.records:return True
        preds=self.incoming[key]
        return bool(preds) and (all(p in self.records for p in preds) if self.nodes[key].requires_all
                                else any(p in self.records for p in preds))

    def status(self,key):
        return "complete" if key in self.records else "open" if self.available(key) else "locked"

    def complete(self,key,points):
        if not self.available(key):
            raise ValueError("Fase bloqueada")
        previous=self.records.get(key,0)
        self.records[key]=max(previous,max(0,int(points)))
        return self.records[key]-previous

    def node_for_stage(self,stage_id):
        return next(n.id for n in self.nodes.values() if n.stage_id==stage_id)

    def next_focus(self,key):
        choices=[n for n in self.outgoing[key] if self.available(n) and n not in self.records]
        if choices:return choices[0]
        choices=[n for n in self.nodes if self.available(n) and n not in self.records]
        return choices[0] if choices else key

    def cycle(self,step=1):
        keys=list(self.nodes)
        self.focus=keys[(keys.index(self.focus)+step)%len(keys)]

    def move(self,dx,dy):
        """Seleciona espacialmente na direção pedida, inclusive destinos bloqueados."""
        x,y=self.nodes[self.focus].position
        candidates=[]
        for key,node in self.nodes.items():
            if key==self.focus:continue
            ax,ay=node.position[0]-x,node.position[1]-y
            dist=math.hypot(ax,ay)
            forward=ax*dx+ay*dy
            if forward>0:
                candidates.append((dist/(forward/dist)**2,key))
        if candidates:self.focus=min(candidates)[1]
