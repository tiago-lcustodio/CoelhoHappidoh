"""Tela de provisões e comércio entre as fases."""
import pygame
from constants import CHARACTERS, GOLD, WHITE, UI_BG, UI_BORDER
from inventory import CATALOG, REPORT_PRICE, EQUIPMENT, TRADE_GOODS, article_for, base_article, equipment_icon
from item_art import item_symbol
from assets import make_portrait
from settlements import BASE_MARKET
from quests import NPC_NAMES


class InventoryView:
    rows = BASE_MARKET.rows()

    def __init__(self):
        self.title = pygame.font.SysFont("georgia", 32, bold=True)
        self.heading = pygame.font.SysFont("georgia", 23, bold=True)
        self.body = pygame.font.SysFont("georgia", 19)
        self.small = pygame.font.SysFont("georgia", 16)
        self.set_market(None)
        self.back_rect = pygame.Rect(56, 632, 180, 43)
        self.left_rect = pygame.Rect(56, 290, 45, 45)
        self.right_rect = pygame.Rect(553, 290, 45, 45)

    def set_market(self,site):
        self.site=site
        self.greeting=""
        self.market=site.market if site else BASE_MARKET
        self.rows=self.market.rows()
        step=min(50,450//len(self.rows))
        self.row_rects=[pygame.Rect(658,150+i*step,566,step-3) for i in range(len(self.rows))]

    def label(self, screen, text, pos, color=WHITE, font=None):
        screen.blit((font or self.body).render(text, True, color), pos)

    def draw(self, screen, campaign, hero, focus, message):
        inv = campaign.inventory
        screen.fill((20,26,34))
        self.label(screen,self.site.name if self.site else "Entreposto de Aurenval",(56,23),GOLD,self.title)
        self.label(screen,(NPC_NAMES[self.site.merchant] if self.site else "Comerciante de provisões")+" • Preços e artigos locais", (56,69),WHITE)
        if self.greeting:self.label(screen,self.greeting,(56,95),(186,197,206),self.small)
        screen.blit(item_symbol("coin",38),(1000,28))
        self.label(screen, f"{inv.coins} moedas", (1042,36), GOLD, self.heading)
        pygame.draw.rect(screen, UI_BG,(40,118,575,490),border_radius=12)
        pygame.draw.rect(screen,UI_BORDER,(40,118,575,490),2,border_radius=12)
        self.label(screen,"Bolsa do grupo",(57,133),GOLD,self.heading)
        for i, (kind, count, name) in enumerate((
            ("bandage",inv.supplies["bandage"],"Kits"),
            ("tonic",inv.supplies["tonic"],"Tônicos"),
            ("scroll",inv.scrolls,"Relatos"),
            ("dispatch",inv.goods["dispatch"],"Ordens"),
            ("amber",inv.goods["amber"],"Âmbar"),
            ("relic",inv.goods["relic"],"Relíquias"),("herbs",inv.goods["herbs"],"Ervas"),("ore",inv.goods["ore"],"Minério"))):
            x = 57 + (i%3)*183
            y = 165 + (i//3)*30
            screen.blit(item_symbol(kind,30),(x,y))
            self.label(screen,f"{count} • {name}",(x+33,y+7),WHITE,self.small)
        keys=sum(inv.has_key(stage) for stage in range(1,21))
        charts=sum(inv.has_chart(stage) for stage in range(1,21))
        self.label(screen,f"Chaves: {keys}  •  Croquis: {charts} (pistas no diário J)",(57,258),GOLD,self.small)
        pygame.draw.line(screen,UI_BORDER,(57,276),(598,276))
        for rect, symbol in ((self.left_rect,"‹"),(self.right_rect,"›")):
            pygame.draw.rect(screen,(44,54,63),rect,border_radius=6)
            self.label(screen,symbol,(rect.x+16,rect.y+7),GOLD,self.heading)
        screen.blit(make_portrait(hero,74),(120,290))
        self.label(screen,CHARACTERS[hero]["name"],(210,292),GOLD,self.heading)
        self.label(screen,f"Nível {campaign.progress.level(hero)} • equipamento individual",(210,324),WHITE,self.small)
        stats = inv.stats(hero,campaign.progress.stats(hero))
        self.label(screen,f"Vida {stats['hp']}  •  Ataque {stats['attack_dmg']}  •  Stamina {stats['stamina']}",(58,368))
        for i, basic in enumerate(("weapon","armor","charm","technique")):
            owned=inv.equipped_for(hero,CATALOG[basic].stat)
            kind=owned or basic
            item=article_for(hero,kind)
            y=402+i*49
            screen.blit(item_symbol(equipment_icon(hero,kind),37),(58,y))
            name=stats.get("primary_name") if basic=="weapon" else stats.get("secondary_name") if basic=="technique" and stats.get("secondary_style") else None
            self.label(screen,name or (item.name if owned else base_article(hero,basic)),(105,y),WHITE,self.body)
            self.label(screen,item.detail if owned else "Equipamento inicial" if basic in ("weapon","armor") else "Sem aprimoramento",(105,y+23),(149,213,173) if owned else (171,173,179),self.small)
        self.label(screen,"Mercadorias • compra e venda",(658,118),GOLD,self.heading)
        for i, kind in enumerate(self.rows):
            rect=self.row_rects[i]
            pygame.draw.rect(screen,(45,55,65) if focus==i else UI_BG,rect,border_radius=7)
            pygame.draw.rect(screen,GOLD if focus==i else (76,78,77),rect,2 if focus==i else 1,border_radius=7)
            if kind=="trade":
                name,detail,price="Entregar relato","Relato de exploração • 1 unidade",f"+{self.market.price(kind)} moedas"
                icon="scroll"
                color=GOLD if inv.scrolls else (153,153,153)
            elif kind.startswith("sell:"):
                icon=kind[5:]
                item=TRADE_GOODS[icon]
                name,detail,price="Vender "+item.name.lower(), f"Na bolsa: {inv.goods[icon]}",f"+{self.market.price(kind)} moedas"
                color=GOLD if inv.goods[icon] else (153,153,153)
            else:
                item=article_for(hero,kind)
                name,detail,icon=item.name,item.detail,equipment_icon(hero,kind)
                previous=inv.equipped_for(hero,item.stat) if item.stat else None
                from expeditions import price as expedition_price
                price_value=expedition_price(campaign,self.site,kind,self.market.price(kind))
                owned=bool(previous and CATALOG[previous].bonus>=item.bonus)
                price="Equipado" if previous==kind else "Já superado" if owned else f"{price_value} moedas"
                color=(149,213,173) if owned else GOLD if inv.coins>=price_value else (153,153,153)
                if previous and not owned:detail += " • substitui atual"
            screen.blit(item_symbol(icon,35),(rect.x+8,rect.y+5))
            self.label(screen,name,(rect.x+52,rect.y+2))
            self.label(screen,detail,(rect.x+52,rect.y+20),(186,197,206),self.small)
            rendered=self.small.render(price,True,color)
            screen.blit(rendered,(rect.right-rendered.get_width()-15,rect.y+13))
        pygame.draw.rect(screen,(44,54,63),self.back_rect,border_radius=7)
        self.label(screen,"ESC • Voltar",(74,644),GOLD)
        self.label(screen,"← → herói  |  ↑ ↓ mercadoria  |  ENTER negociar ou clique",(254,646),WHITE,self.small)
        self.label(screen,message,(658,605),GOLD,self.small)
