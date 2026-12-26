"""Leitura imediata com contraste, sem avançar a simulação."""
import pygame
from constants import GOLD, WHITE, UI_BG, UI_BORDER

def draw(screen,doc):
    shade=pygame.Surface(screen.get_size(),pygame.SRCALPHA);shade.fill((8,13,20,205));screen.blit(shade,(0,0))
    panel=pygame.Rect(145,55,990,610)
    pygame.draw.rect(screen,UI_BG,panel,border_radius=14);pygame.draw.rect(screen,UI_BORDER,panel,2,border_radius=14)
    head=pygame.font.SysFont("georgia",31,bold=True);body=pygame.font.SysFont("georgia",23);small=pygame.font.SysFont("georgia",17)
    screen.blit(small.render(doc.kind+" • 786 da III Era",True,GOLD),(190,86))
    for size in (31,28,25,22):
        head=pygame.font.SysFont("georgia",size,bold=True)
        if head.size(doc.title)[0]<=890:break
    screen.blit(head.render(doc.title,True,GOLD),(190,121))
    def lines_for(font):
        lines=[]
        for paragraph in doc.text.split("\n"):
            if not paragraph:lines.append("");continue
            line=""
            for word in paragraph.split():
                test=(line+" "+word).strip()
                if font.size(test)[0]>890 and line:lines.append(line);line=word
                else:line=test
            if line:lines.append(line)
        return lines
    for px in (23,21,19,17):
        body=pygame.font.SysFont("georgia",px);lines=lines_for(body);step=body.get_linesize()+4
        if sum(step if line else 10 for line in lines)<=410:break
    y=194
    for line in lines:
        if not line:y+=10;continue
        screen.blit(body.render(line,True,WHITE),(190,y));y+=step
    screen.blit(small.render("ENTER / Espaço / ESC • Continuar viagem  |  J • consultar depois",True,GOLD),(190,618))
