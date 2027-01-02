"""Crônica da campanha, consultável sem encerrar a exploração."""
import pygame
from assets import get_assets
from constants import CHARACTERS, GOLD, WHITE
from journey import totals
from quests import QUESTS


class JourneyView:
    def __init__(self):
        self.title = pygame.font.SysFont("georgia", 38, bold=True)
        self.heading = pygame.font.SysFont("georgia", 23, bold=True)
        self.body = pygame.font.SysFont("georgia", 19)
        self.small = pygame.font.SysFont("georgia", 16)
        self.back = pygame.Rect(932, 646, 308, 46)

    def text(self, screen, value, x, y, font=None, color=WHITE):
        screen.blit((font or self.body).render(str(value), True, color), (x, y))

    def panel(self, screen, rect):
        pygame.draw.rect(screen, (28, 39, 49), rect, border_radius=10)
        pygame.draw.rect(screen, (86, 96, 96), rect, 1, border_radius=10)

    def draw(self, screen, c, time_s=0):
        screen.fill((15, 24, 32))
        t = totals(c)
        self.text(screen, "Oleakia e Nogard — Jornada concluída" if c.finished else "Crônica da jornada", 40, 25, self.title, GOLD)
        self.text(screen, "As passagens foram reconhecidas; a crise ainda exige negociação." if c.finished else "III Era, ano 786 • Acompanhe o progresso pela península, estreito e ilha.", 42, 80)
        for i, (label, value) in enumerate((
            ("Fases concluídas", f"{t['stages']}/{len(c.nodes)}"),
            ("Fortalezas", f"{t['fortresses']}/{sum(n.fortress for n in c.nodes.values())}"),
            ("Pontuação (recordes)", t["score"]),
            ("Missões secundárias", f"{t['quests']}/{len(QUESTS)}"),
            ("Relatos recuperados", f"{t['records']}/{sum(len(q.records) for q in QUESTS.values())}"),
        )):
            x = 40 + i*242
            self.panel(screen, (x, 120, 232, 85))
            self.text(screen, label, x+12, 131, self.small)
            self.text(screen, value, x+12, 157, self.heading, GOLD)
        self.panel(screen, (40, 222, 620, 399))
        self.text(screen, "Caminhos de Oleakia e Nogard", 58, 236, self.heading, GOLD)
        for i, label in enumerate(("Bosque de Aurenval", "Costa oriental", "Sul da península", "Ponta de Oleakia", "Travessia do estreito", "Interior de Nogard")):
            nodes = [n for n in c.nodes.values() if i*5 < n.stage_id <= (i+1)*5]
            y = 268+i*51
            self.text(screen, label, 58, y)
            self.text(screen, f"{sum(n.id in c.completed for n in nodes)}/{len(nodes)}", 590, y)
            for j, node in enumerate(sorted(nodes,key=lambda n:n.stage_id)):
                filled = node.id in c.completed
                color = (90, 169, 135) if filled else (65, 76, 84)
                rect = pygame.Rect(58+j*110, y+26, 100, 13)
                pygame.draw.rect(screen,color,rect,border_radius=4)
                if node.fortress:
                    pygame.draw.rect(screen,GOLD,rect,2,border_radius=4)
        self.panel(screen, (680, 222, 560, 399))
        self.text(screen, "O grupo", 698, 236, self.heading, GOLD)
        from discoveries import clear_count
        for i, hero in enumerate(c.story.party):
            w=min(177,520//len(c.story.party)); x = 700+i*w
            sprite = get_assets().profile(hero,(min(125,w-12),108),closeup=True)
            screen.blit(sprite,(x+15,270))
            self.text(screen, CHARACTERS[hero]["name"].split()[0], x+10, 380)
            self.text(screen, f"Nível {c.progress.level(hero)}", x+10, 406, self.small, GOLD)
            self.text(screen, f"{clear_count(c,hero)} fases distintas", x+10, 426, self.small)
        pygame.draw.line(screen,(86,96,96),(698,445),(1222,445))
        self.text(screen,f"Tempo em jogo: {c.journey.elapsed}",698,458)
        self.text(screen,f"Tentativas: {c.journey.attempts}  •  Derrotas: {c.journey.defeats}",698,488)
        self.text(screen,f"Adversários distintos: {t['enemies']}  •  Galerias: {t['galleries']}",698,518,self.small)
        self.text(screen,f"Moedas na bolsa: {c.inventory.coins}  •  Câmaras: {t['secrets']}  •  Baús: {t['chests']}",698,545,self.small)
        self.text(screen,f"Locais visitados: {t['settlements']}/8  •  Contatos: {t['conversations']}",698,562,self.small)
        self.text(screen,f"Treinos de apoio: {t['support_stages']}  •  Fases cooperativas: {t['cooperative_stages']}",698,583,self.small)
        self.text(screen,f"Conversas no acampamento: {t['camp_conversations']}  •  Pessoais: {t['personal_quests']}/6",698,601,self.small)
        if c.journey.legacy:
            self.text(screen,"Tempo, tentativas e derrotas contados a partir da v0.20.0.",42,597,self.small,GOLD)
        msg = (f"Todas as {len(c.nodes)} fases exploradas." if t["stages"]==len(c.nodes) else
               "Você ainda pode revisitar fases e descobrir as rotas alternativas.")
        self.text(screen,msg,42,624,self.small)
        self.text(screen,"ENTER / ESC / C — voltar ao mapa"+("  •  V — rever epílogo" if c.finished else ""),42,666,self.small)
        pygame.draw.rect(screen,(143,105,48),self.back,border_radius=6)
        label=self.body.render("Continuar pelo mapa",True,WHITE)
        screen.blit(label,label.get_rect(center=self.back.center))
