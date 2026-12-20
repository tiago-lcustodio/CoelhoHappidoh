"""Indicadores da jornada, independentes da interface e da simulação."""
from dataclasses import dataclass
from constants import FPS
from quests import QUESTS


@dataclass
class Journey:
    # O relógio mede passos de simulação ativos, não tempo de calendário.
    ticks: int = 0
    attempts: int = 0
    defeats: int = 0
    legacy: bool = False
    acknowledged: bool = False

    @property
    def elapsed(self):
        seconds = self.ticks // FPS
        return f"{seconds//3600:02d}:{seconds//60%60:02d}:{seconds%60:02d}"


def totals(campaign):
    claims = set().union(*campaign.progress._claimed.values())
    return {
        "stages": len(campaign.completed),
        "fortresses": sum(n.fortress and n.id in campaign.completed for n in campaign.nodes.values()),
        "quests": len(campaign.journal.completed),
        "records": sum(len(campaign.journal.records(s)) for s in QUESTS),
        "galleries": sum(event.startswith("tunnel:") for _, event in campaign.inventory._claimed),
        "secrets": sum(event.startswith("secret:") and event.endswith(":discovery")
                       for _, event in campaign.inventory._claimed),
        "chests": sum(event in ("chest:upper","chest:surface","chest:gallery")
                      for _,event in campaign.inventory._claimed),
        "settlements": sum(event.startswith("site:") and event.endswith(":visit") for _,event in campaign.inventory._claimed),
        "conversations": sum(event.startswith("site:") and ":talk:" in event for _,event in campaign.inventory._claimed),
        "personal_quests": sum(event.startswith("personal:") and event.endswith(":complete") for _,event in campaign.inventory._claimed),
        "camp_conversations": sum(event.startswith("camp:talk:") for _,event in campaign.inventory._claimed),
        "support_stages": sum(event=="support:use" for entries in campaign.progress._claimed.values() for _,event in entries),
        "cooperative_stages": sum(event=="support:cooperation" for _,event in campaign.inventory._claimed),
        "enemies": sum(event.startswith("enemy:") for _, event in claims),
        "score": campaign.total_score,
    }
