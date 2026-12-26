"""Comércio regional: compras e vendas independentes, com navegação paginada."""
import pygame
from constants import CHARACTERS, GOLD, WHITE, UI_BG, UI_BORDER
from inventory import TRADE_GOODS, CATALOG, article_for, equipment_icon
from item_art import item_symbol
from assets import make_portrait
from settlements import BASE_MARKET
from quests import NPC_NAMES
from hero_gear import BY_ID, owned
from expeditions import price as expedition_price

PAGE=8
MUTED=(173,180,189)
GREEN=(149,213,173)

class InventoryView:
    rows=BASE_MARKET.rows()

    def __init__(self):
        self.title=pygame.font.SysFont("georgia",30,bold=True)
        self.heading=pygame.font.SysFont("georgia",23,bold=True)
        self.body=pygame.font.SysFont("georgia",19)
        self.small=pygame.font.SysFont("georgia",16)
        self.back_rect=pygame.Rect(40,651,160,40)
        self.left_rect=pygame.Rect(42,72,34,36)
        self.right_rect=pygame.Rect(430,72,34,36)
        self.set_market(None)

    def set_market(self,site):
        self.site=site
        self.greeting=""
        self.market=site.market if site else BASE_MARKET
        self.buy_rows=tuple(k for k,_ in self.market.buys)
        self.sell_rows=tuple(k for k,_ in self.market.sells)
        self.rows=self.buy_rows+self.sell_rows
        self.layout(0)

    def refresh(self,c,hero,focus=0):
        inv=c.inventory
        self.buy_rows=tuple(k for k,_ in self.market.buys)+tuple("buyback:"+k for k in sorted(inv.sold_gear[hero]))
        gear=sorted((*inv.owned_catalog(hero),*(g.id for g in owned(inv,hero))),
                    key=lambda k:(inv.gear_sale_status(hero,k)!="Guardado",k))
        self.sell_rows=tuple(k for k,_ in self.market.sells)+tuple("gear:"+k for k in gear if inv.gear_sale_price(hero,k) is not None)
        self.rows=self.buy_rows+self.sell_rows
        focus=max(0,min(focus,len(self.rows)-1))
        self.layout(focus)
        return focus

    def layout(self,focus):
        n=len(self.buy_rows)
        self.row_rects=[pygame.Rect(0,0,0,0) for _ in self.rows]
        self.pages=[]
        for base,rows,x in ((0,self.buy_rows,48),(n,self.sell_rows,656)):
            local=focus-base if base<=focus<base+len(rows) else 0
            start=(local//PAGE)*PAGE
            self.pages.append((base,start,len(rows)))
            for i in range(start,min(start+PAGE,len(rows))):
                self.row_rects[base+i]=pygame.Rect(x,175+(i-start)*49,576,46)
        self.page_rects=[pygame.Rect(x,570,38,30) for x in (48,586,656,1194)]

    def switch_column(self,focus,step):
        n=len(self.buy_rows)
        if step<0:return min(max(0,focus-n),n-1) if focus>=n else focus
        return min(n+focus,len(self.rows)-1) if focus<n else focus

    def page(self,focus,column,step):
        base,start,count=self.pages[column]
        if not count:return focus
        return base+max(0,min(start+step*PAGE,count-1))

    def label(self,screen,text,pos,color=WHITE,font=None,width=None):
        font=font or self.body
        if width:
            original=text
            while font.size(text)[0]>width and len(text)>4:text=text[:-4]+"..."
        screen.blit(font.render(text,True,color),pos)

    def describe(self,c,hero,kind):
        inv=c.inventory
        if kind.startswith(("gear:","buyback:")):
            key=kind.split(":",1)[1]
            item=article_for(hero,key) if key in CATALOG else BY_ID[key]
            rank=inv.upgrades[hero].get(key,inv.sold_gear[hero].get(key,0))
            name=item.name+(f" +{rank}" if rank else "")
            if kind.startswith("buyback:"):
                price=inv.buyback_price(hero,key)
                return name,"Recuperar achado vendido",equipment_icon(hero,key) if key in CATALOG else "weapon",f"{price} moedas",GOLD if inv.coins>=price else MUTED
            state=inv.gear_sale_status(hero,key)
            price=inv.gear_sale_price(hero,key)
            icon=equipment_icon(hero,key) if key in CATALOG else "armor" if any(k in ("hp","defense") for k,_ in item.bonuses) and not item.profile else "weapon" if item.profile else "charm"
            return name,("Reserva • venda direta" if state=="Guardado" else "Em uso • venda retira bônus"),icon,f"+{price} moedas",GOLD if state=="Guardado" else MUTED
        if kind=="trade":
            return "Relatos de exploração",f"Na bolsa: {inv.scrolls}","scroll",f"+{self.market.price(kind)} moedas",GOLD if inv.scrolls else MUTED
        if kind.startswith("sell:"):
            key=kind[5:];item=TRADE_GOODS[key]
            return item.name,f"Na bolsa: {inv.goods[key]}",key,f"+{self.market.price(kind)} moedas",GOLD if inv.goods[key] else MUTED
        item=article_for(hero,kind)
        price=expedition_price(c,self.site,kind,self.market.price(kind))
        owned=kind in inv.owned_catalog(hero)
        equipped=kind in inv.equipment[hero]
        detail=item.detail
        if kind in inv.supplies:detail+=f" • Bolsa: {inv.supplies[kind]}"
        elif owned:detail+=" • "+("Equipado" if equipped else "Guardado")
        return item.name,detail,equipment_icon(hero,kind),"Já possui" if owned else f"{price} moedas",GREEN if owned else GOLD if inv.coins>=price else MUTED

    def draw(self,screen,campaign,hero,focus,message):
        inv=campaign.inventory
        focus=self.refresh(campaign,hero,focus)
        screen.fill((20,26,34))
        self.label(screen,self.site.name if self.site else "Entreposto de Aurenval",(40,20),GOLD,self.title)
        self.label(screen,__import__("npc_cast").name(__import__("npc_cast").street(self.site.id,self.site.merchant)) if self.site else "Comerciante de provisões",(42,55),MUTED,self.small)
        screen.blit(make_portrait(hero,45),(86,71))
        for rect,symbol in ((self.left_rect,"<"),(self.right_rect,">")):
            pygame.draw.rect(screen,(44,54,63),rect,border_radius=6)
            self.label(screen,symbol,(rect.x+10,rect.y+6),GOLD,self.heading)
        self.label(screen,CHARACTERS[hero]["name"],(142,76),GOLD,self.heading)
        self.label(screen,f"Nível {campaign.progress.level(hero)} • A/D troca herói",(142,102),MUTED,self.small)
        screen.blit(item_symbol("coin",38),(1015,28))
        self.label(screen,f"{inv.coins} moedas",(1059,35),GOLD,self.heading)
        self.label(screen,f"Curativos: {inv.supplies['bandage']}   •   Tônicos: {inv.supplies['tonic']}",(891,87),MUTED,self.small)
        for x,title,sub in ((36,"Comprar","Artigos do entreposto"),(644,"Vender","Materiais e peças guardadas")):
            pygame.draw.rect(screen,UI_BG,(x,127,600,480),border_radius=12)
            pygame.draw.rect(screen,UI_BORDER,(x,127,600,480),1,border_radius=12)
            self.label(screen,title,(x+13,136),GOLD,self.heading)
            self.label(screen,sub,(x+210,143),MUTED,self.small)
        for i,kind in enumerate(self.rows):
            rect=self.row_rects[i]
            if not rect.width:continue
            name,detail,icon,price,color=self.describe(campaign,hero,kind)
            pygame.draw.rect(screen,(49,66,69) if focus==i else (29,36,44),rect,border_radius=5)
            pygame.draw.rect(screen,GOLD if focus==i else (71,78,82),rect,1,border_radius=5)
            if kind.startswith(("gear:","buyback:")) and kind.split(":",1)[1] in BY_ID:
                from equipment_view import row_icon
                gear=BY_ID[kind.split(":",1)[1]]
                slot=next((slot for slot in ("primary","secondary") if any(k==slot+"_style" for k,_ in gear.profile)),"passive")
                sprite=row_icon(hero,(slot,gear.id,gear.name),32) if slot!="passive" else item_symbol(icon,32)
            else:sprite=item_symbol(icon,32)
            screen.blit(sprite,(rect.x+8,rect.y+7))
            price_width=self.small.size(price)[0]
            self.label(screen,name,(rect.x+48,rect.y+3),WHITE,width=rect.w-65-price_width)
            self.label(screen,detail,(rect.x+48,rect.y+24),MUTED,self.small,width=rect.w-65-price_width)
            self.label(screen,price,(rect.right-price_width-10,rect.y+13),color,self.small)
        for col,(base,start,count) in enumerate(self.pages):
            x=48+608*col
            for rect,label in zip(self.page_rects[2*col:2*col+2],("<",">")):
                pygame.draw.rect(screen,(44,54,63),rect,border_radius=5)
                self.label(screen,label,(rect.x+13,rect.y+5),GOLD,self.small)
            self.label(screen,f"{start+1 if count else 0}–{min(start+PAGE,count)} de {count}",(x+207,577),MUTED,self.small)
        self.label(screen,message or "Reservas primeiro • Venda de peça em uso retira o bônus • Confirmação obrigatória • Técnicas não são vendáveis.",(42,620),GOLD,self.small,width=1190)
        pygame.draw.rect(screen,(44,54,63),self.back_rect,border_radius=7)
        self.label(screen,"ESC • Voltar",(56,660),GOLD)
        self.label(screen,"←/→ coluna   ↑/↓ item   A/D herói   ENTER negociar   |   Clique para selecionar/negociar",(220,661),WHITE,self.small)
