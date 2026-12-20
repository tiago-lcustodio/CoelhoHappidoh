"""Cenas de conversa sobre a cartografia, com retratos e navegação simples."""
from pathlib import Path
import pygame
from constants import CHARACTERS, GOLD, WHITE, UI_BORDER
from assets import get_assets
from quests import NPC_NAMES
from npc_art import npc_sprite


class DialogueView:
    def __init__(self):
        self.title = pygame.font.SysFont("georgia", 31, bold=True)
        self.name = pygame.font.SysFont("georgia", 26, bold=True)
        self.body = pygame.font.SysFont("georgia", 24)
        self.small = pygame.font.SysFont("georgia", 17)
        self.next_rect = pygame.Rect(936, 610, 282, 50)
        self.watchman = pygame.image.load(str(Path(__file__).resolve().parent / "art" / "vigia.png")).convert_alpha()

    def _text(self, surface, font, text, color, xy):
        surface.blit(font.render(text, True, color), xy)

    def lines(self, text, width):
        lines, line = [], ""
        for word in text.split():
            trial = (line + " " + word).strip()
            if line and self.body.size(trial)[0] > width:
                lines.append(line)
                line = word
            else:
                line = trial
        if line:
            lines.append(line)
        return lines

    def draw(self, screen, scene, index, time_s):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((9, 15, 22, 197))
        screen.blit(overlay, (0, 0))
        line = scene.lines[index]
        speaker = line.speaker
        name = CHARACTERS[speaker]["name"] if speaker in CHARACTERS else NPC_NAMES.get(speaker,"Vigia de Aurenval")
        self._text(screen, self.title, scene.title, GOLD, (66, 32))
        self._text(screen, self.small, scene.location, WHITE, (68, 76))

        # Only characters who participate in this conversation appear.
        actors = tuple(dict.fromkeys(item.speaker for item in scene.lines))
        spacing = 320
        left = (screen.get_width() - spacing * len(actors)) // 2
        for i, actor in enumerate(actors):
            rect = pygame.Rect(left + i*spacing + 30, 120, 260, 290)
            active = actor == speaker
            pygame.draw.rect(screen, (40, 50, 54) if active else (26, 34, 39), rect, border_radius=12)
            pygame.draw.rect(screen, GOLD if active else (75, 80, 78), rect, 2, border_radius=12)
            if actor == "vigia":
                sprite = self.watchman
            elif actor in NPC_NAMES:
                sprite = npc_sprite(actor,(174,232),time_s,active)
            else:
                sprite = get_assets().scaled_hero(actor, 1, "idle_front", time_s, (240, 240))
            if not active:
                sprite = sprite.copy()
                sprite.set_alpha(112)
            screen.blit(sprite, sprite.get_rect(midbottom=(rect.centerx, rect.bottom-20)))

        box = pygame.Rect(44, 425, 1192, 265)
        pygame.draw.rect(screen, (22, 28, 37), box, border_radius=12)
        pygame.draw.rect(screen, UI_BORDER, box, 2, border_radius=12)
        self._text(screen, self.name, name, GOLD, (68, 448))
        for row, value in enumerate(self.lines(line.text, 1134)):
            self._text(screen, self.body, value, WHITE, (70, 495 + row*31))
        last = index == len(scene.lines)-1
        if last and scene.recruit:
            self._text(screen, self.small, CHARACTERS[scene.recruit]["name"] + " entrará no grupo.", (149, 213, 173), (70, 625))
        else:
            self._text(screen, self.small, f"Fala {index+1}/{len(scene.lines)} • ENTER / Espaço", (178, 188, 195), (70, 625))
        pygame.draw.rect(screen, (132, 98, 47), self.next_rect, border_radius=6)
        label = "Recrutar" if last and scene.recruit else "Concluir" if last else "Continuar"
        value = self.body.render(label, True, WHITE)
        screen.blit(value, value.get_rect(center=self.next_rect.center))
