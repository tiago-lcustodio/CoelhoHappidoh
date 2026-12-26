"""Leitura imediata com contraste, sem avançar a simulação."""
import pygame
from constants import GOLD, WHITE, UI_BG, UI_BORDER

def draw(screen,doc):
    shade=pygame.Surface(screen.get_size(),pygame.SRCALPHA);shade.fill((8,13,20,205));screen.blit(shade,(0,0))
    panel=pygame.Rect(145,55,990,610)
    pygame.draw.rect(screen,UI_BG,panel,border_radius=14);pygame.draw.rect(screen,UI_BORDER,panel,2,border_radius=14)
    head=pygame.font.SysFont("georgia",31,bold=True);body=pygame.font.SysFont("georgia",23);small=pygame.font.SysFont("georgia",17)
    screen.blit(small.render(doc.kind+" • 786 da III Era",True,GOLD),(190,86))
    screen.blit(head.render(doc.title,True,GOLD),(190,121))
    y=194
    for paragraph in doc.text.split("\n"):
        if not paragraph:y+=12;continue
        line=""
        for word in paragraph.split():
            test=(line+" "+word).strip()
            if body.size(test)[0]>890 and line:
                screen.blit(body.render(line,True,WHITE),(190,y));y+=30;line=word
            else:line=test
        if line:screen.blit(body.render(line,True,WHITE),(190,y));y+=33
    screen.blit(small.render("ENTER / Espaço / ESC • Continuar viagem  |  J • consultar depois",True,GOLD),(190,618))
