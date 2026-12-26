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

    def pages(self,line):
        from story import Line
        wrapped=self.lines(line.text,1134)
        if len(wrapped)<=4:return (line,)
        return tuple(Line(line.speaker," ".join(wrapped[i:i+4])) for i in range(0,len(wrapped),4))

    def paginate(self,scene):
        from dataclasses import replace
        if scene is None:return None
        return replace(scene,lines=tuple(page for line in scene.lines for page in self.pages(line)))

    def draw(self, screen, scene, index, time_s, choice=None):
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
        spacing = min(320,1200//len(actors))
        left = (screen.get_width() - spacing * len(actors)) // 2
        for i, actor in enumerate(actors):
            rect = pygame.Rect(left + i*spacing + 12, 110, spacing-24, 191 if choice else 258)
            active = actor == speaker
            pygame.draw.rect(screen, (40, 50, 54) if active else (26, 34, 39), rect, border_radius=12)
            pygame.draw.rect(screen, GOLD if active else (75, 80, 78), rect, 2, border_radius=12)
            if actor == "vigia":
                sprite = self.watchman
            elif actor in NPC_NAMES:
                sprite = npc_sprite(actor,(174,232),time_s,active)
            else:
                sprite = get_assets().profile(actor, (min(240,rect.w-12),rect.h-32))
            if not active:
                sprite = sprite.copy()
                sprite.set_alpha(112)
            if sprite.get_width()>rect.w-10 or sprite.get_height()>rect.h-20:
                ratio=min((rect.w-10)/sprite.get_width(),(rect.h-20)/sprite.get_height())
                sprite=pygame.transform.smoothscale(sprite,(int(sprite.get_width()*ratio),int(sprite.get_height()*ratio)))
            screen.blit(sprite, sprite.get_rect(midbottom=(rect.centerx, rect.bottom-10)))

        self.choice_rects=[]
        if choice:
            box=pygame.Rect(44,312,1192,389)
            pygame.draw.rect(screen,(22,28,37),box,border_radius=12);pygame.draw.rect(screen,UI_BORDER,box,2,border_radius=12)
            self._text(screen,self.name,name,GOLD,(68,323))
            for row,value in enumerate(self.lines(line.text,1134)):self._text(screen,self.body,value,WHITE,(70,361+row*29))
            _,options=choice
            for i,opt in enumerate(options):
                r=pygame.Rect(68,510+i*45,1144,40);self.choice_rects.append(r)
                pygame.draw.rect(screen,(54,67,66),r,border_radius=6)
                pygame.draw.rect(screen,UI_BORDER,r,1,border_radius=6)
                self._text(screen,self.small,f"{i+1} • {opt.label}",WHITE,(82,r.y+9))
            return
        box = pygame.Rect(44, 390, 1192, 300)
        pygame.draw.rect(screen, (22, 28, 37), box, border_radius=12)
        pygame.draw.rect(screen, UI_BORDER, box, 2, border_radius=12)
        self._text(screen, self.name, name, GOLD, (68, 409))
        for row, value in enumerate(self.lines(line.text, 1134)):
            self._text(screen, self.body, value, WHITE, (70, 453 + row*31))
        last = index == len(scene.lines)-1
        if last and scene.recruit:
            self._text(screen, self.small, CHARACTERS[scene.recruit]["name"] + " entrará no grupo.", (149, 213, 173), (70, 625))
        else:
            self._text(screen, self.small, f"Fala {index+1}/{len(scene.lines)} • ENTER / Espaço", (178, 188, 195), (70, 625))
        pygame.draw.rect(screen, (132, 98, 47), self.next_rect, border_radius=6)
        label = "Recrutar" if last and scene.recruit else "Concluir" if last else "Continuar"
        value = self.body.render(label, True, WHITE)
        screen.blit(value, value.get_rect(center=self.next_rect.center))
