"""Tela de provisões e comércio entre as fases."""
import pygame
from constants import CHARACTERS, GOLD, WHITE, UI_BG, UI_BORDER
from inventory import CATALOG, REPORT_PRICE, EQUIPMENT
from item_art import item_symbol
from assets import make_portrait


class InventoryView:
    rows = (*CATALOG, "trade")

    def __init__(self):
        self.title = pygame.font.SysFont("georgia", 32, bold=True)
        self.heading = pygame.font.SysFont("georgia", 23, bold=True)
        self.body = pygame.font.SysFont("georgia", 19)
        self.small = pygame.font.SysFont("georgia", 16)
        self.row_rects = [pygame.Rect(658, 150+i*73, 566, 65) for i in range(len(self.rows))]
        self.back_rect = pygame.Rect(56, 632, 180, 43)
        self.left_rect = pygame.Rect(56, 244, 45, 45)
        self.right_rect = pygame.Rect(553, 244, 45, 45)

    def label(self, screen, text, pos, color=WHITE, font=None):
        screen.blit((font or self.body).render(text, True, color), pos)

    def draw(self, screen, campaign, hero, focus, message):
        inv = campaign.inventory
        screen.fill((20,26,34))
        self.label(screen, "Entreposto de Oleakia", (56,23), GOLD, self.title)
        self.label(screen, "Comerciante de provisões • Prepare o grupo antes da próxima missão.", (56,69), WHITE)
        screen.blit(item_symbol("coin",38),(1000,28))
        self.label(screen, f"{inv.coins} moedas", (1042,36), GOLD, self.heading)
        pygame.draw.rect(screen, UI_BG,(40,118,575,490),border_radius=12)
        pygame.draw.rect(screen,UI_BORDER,(40,118,575,490),2,border_radius=12)
        self.label(screen,"Bolsa do grupo",(57,133),GOLD,self.heading)
        for i, (kind, count, name) in enumerate((
            ("bandage",inv.supplies["bandage"],"Kits de curativos"),
            ("tonic",inv.supplies["tonic"],"Tônicos"),
            ("scroll",inv.scrolls,"Pergaminhos"))):
            x = 57 + i*183
            screen.blit(item_symbol(kind,35),(x,174))
            self.label(screen,f"{count} • {name}",(x+38,184),WHITE,self.small)
        pygame.draw.line(screen,UI_BORDER,(57,225),(598,225))
        for rect, symbol in ((self.left_rect,"‹"),(self.right_rect,"›")):
            pygame.draw.rect(screen,(44,54,63),rect,border_radius=6)
            self.label(screen,symbol,(rect.x+16,rect.y+7),GOLD,self.heading)
        screen.blit(make_portrait(hero,74),(120,246))
        self.label(screen,CHARACTERS[hero]["name"],(210,251),GOLD,self.heading)
        self.label(screen,f"Nível {campaign.progress.level(hero)} • equipamento individual",(210,281),WHITE,self.small)
        stats = inv.stats(hero,campaign.progress.stats(hero))
        self.label(screen,f"Vida {stats['hp']}  •  Ataque {stats['attack_dmg']}  •  Stamina {stats['stamina']}",(58,334))
        for i, kind in enumerate(EQUIPMENT):
            item = CATALOG[kind]
            y=380+i*65
            screen.blit(item_symbol(kind,46),(58,y))
            self.label(screen,item.name,(115,y+1))
            owned=kind in inv.equipment[hero]
            self.label(screen,item.detail if owned else "Sem aprimoramento",(115,y+28),(149,213,173) if owned else (171,173,179),self.small)
        self.label(screen,"Mercadorias",(658,118),GOLD,self.heading)
        for i, kind in enumerate(self.rows):
            rect=self.row_rects[i]
            pygame.draw.rect(screen,(45,55,65) if focus==i else UI_BG,rect,border_radius=7)
            pygame.draw.rect(screen,GOLD if focus==i else (76,78,77),rect,2 if focus==i else 1,border_radius=7)
            if kind=="trade":
                name,detail,price="Entregar pergaminho","Relatos de exploração • 1 pergaminho",f"+{REPORT_PRICE} moedas"
                icon="scroll"
                color=GOLD if inv.scrolls else (153,153,153)
            else:
                item=CATALOG[kind]
                name,detail,icon=item.name,item.detail,kind
                owned=kind in inv.equipment[hero]
                price="Equipado" if owned else f"{item.price} moedas"
                color=(149,213,173) if owned else GOLD if inv.coins>=item.price else (153,153,153)
            screen.blit(item_symbol(icon,43),(rect.x+9,rect.y+11))
            self.label(screen,name,(rect.x+63,rect.y+7))
            self.label(screen,detail,(rect.x+63,rect.y+35),(186,197,206),self.small)
            rendered=self.small.render(price,True,color)
            screen.blit(rendered,(rect.right-rendered.get_width()-15,rect.y+23))
        pygame.draw.rect(screen,(44,54,63),self.back_rect,border_radius=7)
        self.label(screen,"ESC • Voltar",(74,644),GOLD)
        self.label(screen,"← → herói  |  ↑ ↓ mercadoria  |  ENTER negociar ou clique",(254,646),WHITE,self.small)
        self.label(screen,message,(658,600),GOLD,self.small)
