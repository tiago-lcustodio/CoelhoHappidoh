"""Atalhos compactos de apoio; sem duplicar o herói em campo."""
import math
import pygame
from constants import CHARACTERS, GOLD, UI_BG, UI_BORDER
from party import SUPPORT


def support_cards(slots, width, height):
    # Reserva o centro inferior para mensagens de interação.
    return tuple((hero, pygame.Rect(16+i*88, height-64, 84, 50))
                 for i, hero in enumerate(slots))


def draw_support_hud(screen, font, portrait, slots, session, player, mouse, blocked=False):
    hovered=None
    for i,(hero,box) in enumerate(support_cards(slots,*screen.get_size())):
        spec=SUPPORT[hero]
        remaining=session.remaining(hero)
        ready=remaining<=0 and player.stamina>=spec.cost and not blocked
        color=(160,221,191) if ready else (180,175,165)
        pygame.draw.rect(screen,UI_BG,box,border_radius=6)
        pygame.draw.rect(screen,UI_BORDER,box,1,border_radius=6)
        screen.blit(portrait(hero,26),(box.x+4,box.y+4))
        screen.blit(font.render(str(i+3),True,GOLD),(box.x+36,box.y+2))
        label=f"{math.ceil(remaining)}s" if remaining>0 else f"{spec.cost} ST"
        screen.blit(font.render(label,True,color),(box.x+34,box.y+21))
        trough=pygame.Rect(box.x+5,box.bottom-7,box.w-10,3)
        pygame.draw.rect(screen,(65,63,58),trough)
        fraction=max(0.,min(1.,1-remaining/spec.cooldown))
        if fraction:
            pygame.draw.rect(screen,color,(trough.x,trough.y,round(trough.w*fraction),trough.h))
        if box.collidepoint(mouse):
            hovered=(hero,box,i,ready)
    if hovered:
        hero,box,i,ready=hovered
        spec=SUPPORT[hero]
        name=CHARACTERS[hero]["name"]
        remaining=session.remaining(hero)
        status=(f"Recarga: {remaining:.1f}s" if remaining>0 else
                "Apoio indisponível na travessia ou acampamento" if blocked else
                "Pronto" if ready else "Stamina insuficiente")
        lines=[font.render(f"{i+3} • {name} — {spec.name}",True,GOLD),
               font.render(f"{spec.cost} ST • {status}",True,(210,208,198))]
        w=max(line.get_width() for line in lines)+18
        tip=pygame.Rect(min(box.x,screen.get_width()-w-8),box.y-48,w,44)
        pygame.draw.rect(screen,UI_BG,tip,border_radius=6)
        pygame.draw.rect(screen,UI_BORDER,tip,1,border_radius=6)
        for j,line in enumerate(lines):
            screen.blit(line,(tip.x+9,tip.y+4+j*19))
