"""Apresentação do mapa; regras de desbloqueio pertencem a campaign."""
from pathlib import Path
import pygame
from constants import GOLD, WHITE, UI_BORDER, STAGE_INFO, CHARACTERS
from settlements import SITES, SITE_BY_ID, visible_sites
from campaign import project


class CampaignView:
    def __init__(self):
        self.rect = pygame.Rect(22, 84, 900, 600)
        self.summary_rect = pygame.Rect(936,7,336,30)
        self.journal_rect = pygame.Rect(675,7,245,30)
        self.shop_rect = pygame.Rect(795, 39, 125, 35)
        self.party_rect = pygame.Rect(936, 39, 336, 35)
        self.inventory_rect = pygame.Rect(675,39,116,35)
        self.reveal_site=None
        self.start_rect = pygame.Rect(950, 630, 308, 44)
        self.title = pygame.font.SysFont("georgia", 30, bold=True)
        self.heading = pygame.font.SysFont("georgia", 23, bold=True)
        self.body = pygame.font.SysFont("georgia", 18)
        self.small = pygame.font.SysFont("georgia", 15)
        self.marker = pygame.font.SysFont("consolas", 17, bold=True)
        full = pygame.image.load(str(Path(__file__).resolve().parent / "art" / "oleakia.png")).convert()
        self.art = pygame.transform.smoothscale(full,self.rect.size)
        self.stage_info = {s["id"]: s for s in STAGE_INFO}

    def point(self, xy):
        return self.rect.x + xy[0], self.rect.y + xy[1]

    def hit_node(self, campaign, pos):
        for key, node in campaign.nodes.items():
            if not campaign.available(key):continue
            if pygame.Vector2(pos).distance_to(self.point(node.position)) <= 17:
                return key
        return None

    def hit_site(self,campaign,pos):
        for site in visible_sites(campaign):
            if not site.available(campaign):continue
            if any(n.stage_id==site.anchor for n in campaign.nodes.values()) and pygame.Vector2(pos).distance_to(self.point(project(site.position)))<=15:
                return site.id
        return None

    def site_markers(self,screen,campaign,selected,links=False):
        d=pygame.draw
        for site in visible_sites(campaign):
            if not site.available(campaign):continue
            anchor=next((n for n in campaign.nodes.values() if n.stage_id==site.anchor),None)
            if anchor is None:continue
            x,y=self.point(project(site.position))
            a=self.point(anchor.position)
            unlocked=site.available(campaign)
            col=(170,134,219) if site.secret else (213,171,83) if site.market else (121,190,172)
            if not unlocked:col=(131,126,114)
            if links:
                d.line(screen,(78,67,51),(x,y),a,3)
                if site.secret:
                    dx,dy=a[0]-x,a[1]-y
                    for i in range(0,10,2):
                        d.line(screen,col,(x+dx*i/10,y+dy*i/10),(x+dx*(i+1)/10,y+dy*(i+1)/10),2)
                else:d.line(screen,col,(x,y),a,1)
                continue
            if selected==site.id:d.circle(screen,(255,242,173),(x,y),18,3)
            if self.reveal_site==site.id:d.circle(screen,(255,218,119),(x,y),23,2)
            d.circle(screen,(65,46,34),(x,y),13)
            d.circle(screen,col,(x,y),11)
            if site.bonus:
                d.polygon(screen,(55,47,67),[(x,y-8),(x+7,y),(x,y+8),(x-7,y)])
            elif site.market:
                d.rect(screen,(61,48,32),(x-6,y-2,12,8),border_radius=1)
                d.polygon(screen,(61,48,32),[(x-8,y-3),(x-5,y-8),(x+5,y-8),(x+8,y-3)])
                d.line(screen,col,(x-3,y-7),(x-4,y-3),2)
                d.line(screen,col,(x+3,y-7),(x+4,y-3),2)
            else:
                d.polygon(screen,(50,65,54),[(x-8,y-1),(x,y-8),(x+8,y-1),(x+5,y-1),(x+5,y+7),(x-5,y+7),(x-5,y-1)])
                d.rect(screen,col,(x-2,y+2,4,5))

    def _text(self, screen, value, pos, font=None, color=WHITE):
        screen.blit((font or self.body).render(value, True, color), pos)

    def _wrap(self, screen, value, x, y, width=282, font=None, color=WHITE):
        font = font or self.body
        line = ""
        for word in value.split():
            trial = (line + " " + word).strip()
            if line and font.size(trial)[0] > width:
                self._text(screen, line, (x, y), font, color)
                y += font.get_linesize() + 3
                line = word
            else:
                line = trial
        if line:
            self._text(screen, line, (x, y), font, color)
            y += font.get_linesize() + 3
        return y

    def draw_nogard_detail(self, screen):
        """Recorte do atlas, com relevo fixo atrás dos marcadores descobertos."""
        d=pygame.draw
        inset=pygame.Rect(*self.point((610,230)),274,164)
        d.rect(screen,(214,194,147),inset,border_radius=10)
        # As manchas regionais não dependem de quais fases estão disponíveis.
        def poly(col, vertices):
            d.polygon(screen,col,[self.point(v) for v in vertices])
        poly((202,174,116),[(620,262),(687,261),(700,278),(694,309),(658,330),(620,319)])
        poly((145,170,138),[(699,262),(764,261),(782,284),(766,318),(721,321),(690,306)])
        poly((169,153,115),[(776,260),(870,262),(877,300),(842,326),(790,310)])
        poly((123,151,109),[(774,323),(832,316),(876,330),(876,378),(817,382),(777,365)])
        poly((194,176,136),[(629,329),(685,318),(750,319),(779,345),(769,380),(639,380)])
        for x,y in ((628,280),(674,267),(637,307),(678,316)):
            d.arc(screen,(157,113,63),pygame.Rect(*self.point((x-11,y-5)),24,16),.25,2.95,2)
        for x,y in ((716,270),(749,271),(701,309),(746,310)):
            for j in (-4,3):
                d.line(screen,(74,112,80),self.point((x+j,y+5)),self.point((x+j-1,y-6)),2)
            d.arc(screen,(91,139,141),pygame.Rect(*self.point((x-10,y+4)),20,5),0,3.14,1)
        for x,y in ((783,269),(849,277),(865,307),(781,309),(650,350)):
            poly((137,119,88),[(x-11,y+6),(x,y-8),(x+13,y+6)])
            d.line(screen,(217,200,155),self.point((x-1,y-5)),self.point((x-5,y+3)),2)
        for x,y in ((786,334),(848,333),(854,364),(796,372),(827,378)):
            d.line(screen,(83,75,49),self.point((x,y)),self.point((x,y+7)),2)
            poly((65,94,65),[(x,y-9),(x-8,y+5),(x+8,y+5)])
        d.rect(screen,(91,77,50),inset,2,border_radius=10)
        self._text(screen,"Nogard • interior (detalhe)",(inset.x+14,inset.y+9),self.small,(57,48,34))

    def draw(self, screen, campaign, site_focus=None, hero=None):
        from stage_catalog import recommended_level,readiness
        from progression import training_target
        if hero not in campaign.story.party:hero=campaign.story.party[0]
        hero_level=campaign.progress.level(hero)
        screen.fill((20, 26, 34))
        self._text(screen, "Oleakia — Crise Naval de Nogard", (24, 12), self.title, GOLD)
        self._text(screen, "Setas / WASD: navegar  •  TAB: alternar  •  ENTER: entrar  •  ESC: menu", (25, 51), self.small)
        pygame.draw.rect(screen,(44,54,63),self.summary_rect,border_radius=5)
        self._text(screen,"C: Jornada" + (" • Jornada concluída" if campaign.finished else ""), (944,14),self.small,GOLD)
        pygame.draw.rect(screen,(44,54,63),self.journal_rect,border_radius=5)
        self._text(screen,f"J: Diário • {len(campaign.journal.completed)} missões",(687,14),self.small,GOLD)
        pygame.draw.rect(screen,(58,48,33),self.shop_rect,border_radius=5)
        self._text(screen,"O: Comércio",(803,48),self.small,GOLD)
        pygame.draw.rect(screen,(44,54,63),self.inventory_rect,border_radius=6)
        self._text(screen,"I: Inventário",(682,48),self.small,GOLD)
        party = " • ".join(f"{CHARACTERS[h]['name']} {campaign.progress.level(h)}" for h in campaign.story.party)
        if len(campaign.story.party)>3:party=f"{len(campaign.story.party)} heróis • {CHARACTERS[hero]['name'].split()[0]} {hero_level}"
        pygame.draw.rect(screen, (38, 55, 58), self.party_rect, border_radius=5)
        self._text(screen, "P: Grupo — " + party, (944, 48), self.small, (149, 213, 173))
        screen.blit(self.art, self.rect)
        pygame.draw.rect(screen, UI_BORDER, self.rect, 2)
        # A ilha é pequena na escala do atlas: detalhe cartográfico com os
        # cinco pontos interiores, sem sobrepor os portos e segredos existentes.
        if any(n.stage_id>=26 and campaign.available(k) for k,n in campaign.nodes.items()):
            self.draw_nogard_detail(screen)
        for route in campaign.routes:
            if not campaign.available(route.source) or not campaign.available(route.target):continue
            points = [self.point(p) for p in (campaign.nodes[route.source].position, *route.bends, campaign.nodes[route.target].position)]
            unlocked = route.source in campaign.completed and campaign.available(route.target)
            color = (84, 132, 112) if route.target in campaign.completed and unlocked else (240, 193, 87) if unlocked else (122, 107, 93)
            if route.source=="forte_nogard" and route.target=="ravinas_nogard":
                # A ligação indica a entrada no quadro de detalhe.
                a,b=map(pygame.Vector2,points)
                for i in range(0,16,2):
                    pygame.draw.line(screen,color,a.lerp(b,i/16),a.lerp(b,(i+1)/16),2)
                continue
            pygame.draw.lines(screen, (65, 52, 43), False, points, 7 if unlocked else 4)
            pygame.draw.lines(screen, color, False, points, 4 if unlocked else 2)
        self.site_markers(screen,campaign,site_focus,links=True)
        from discoveries import SECRETS
        for key, node in campaign.nodes.items():
            if not campaign.available(key):continue
            x, y = self.point(node.position)
            status = campaign.status(key)
            col = {"locked": (115, 110, 103), "open": (238, 190, 83), "complete": (82, 155, 123)}[status]
            if key == campaign.focus and site_focus is None:
                pygame.draw.circle(screen, (255, 242, 173), (x, y), 20, 3)
            pygame.draw.circle(screen, (65, 46, 34), (x, y), 15)
            if node.fortress:
                pygame.draw.rect(screen, (65, 46, 34), (x-12, y-15, 24, 12))
                for dx in (-9, 0, 9):
                    pygame.draw.rect(screen, col, (x+dx-3, y-17, 6, 8))
            pygame.draw.circle(screen, col, (x, y), 12)
            ink=(43,43,37)
            # Estandarte de exploração, cor indica progresso; fortalezas têm muralha.
            if node.fortress:
                pygame.draw.rect(screen,ink,(x-7,y-3,14,9))
                for j in (-6,0,6):pygame.draw.rect(screen,ink,(x+j-2,y-7,4,5))
                pygame.draw.rect(screen,col,(x-2,y+1,4,5))
            else:
                pygame.draw.line(screen,ink,(x-5,y-7),(x-5,y+8),2)
                pygame.draw.polygon(screen,ink,[(x-4,y-7),(x+8,y-7),(x+4,y-2),(x+8,y+2),(x-4,y+2)])
            if status!="locked" and any(s.site and s.stage==node.stage_id and s.known(campaign) and not s.explored(campaign) for s in SECRETS):
                pygame.draw.circle(screen,(53,42,32),(x+14,y-14),7)
                pygame.draw.circle(screen,(255,211,111),(x+14,y-14),5)
        self.site_markers(screen,campaign,site_focus)
        focus=campaign.nodes[campaign.focus]
        if site_focus is None and campaign.available(focus.id):
            fx,fy=self.point(focus.position)
            label=self.small.render(focus.short_name,True,(50,39,28))
            lr=label.get_rect(midbottom=(fx,fy-22));lr.clamp_ip(self.rect.inflate(-15,-15))
            pygame.draw.rect(screen,(235,215,171),lr.inflate(14,8),border_radius=5)
            screen.blit(label,lr)
        # Ícones e cores indicam o tipo e progresso; nomes no painel.
        legend = self.small.render("Oleakia • 786   |   Bandeira: fase   •   Torre: fortaleza   •   Vila: azul   •   Segredo: violeta",True,(56,44,32))
        pygame.draw.rect(screen,(232,211,168),(34,648,legend.get_width()+16,27),border_radius=5)
        screen.blit(legend,(42,653))
        panel = pygame.Rect(936, 84, 336, 600)
        pygame.draw.rect(screen, (28, 35, 44), panel, border_radius=10)
        pygame.draw.rect(screen, UI_BORDER, panel, 1, border_radius=10)
        x = 952
        self._text(screen, f"Exploradas: {len(campaign.completed)}/{len(campaign.nodes)}", (x, 99), self.small, GOLD)
        self._text(screen, f"Pontuação: {campaign.total_score}", (x, 121), self.small)
        if campaign.testing_all_places or campaign.story.testing_all_heroes:
            self._text(screen,"Modo de teste",(1131,99),self.small,(241,167,102))
        pygame.draw.line(screen, UI_BORDER, (x, 150), (1256, 150))
        if site_focus in SITE_BY_ID:
            site=SITE_BY_ID[site_focus]
            available=site.available(campaign)
            y=self._wrap(screen,site.name,x,164,304,self.heading,GOLD)
            if self.reveal_site==site.id:
                y=self._wrap(screen,"NOVA LOCALIDADE DESCOBERTA!",x,y+4,304,self.small,GOLD)
            y=self._wrap(screen,"Expedição secreta • desafio opcional" if site.bonus else "Entreposto comercial" if site.market else "Vilarejo • local seguro",x,y+6,304,self.small,(186,204,216))
            y=self._wrap(screen,"Disponível • revisitar" if available and site.visited(campaign) else "Disponível" if available else f"Bloqueado • conclua a fase {site.anchor}",x,y+10,304,self.body,GOLD if available else (193,184,168))
            y=self._wrap(screen,("Local secreto liberado para teste. " if site.secret and campaign.testing_all_places and not campaign.inventory.claimed(site.anchor,f"site:{site.id}:discover") else "Local secreto descoberto. " if site.secret else "")+site.description,x,y+10,304)
            if not available:
                self._wrap(screen,f"Avance até desbloquear a fase {site.anchor}.",x,y+12,304,self.small,GOLD)
            elif site.bonus:
                from expeditions import BY_ID
                e=BY_ID[site.id]
                y=self._wrap(screen,f"Recomendado: Nv. {recommended_level(e.anchor)} • {CHARACTERS[hero]['name']} Nv. {hero_level}",x,y+8,304,self.small,GOLD)
                self._wrap(screen,"Concluída • pode revisitar" if e.completed(campaign) else "Explore e recupere o registro. Não altera a campanha principal.",x,y+12,304,self.small,GOLD)
            elif site.market:
                self._wrap(screen,"Caminhe até o comerciante para negociar. O é o atalho de comércio.",x,y+12,304,self.small)
            else:
                self._wrap(screen,"Caminhe e converse com os moradores. Sem combate ou pontos de fase.",x,y+12,304,self.small)
            pygame.draw.rect(screen,(156,111,43) if available else (90,76,43),self.start_rect,border_radius=6)
            btn=self.body.render(("Iniciar expedição" if site.bonus else "Entrar no local") if available else "Bloqueado",True,WHITE)
            screen.blit(btn,btn.get_rect(center=self.start_rect.center))
            return
        node = campaign.nodes[campaign.focus]
        status = campaign.status(node.id)
        stage = self.stage_info.get(node.stage_id, {})
        y = self._wrap(screen, f"{node.stage_id}. {stage.get('name', node.short_name)}", x, 164, 304, self.heading, GOLD)
        y = self._wrap(screen, node.region + (" • Fortaleza" if node.fortress else ""), x, y+6, 304, self.small, (186, 204, 216))
        y = self._wrap(screen, {"open":"Disponível", "complete":"Concluída • revisitar", "locked":"Bloqueada"}[status], x, y+8, 304, self.body, (137,205,170) if status=="complete" else GOLD if status=="open" else (193,184,168))
        if status!="locked":
            rec=recommended_level(node.stage_id)
            y=self._wrap(screen,f"Recomendado: Nv. {rec} | {CHARACTERS[hero]['name']} Nv. {hero_level}",x,y+8,304,self.small,GOLD)
            y=self._wrap(screen,readiness(node.stage_id,hero_level),x,y+2,304,self.small,(237,164,107) if hero_level<rec else (149,213,173))
        y = self._wrap(screen, node.description, x, y+8, 304)
        if status == "locked":
            required = [campaign.nodes[k].short_name for k in campaign.incoming[node.id]]
            join = " e " if node.requires_all else " ou "
            y = self._wrap(screen, "Conclua: " + join.join(required), x, y+10, 304, self.small, GOLD)
        elif status == "complete":
            y = self._wrap(screen, f"Recorde: {campaign.records[node.id]} pontos", x, y+10, 304, self.small)
            if campaign.progress.training_available(hero,node.stage_id):
                y=self._wrap(screen,f"Treino de regresso: início, {training_target(node.stage_id)} inimigos e conclusão.",x,y+5,304,self.small,GOLD)
        if campaign.outgoing[node.id]:
            exits = [campaign.nodes[k].short_name for k in campaign.outgoing[node.id] if campaign.available(k)]
            if exits:y = self._wrap(screen, "Destinos: " + " / ".join(exits), x, y+8, 304, self.small)
        if status!="locked" and any(s.stage==node.stage_id and s.known(campaign) and not s.explored(campaign) for s in SECRETS):
            y=self._wrap(screen,"Passagem opcional • consulte J / TAB",x,y+8,304,self.small,GOLD)
        if campaign.finished:
            self._wrap(screen, "Campanha concluída! Explore as rotas restantes.", x, min(max(y+12, 495),510), 304, self.small, GOLD)
        for index, (label,col) in enumerate((("Disponível",(238,190,83)),("Concluída",(82,155,123)))):
            xx = x + index*103
            pygame.draw.circle(screen,col,(xx+5,607),5)
            self._text(screen,label,(xx+13,598),self.small)
        pygame.draw.rect(screen, (90, 76, 43) if status=="locked" else (156, 111, 43), self.start_rect, border_radius=6)
        btn = self.body.render("Bloqueada" if status=="locked" else "Revisitar fase" if status=="complete" else "Entrar na fase", True, WHITE)
        screen.blit(btn,btn.get_rect(center=self.start_rect.center))
