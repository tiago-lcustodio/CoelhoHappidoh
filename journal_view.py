"""Diário de missões e registros; navegação de leitura, sem alterar estado."""
import pygame
from functools import lru_cache
from constants import GOLD, WHITE, UI_BG, UI_BORDER
from quests import QUESTS, NPC_NAMES
import npc_cast
from npc_art import npc_sprite


class JournalView:
    def __init__(self):
        self.title=pygame.font.SysFont("georgia",32,bold=True)
        self.head=pygame.font.SysFont("georgia",23,bold=True)
        self.body=pygame.font.SysFont("georgia",18)
        self.small=pygame.font.SysFont("georgia",16)
        self.rows=[pygame.Rect(44,130+i*92,440,80) for i in range(5)]
        self.back=pygame.Rect(44,636,178,44)
        self.tab=pygame.Rect(966,636,270,44)

    def known_stages(self,c,page=0):
        if page==0:return sorted(c.journal.accepted)
        if page==4:return sorted({s for s in QUESTS if c.inventory.has_chart(s)} | {s for s,e in c.inventory._claimed if (e.startswith("chest:") or e.startswith("site:")) and e.rsplit(":",1)[-1] in ("lore","map","artifact","chart")} | {s for s in QUESTS if c.journal.records(s)})
        return sorted({s for s,e in c.inventory._claimed if e.startswith("cavern:")})
    def visible_stages(self,selected,c=None):
        stages=self.known_stages(c) if c is not None else list(QUESTS)
        if not stages:return []
        if selected not in stages:selected=stages[0]
        start=stages.index(selected)//5*5
        return stages[start:start+5]

    def text(self,screen,value,x,y,font=None,color=WHITE):
        screen.blit((font or self.body).render(value,True,color),(x,y))

    def wrap(self,screen,value,x,y,width,font=None,color=WHITE):
        font=font or self.body
        line=""
        for word in value.split():
            trial=(line+" "+word).strip()
            if line and font.size(trial)[0]>width:
                self.text(screen,line,x,y,font,color);y+=font.get_linesize()+4;line=word
            else:line=trial
        if line:self.text(screen,line,x,y,font,color);y+=font.get_linesize()+4
        return y

    def draw_tab(self,screen,discoveries):
        pygame.draw.rect(screen,(48,58,66),self.tab,border_radius=6)
        self.text(screen,"TAB • "+("Descobertas","Jornadas pessoais","Missões comunitárias","Mapas e pergaminhos","Subsolo","Expedições","Missões e registros")[int(discoveries)],self.tab.x+12,self.tab.y+12,self.small,GOLD)

    def draw_discoveries(self,screen,c):
        from discoveries import SECRETS, clear_count
        screen.fill((20,26,34))
        self.text(screen,"Descobertas de Oleakia",44,24,self.title,GOLD)
        self.text(screen,"Pistas de retorno e trilhas opcionais • nenhuma é necessária para concluir a campanha.",44,72,self.small)
        for col,entries in enumerate(([s for s in SECRETS if s.site and s.known(c)],[s for s in SECRETS if s.hero and s.explored(c)])):
            x=44+col*610
            self.text(screen,"Segredos narrativos" if not col else "Trilhas dos heróis",x,110,self.head,GOLD)
            for i,s in enumerate(entries):
                y=150+i*64
                if not s.known(c) or not c.available(c.node_for_stage(s.stage)):
                    status=("Chave encontrada • converse no vilarejo da região"
                            if s.source and not s.record and c.inventory.claimed(s.source,s.key_event)
                            else "—  Ainda desconhecido")
                    self.text(screen,status,x,y,self.small,(145,155,157));continue
                self.text(screen,f"Fase {s.stage} • {s.title}",x,y,self.body,GOLD)
                if s.explored(c):status="Explorado"
                elif s.hero:status=s.hint(c)
                elif not s.requirement(c):status=s.hint(c)
                else:status="Entrada revelada • procure a marca na fase"
                self.text(screen,status,x,y+25,self.small,(145,207,165) if s.explored(c) else WHITE)
        self.text(screen,"Domínio individual • 3 / 6 / 10 fases distintas dão moedas",44,430,self.small,GOLD)
        for i,h in enumerate(c.story.party):
            self.text(screen,f"{h.capitalize()}: {clear_count(c,h)} fases",44,462+i*26,self.body)
        self.text(screen,"Grupo: 1 / 3 fases distintas por cada herói também dão moedas.",44,550,self.small)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.draw_tab(screen,True)

    def draw_personal(self,screen,c):
        from personal_quests import QUESTS_PERSONAL
        from settlements import SITE_BY_ID
        from inventory import article_for
        from constants import CHARACTERS
        screen.fill((20,26,34))
        self.text(screen,"Jornadas pessoais",44,24,self.title,GOLD)
        self.text(screen,"Converse com o contato usando o herói indicado; visite a câmara e retorne com o objeto.",44,72,self.small)
        status_names={"locked":"Bloqueada","open":"A encontrar","active":"Em andamento","ready":"Retornar ao contato","complete":"Concluída"}
        rows=[q for q in QUESTS_PERSONAL if q.status(c) in ("active","ready","complete")]
        if not rows:self.text(screen,"Nenhuma jornada pessoal recebida.",44,125)
        for i,q in enumerate(rows):
            x=44+(i%2)*610;y=122+(i//2)*161
            r=pygame.Rect(x,y,582,152)
            pygame.draw.rect(screen,UI_BG,r,border_radius=9)
            pygame.draw.rect(screen,UI_BORDER,r,1,border_radius=9)
            status=q.status(c)
            self.text(screen,f"{CHARACTERS[q.hero]['name']} • {q.title}",x+12,y+9,self.head,GOLD)
            self.text(screen,status_names[status],x+12,y+38,self.small,(145,207,165) if status in ("ready","complete") else WHITE)
            self.text(screen,f"{npc_cast.name(npc_cast.street(q.site,q.npc))} • {SITE_BY_ID[q.site].name}",x+12,y+62,self.small)
            self.text(screen,f"Fase {q.stage} • {q.token}",x+12,y+85,self.small)
            reward=article_for(q.hero,q.gear)
            self.text(screen,f"{reward.name} • {q.coins} moedas • {q.xp} XP",x+12,y+110,self.small,GOLD)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.draw_tab(screen,2)

    def draw_expeditions(self,screen,c):
        from expeditions import EXPEDITIONS
        from settlements import SITE_BY_ID
        screen.fill((20,26,34))
        self.text(screen,"Expedições secretas",44,24,self.title,GOLD)
        y=92
        for e in EXPEDITIONS:
            if not e.discovered(c):continue
            self.text(screen,e.name+" • "+("Concluída" if e.completed(c) else "Disponível no mapa"),44,y,self.head,GOLD)
            status={"community":"Pacto comunitário • 15% em "+SITE_BY_ID[e.market].name,"personal":"Registro preservado pelo grupo",None:"Retorne ao contato após concluir"}[e.decision(c)]
            self.text(screen,SITE_BY_ID[e.source].name+" • "+status,44,y+28,self.small)
            y=self.wrap(screen,e.lore if e.completed(c) else e.brief,44,y+51,1160,self.small)+12
        if y==92:self.text(screen,"Nenhuma expedição descoberta.",44,120)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD);self.draw_tab(screen,6)

    def reset(self,stage=1):
        self.category=0;self.stage_filter=0;self.status_filter=0;self.hero_filter=0;self.index=0
        self.page="records";self.map_index=0;self.codex_category=0;self.codex_index=0;self.codex_cache=None;self.dropdown=None;self.detail_scroll=0;self.detail_id=None;self.detail_max=0
        self.rows=[pygame.Rect(32,222+i*76,462,68) for i in range(5)]
        self.back=pygame.Rect(32,646,164,44)
        self.tabs={"records":pygame.Rect(718,24,154,42),"maps":pygame.Rect(882,24,150,42),"codex":pygame.Rect(1042,24,200,42)}
        self.filters={"stage":pygame.Rect(32,147,350,40),"status":pygame.Rect(396,147,270,40),"hero":pygame.Rect(680,147,278,40)}
        self.clear=pygame.Rect(972,147,270,40)
        self.pin=pygame.Rect(530,550,350,40)
        self.prev_map=pygame.Rect(218,646,168,44);self.next_map=pygame.Rect(1074,646,168,44)
        self.prev_rows=pygame.Rect(218,646,128,44);self.next_rows=pygame.Rect(356,646,138,44)

    def _ensure(self):
        if not hasattr(self,"page"):self.reset()

    def category_buttons(self):
        from journal_entries import CATEGORIES
        return [(i,pygame.Rect(32+n*174,86,166,39)) for n,i in enumerate(i for i in range(len(CATEGORIES)) if CATEGORIES[i]!="Mapas")]

    def filter_values(self,c,name,rows=None):
        from journal_entries import entries
        from constants import CHARACTERS
        if name=="stage":return [(0,"Todas as fases")]+[(s,f"Fase {s}") for s in sorted({r.stage for r in (entries(c) if rows is None else rows) if r.category!="Mapas" and r.stage>0})]+[(-1,"Campanha")]
        if name=="status":return [("","Todos os estados"),("active","Em andamento"),("ready","Retornar"),("complete","Concluída"),("known","Encontrado")]
        return [("","Todos os heróis")]+[(h,CHARACTERS[h]["name"]) for h in c.story.party]

    def _filter_index(self,name):
        return getattr(self,name+"_filter")

    def _set_filter(self,name,i):
        setattr(self,name+"_filter",i);self.index=0;self.dropdown=None

    def filtered(self,c,rows=None):
        from journal_entries import entries,CATEGORIES
        self._ensure()
        rows=entries(c) if rows is None else rows
        values={n:self.filter_values(c,n,rows) for n in self.filters}
        stage,status,hero=[values[n][self._filter_index(n)%len(values[n])][0] for n in ("stage","status","hero")]
        return [r for r in rows if r.category!="Mapas" and (not self.category or r.category==CATEGORIES[self.category]) and
                    (not stage or (stage==-1 and r.kind=="campaign") or r.stage==stage) and (not hero or r.hero==hero) and (not status or r.status==status)]

    def maps(self,c):
        from journal_entries import entries
        return [r for r in entries(c) if r.category=="Mapas"]

    def _set_page(self,page):
        self.page=page;self.dropdown=None

    def _pin(self,c):
        rows=self.filtered(c)
        if rows:
            r=rows[self.index%len(rows)]
            if r.pinnable:
                selected=getattr(c,"tracked_entry",None)==r.identity or (r.kind=="local" and getattr(c,"tracked_stage",None)==r.stage and not getattr(c,"tracked_entry",None))
                c.tracked_entry=None if selected else r.identity
                c.tracked_stage=r.stage if not selected and r.kind=="local" else None

    def handle_key(self,key,c):
        self._ensure()
        if key==pygame.K_b:
            self._set_page("records" if self.page=="codex" else "codex");return
        if key==pygame.K_g:
            self._set_page("maps" if self.page=="records" else "records");return
        if self.page=="codex":
            from compendium import CATEGORIES
            if key in (pygame.K_LEFT,pygame.K_a,pygame.K_RIGHT,pygame.K_d):
                self.codex_category=(self.codex_category+(-1 if key in (pygame.K_LEFT,pygame.K_a) else 1))%len(CATEGORIES);self.codex_index=0
            elif pygame.K_1<=key<=pygame.K_7:self.codex_category=key-pygame.K_1;self.codex_index=0
            elif key in (pygame.K_PAGEUP,pygame.K_PAGEDOWN):self.scroll_detail(-100 if key==pygame.K_PAGEUP else 100)
            elif key in (pygame.K_UP,pygame.K_w,pygame.K_DOWN,pygame.K_s):
                self.codex_index=(self.codex_index+(-1 if key in (pygame.K_UP,pygame.K_w) else 1))%max(1,len(self.codex_rows(c)))
            return
        if self.page=="maps":
            if key in (pygame.K_LEFT,pygame.K_a,pygame.K_RIGHT,pygame.K_d):
                self.map_index=(self.map_index+(-1 if key in (pygame.K_LEFT,pygame.K_a) else 1))%max(1,len(self.maps(c)))
            return
        if self.dropdown:
            name=self.dropdown;values=self.filter_values(c,name)
            if key in (pygame.K_UP,pygame.K_w,pygame.K_LEFT,pygame.K_a):self._set_filter(name,(self._filter_index(name)-1)%len(values));self.dropdown=name
            elif key in (pygame.K_DOWN,pygame.K_s,pygame.K_RIGHT,pygame.K_d):self._set_filter(name,(self._filter_index(name)+1)%len(values));self.dropdown=name
            elif key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_ESCAPE):self.dropdown=None
            return
        if pygame.K_1<=key<=pygame.K_7:
            self.category=self.category_buttons()[key-pygame.K_1][0];self.index=0
        elif key in (pygame.K_LEFT,pygame.K_a,pygame.K_RIGHT,pygame.K_d):
            self._set_filter("stage",(self.stage_filter+(-1 if key in (pygame.K_LEFT,pygame.K_a) else 1))%len(self.filter_values(c,"stage")))
        elif key in (pygame.K_f,pygame.K_h):
            name="status" if key==pygame.K_f else "hero"
            self._set_filter(name,(self._filter_index(name)+1)%len(self.filter_values(c,name)))
        elif key in (pygame.K_UP,pygame.K_w,pygame.K_DOWN,pygame.K_s):
            rows=self.filtered(c)
            if rows:self.index=(self.index+(-1 if key in (pygame.K_UP,pygame.K_w) else 1))%len(rows)
        elif key in (pygame.K_PAGEUP,pygame.K_PAGEDOWN):self.scroll_detail(-120 if key==pygame.K_PAGEUP else 120)
        elif key==pygame.K_RETURN:self._pin(c)

    def scroll_detail(self,delta):
        self.detail_scroll=max(0,min(getattr(self,"detail_max",0),getattr(self,"detail_scroll",0)+delta))

    def dropdown_rects(self,c,name):
        values=self.filter_values(c,name)
        cols=5 if name=="stage" else len(values)
        width=230 if name=="stage" else min(230,1180//cols)
        return [(i,pygame.Rect(50+(i%cols)*width,214+(i//cols)*43,width-8,38)) for i in range(len(values))]

    def handle_click(self,pos,c):
        self._ensure()
        if self.dropdown:
            name=self.dropdown
            for i,rect in self.dropdown_rects(c,name):
                if rect.collidepoint(pos):self._set_filter(name,i);return
            self.dropdown=None
        for page,rect in self.tabs.items():
            if rect.collidepoint(pos):self._set_page(page);return
        if self.page=="codex":
            for i,r in self.codex_buttons():
                if r.collidepoint(pos):self.codex_category=i;self.codex_index=0;return
            rows=self.codex_rows(c)
            if self.prev_rows.collidepoint(pos):self.codex_index=max(0,self.codex_index-5);return
            if self.next_rows.collidepoint(pos):self.codex_index=min(max(0,len(rows)-1),self.codex_index+5);return
            for i,r in enumerate(self.rows):
                idx=self.codex_index//5*5+i
                if r.collidepoint(pos) and idx<len(rows):self.codex_index=idx;return
            return
        if self.page=="maps":
            if self.prev_map.collidepoint(pos):self.handle_key(pygame.K_LEFT,c)
            elif self.next_map.collidepoint(pos):self.handle_key(pygame.K_RIGHT,c)
            return
        for i,rect in self.category_buttons():
            if rect.collidepoint(pos):self.category=i;self.index=0;return
        for name,rect in self.filters.items():
            if rect.collidepoint(pos):self.dropdown=name;return
        if self.clear.collidepoint(pos):self.category=self.stage_filter=self.status_filter=self.hero_filter=self.index=0;return
        rows=self.filtered(c)
        if self.pin.collidepoint(pos):self._pin(c);return
        if self.prev_rows.collidepoint(pos):self.index=max(0,self.index-5);return
        if self.next_rows.collidepoint(pos):self.index=min(max(0,len(rows)-1),self.index+5);return
        for i,rect in enumerate(self.rows):
            if rect.collidepoint(pos):
                idx=self.index//5*5+i
                if idx<len(rows):self.index=idx
                return

    def _button(self,screen,rect,label,selected=False):
        pygame.draw.rect(screen,(52,67,72) if selected else (37,43,52),rect,border_radius=6)
        pygame.draw.rect(screen,GOLD if selected else UI_BORDER,rect,1,border_radius=6)
        img=self.small.render(label,True,GOLD if selected else WHITE)
        screen.blit(img,img.get_rect(center=rect.center))

    def _map_page(self,screen,c):
        from stage_catalog import STAGE_BY_ID
        rows=self.maps(c)
        self.text(screen,"Mapas recuperados",44,93,self.head,GOLD)
        if not rows:
            self.text(screen,"Nenhum mapa encontrado. Explore os baús e caminhos elevados.",44,155,self.body)
        else:
            self.map_index%=len(rows);r=rows[self.map_index]
            self.text(screen,f"Fase {r.stage} • {STAGE_BY_ID[r.stage].name}   ({self.map_index+1}/{len(rows)})",44,126,self.body)
            self.text(screen,r.title,44,151,self.small,GOLD)
            panel=pygame.Rect(36,178,1208,432)
            pygame.draw.rect(screen,UI_BG,panel,border_radius=8);pygame.draw.rect(screen,UI_BORDER,panel,1,border_radius=8)
            rects,doors,boxes,width=map_geometry(r.stage,c.seed_for_stage(r.stage),r.stage in c.legacy_stages,r.source,r.stage in c.classic_stages)
            focus=map_focus(r.stage,c.seed_for_stage(r.stage),r.stage in c.legacy_stages,r.source,r.stage in c.classic_stages)
            left,right=0,width
            if focus:
                span=min(width,1800)
                left=max(0,min(width-span,focus[0]-span//2));right=left+span
            visible=[v for v in rects if v[0]+v[2]>left and v[0]<right] or rects
            lo=min(v[1] for v in visible);hi=max(v[1] for v in visible)
            sx=(panel.w-60)/max(right-left,1);sy=min(.36,(panel.h-90)/max(1,hi-lo+100))
            coords=lambda x,y:(panel.x+30+round((x-left)*sx),panel.y+27+round((y-lo)*sy))
            for x,y,w,h in visible:
                a,b=max(x,left),min(x+w,right)
                pygame.draw.rect(screen,(128,174,133),(*coords(a,y),max(1,round((b-a)*sx)),4))
            for x,y in doors:
                if left<=x<=right:pygame.draw.circle(screen,(85,180,204),coords(x,y),4)
            for x,y in boxes:
                if left<=x<=right:pygame.draw.circle(screen,GOLD,coords(x,y),4)
            if focus:
                pygame.draw.circle(screen,(238,218,145),coords(*focus),10,2)
                self.text(screen,"Círculo: local referido pelo mapa",740,582,self.small,GOLD)
            self.text(screen,"Verde: terreno   Azul: passagem   Dourado: baú",56,582,self.small)
        self._button(screen,self.back,"ESC/J • Voltar")
        self._button(screen,self.prev_map,"< Anterior")
        self._button(screen,self.next_map,"Próximo >")
        self.text(screen,"A/D ou setas: mudar mapa   G: voltar ao diário   ESC/J: fechar",410,659,self.small)

    def codex_buttons(self):
        return [(i,pygame.Rect(32+i*174,86,166,39)) for i in range(7)]

    def codex_rows(self,c):
        from compendium import articles,CATEGORIES
        signature=(id(c),len(c.inventory._claimed),tuple(c.story.party),len(c.completed),len(c.journal.accepted))
        if not getattr(self,"codex_cache",None) or self.codex_cache[0]!=signature:
            self.codex_cache=(signature,articles(c))
        return [a for a in self.codex_cache[1] if not self.codex_category or a.category==CATEGORIES[self.codex_category]]

    def draw_codex(self,screen,c):
        from compendium import CATEGORIES
        from portrait_view import bust
        for i,r in self.codex_buttons():self._button(screen,r,CATEGORIES[i],i==self.codex_category)
        rows=self.codex_rows(c)
        self.text(screen,f"{len(rows)} verbetes descobertos • A/D: categoria • W/S: navegar",32,152,self.small,GOLD)
        if rows:
            self.codex_index%=len(rows);start=self.codex_index//5*5
            for i,a in enumerate(rows[start:start+5]):
                r=self.rows[i];active=start+i==self.codex_index
                pygame.draw.rect(screen,(43,53,62) if active else UI_BG,r,border_radius=7)
                pygame.draw.rect(screen,GOLD if active else UI_BORDER,r,1,border_radius=7)
                self.text(screen,a.category,r.x+10,r.y+6,self.small,GOLD)
                title=a.title
                while self.body.size(title)[0]>r.w-20 and len(title)>4:title=title[:-4]+"…"
                self.text(screen,title,r.x+10,r.y+30,self.body)
            a=rows[self.codex_index]
            panel=pygame.Rect(510,182,732,426)
            pygame.draw.rect(screen,UI_BG,panel,border_radius=9);pygame.draw.rect(screen,UI_BORDER,panel,1,border_radius=9)
            self.text(screen,a.category,530,200,self.small,GOLD)
            y=self.wrap(screen,a.title,530,225,688,self.head,GOLD)
            if self.detail_id!=("codex",a.title):self.detail_id=("codex",a.title);self.detail_scroll=0
            clip=screen.get_clip();screen.set_clip(pygame.Rect(525,y+12,700,600-y-12))
            if a.portrait:
                img=bust(a.portrait,(160,194))
                if img:screen.blit(img,(1054,y+10))
                end=self.wrap(screen,a.body,530,y+20-self.detail_scroll,500 if img else 680,self.body)
            else:end=self.wrap(screen,a.body,530,y+20-self.detail_scroll,680,self.body)
            self.detail_max=max(0,end+self.detail_scroll-595);screen.set_clip(clip)
        else:self.text(screen,"Nenhum verbete desta categoria descoberto.",44,222,self.body)
        self._button(screen,self.back,"ESC/J • Voltar")
        self._button(screen,self.prev_rows,"< Página");self._button(screen,self.next_rows,"Página >")

    def draw(self,screen,campaign,selected=1,discoveries=False):
        from journal_entries import CATEGORIES,STATUS,entries
        from stage_catalog import STAGE_BY_ID
        from constants import CHARACTERS
        self._ensure();c=campaign;screen.fill((20,26,34))
        self.text(screen,"Compêndio de Virtude" if self.page=="codex" else "Diário • Missões e descobertas",32,25,self.title,GOLD)
        for page,rect in self.tabs.items():self._button(screen,rect,{"records":"Registros","maps":"Mapas [G]","codex":"Compêndio [B]"}[page],self.page==page)
        if self.page=="codex":self.draw_codex(screen,c);return
        if self.page=="maps":self._map_page(screen,c);return
        colors={"active":(237,192,105),"ready":(139,197,231),"complete":(145,207,165),"known":(186,189,201)}
        all_rows=entries(c)
        for i,rect in self.category_buttons():self._button(screen,rect,CATEGORIES[i],i==self.category)
        for name,rect in self.filters.items():
            values=self.filter_values(c,name,all_rows);label=values[self._filter_index(name)%len(values)][1]
            self._button(screen,rect,label+"  v",self._filter_index(name)!=0)
        self._button(screen,self.clear,"Limpar filtros")
        rows=self.filtered(c,all_rows)
        self.text(screen,f"{len(rows)} registros | 1-7: tipo • A/D: fase • F: estado • H: herói",32,196,self.small,GOLD)
        if rows:
            self.index%=len(rows);start=self.index//5*5
            for i,r in enumerate(rows[start:start+5]):
                box=self.rows[i];active=start+i==self.index
                pygame.draw.rect(screen,(43,53,62) if active else UI_BG,box,border_radius=7)
                pygame.draw.rect(screen,GOLD if active else UI_BORDER,box,1,border_radius=7)
                pygame.draw.rect(screen,colors[r.status],(box.x+1,box.y+7,4,box.h-14),border_radius=2)
                self.text(screen,("Campanha | Principal" if r.kind=="campaign" else f"Fase {r.stage} | {r.category}"),box.x+13,box.y+6,self.small,GOLD)
                title=r.title
                while self.body.size(title)[0]>box.w-28:title=title[:-4]+"..."
                self.text(screen,title,box.x+13,box.y+25,self.body)
                self.text(screen,STATUS[r.status],box.x+13,box.y+46,self.small,colors[r.status])
            r=rows[self.index];panel=pygame.Rect(510,222,732,386)
            pygame.draw.rect(screen,UI_BG,panel,border_radius=8);pygame.draw.rect(screen,UI_BORDER,panel,1,border_radius=8)
            y=self.wrap(screen,r.title,530,239,688,self.head,GOLD)
            y=self.wrap(screen,("Campanha inteira | Principal" if r.kind=="campaign" else f"Fase {r.stage} | {STAGE_BY_ID[r.stage].name} | {r.category}"),530,y+5,688,self.small)
            y=self.wrap(screen,STATUS[r.status],530,y+3,688,self.body,colors[r.status])
            if r.hero:y=self.wrap(screen,CHARACTERS[r.hero]["name"],530,y+4,688,self.small,GOLD)
            if self.detail_id!=r.identity:self.detail_id=r.identity;self.detail_scroll=0
            top=y;bottom=545 if r.pinnable else 586
            oldclip=screen.get_clip();screen.set_clip(pygame.Rect(528,top,692,max(0,bottom-top)))
            y-=self.detail_scroll
            for line in r.body.splitlines():y=self.wrap(screen,line,530,y+7,688,self.body)+2
            screen.set_clip(oldclip)
            self.detail_max=max(0,y+self.detail_scroll-bottom)
            if self.detail_max:
                self.text(screen,"PgUp/PgDn ou roda para ler",900,590,self.small,GOLD)
            if r.pinnable:
                pinned=getattr(c,"tracked_entry",None)==r.identity or (r.kind=="local" and getattr(c,"tracked_stage",None)==r.stage and not getattr(c,"tracked_entry",None))
                self._button(screen,self.pin,"Desafixar missão" if pinned else "Fixar missão [ENTER]",pinned)
        else:self.text(screen,"Nenhum registro corresponde aos filtros.",44,248,self.body)
        self._button(screen,self.back,"ESC/J • Voltar")
        self._button(screen,self.prev_rows,"< Página")
        self._button(screen,self.next_rows,"Página >")
        self.text(screen,"W/S: navegar | Clique nos filtros ou nos registros",526,659,self.small)
        if self.dropdown:
            name=self.dropdown;rects=self.dropdown_rects(c,name);values=self.filter_values(c,name)
            panel=pygame.Rect(32,195,1210,max(r.bottom for _,r in rects)-195+12)
            pygame.draw.rect(screen,(26,32,40),panel,border_radius=8);pygame.draw.rect(screen,GOLD,panel,1,border_radius=8)
            for i,rect in rects:self._button(screen,rect,values[i][1],i==self._filter_index(name)%len(values))

    def draw_legacy(self,screen,campaign,selected,discoveries=False):
        if discoveries==6:
            self.draw_expeditions(screen,campaign)
            return
        if discoveries in (0,4,5):
            known=self.known_stages(campaign,int(discoveries))
            if selected not in known:selected=known[0] if known else None
            if selected is None and discoveries:
                screen.fill((20,26,34))
                self.text(screen,"Mapas e pergaminhos" if discoveries==4 else "Diário subterrâneo",44,24,self.title,GOLD)
                self.text(screen,"Nenhuma descoberta registrada.",44,120)
                pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
                self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
                self.draw_tab(screen,discoveries)
                return
        if discoveries==5:
            self.draw_caverns(screen,campaign,selected)
            return
        if discoveries==3:
            self.draw_community(screen,campaign)
            return
        if discoveries==4:
            self.draw_notes(screen,campaign,selected)
            return
        if discoveries==2:
            self.draw_personal(screen,campaign)
            return
        if discoveries:
            self.draw_discoveries(screen,campaign)
            return
        j=campaign.journal
        screen.fill((20,26,34))
        self.text(screen,"Missão principal • A Crise Naval de Nogard",44,24,self.title,GOLD)
        target=campaign.nodes[campaign.focus]
        from quests import main_objective
        self.text(screen,("Campanha concluída" if campaign.finished else main_objective(target.stage_id)),44,65,self.body)
        self.text(screen,f"Secundárias locais concluídas: {len(j.completed)}/{len(j.accepted)}",44,94,self.small)
        if selected is None:
            self.text(screen,"Nenhuma missão secundária recebida.",44,155)
            pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
            self.text(screen,"ESC • Voltar",63,647,self.body,GOLD);self.draw_tab(screen,False)
            return
        for i,stage in enumerate(self.visible_stages(selected,campaign)):
            q=QUESTS[stage]
            r=self.rows[i];state=j.status(stage)
            available=campaign.available(campaign.node_for_stage(stage))
            label={"complete":"Concluída","active":"Em andamento","open":"A encontrar" if available else "Região bloqueada"}[state]
            pygame.draw.rect(screen,(43,53,62) if stage==selected else UI_BG,r,border_radius=8)
            pygame.draw.rect(screen,GOLD if stage==selected else (82,83,79),r,2,border_radius=8)
            self.text(screen,f"Fase {stage} • {q.title if available else 'Ainda desconhecida'}",r.x+14,r.y+12,self.body,GOLD if stage==selected else WHITE)
            self.text(screen,label+(" • Fixada" if getattr(campaign,"tracked_stage",None)==stage else ""),r.x+14,r.y+43,self.small,(140,207,166) if state=="complete" else WHITE)
        self.text(screen,f"Página {self.known_stages(campaign).index(selected)//5+1}/{(len(j.accepted)+4)//5}",44,596,self.small,GOLD)
        q=QUESTS[selected];available=campaign.available(campaign.node_for_stage(selected))
        panel=pygame.Rect(508,118,728,500)
        pygame.draw.rect(screen,UI_BG,panel,border_radius=10);pygame.draw.rect(screen,UI_BORDER,panel,2,border_radius=10)
        x=530
        if not available:
            self.text(screen,"Esta região ainda está bloqueada.",x,142,self.head,GOLD)
        else:
            screen.blit(npc_sprite(npc_cast.field(selected),(77,103)),(x,136))
            self.text(screen,q.title,620,142,self.head,GOLD)
            self.text(screen,npc_cast.name(npc_cast.field(selected)),620,174,self.small)
            self.text(screen,f"Recompensa: {q.coins} moedas • {q.xp} XP",620,201,self.small)
            y=250
            if selected not in j.accepted:
                y=self.wrap(screen,"Converse com o contato no início da fase (R). A missão é opcional.",x,y,680,color=(193,205,203))
            for event,label in q.objectives:
                done=event in j.facts[selected]
                self.text(screen,("OK • " if done else "—  ")+label,x,y,self.body,(140,207,166) if done else WHITE);y+=27
            y+=13
            self.text(screen,"Registros recuperados",x,y,self.head,GOLD);y+=32
            for _,title,body in j.records(selected):
                self.text(screen,title,x,y,self.small,GOLD);y+=22
                y=self.wrap(screen,body,x,y,680,self.small)+8
            if not j.records(selected): self.text(screen,"Nenhum registro encontrado.",x,y,self.small)
        inv=campaign.inventory
        if available and inv.has_dispatch(selected):
            intel=("Patrulhas procuram vigiar as trilhas e os depósitos de Aurenval.",
                   "O comando prioriza os caminhos de abastecimento pela costa.",
                   "Ordens reforçam as guarnições nos acessos meridionais.",
                   "A guarnição da ponta registra a movimentação rumo ao estreito.")[min(3,(selected-1)//5)]
            self.text(screen,"Ordem militar • "+intel,530,96,self.small,GOLD)
        if available and inv.has_chart(selected):
            status=("Baú do abrigo já aberto." if inv.claimed(selected,"chest:surface") else
                    "Chave na bolsa: procure o abrigo da fase." if inv.has_key(selected) else
                    "Procure a chave no fundo da primeira galeria; procure o abrigo trancado.")
            self.text(screen,"Croqui • "+status,530,622,self.small,GOLD)
        elif available and inv.has_key(selected):
            self.text(screen,"Chave do abrigo na bolsa • procure o abrigo da fase.",530,622,self.small,GOLD)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.text(screen,"↑ ↓ Selecionar • ENTER fixar missão • J fechar",260,649,self.small)
        self.draw_tab(screen,False)


    def draw_community(self,screen,c):
        from field_quests import QUESTS_FIELD,objective_text
        from settlements import SITE_BY_ID
        screen.fill((20,26,34))
        self.text(screen,"Missões secundárias • Comunidades",44,24,self.title,GOLD)
        self.text(screen,"T junto ao contato nas vilas e entrepostos • retorne após cumprir o objetivo.",44,70,self.small)
        status_names={"open":"Disponível","active":"Em andamento","ready":"Retornar ao contato","complete":"Concluída","locked":"Região bloqueada"}
        rows=[q for q in QUESTS_FIELD if q.status(c) in ("active","ready","complete")]
        if not rows:self.text(screen,"Nenhuma missão comunitária recebida.",44,125)
        for i,q in enumerate(rows):
            x=44+(i%2)*610;y=105+(i//2)*84
            r=pygame.Rect(x,y,580,78)
            pygame.draw.rect(screen,UI_BG,r,border_radius=7)
            status=q.status(c)
            self.text(screen,q.title+" • "+status_names[status],x+10,y+6,self.body,GOLD)
            self.text(screen,SITE_BY_ID[q.site].name+" • "+npc_cast.name(npc_cast.street(q.site,q.npc)),x+10,y+29,self.small)
            line="Volte ao contato para receber a recompensa." if status=="ready" else objective_text(q)
            if status=="locked":line="Visite a comunidade quando a região abrir."
            self.text(screen,line,x+10,y+50,self.small,(145,207,165) if status in ("ready","complete") else WHITE)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.draw_tab(screen,3)

    def draw_notes(self,screen,c,stage):
        from stage_catalog import STAGE_BY_ID
        screen.fill((20,26,34))
        self.text(screen,"Mapas e pergaminhos",44,24,self.title,GOLD)
        self.text(screen,f"Fase {stage} • {STAGE_BY_ID[stage].name} • ↑ ↓ mudar fase",44,71,self.body)
        inv=c.inventory
        has=lambda kind:any(s==stage and e.startswith("chest:") and e.endswith(":"+kind) for s,e in inv._claimed)
        if has("lore"):
            theme=STAGE_BY_ID[stage].theme
            notes={"deep_forest":"Os moradores escondem reservas entre raízes e patamares. Uma fenda no chão pode guardar uma passagem.",
                   "meadow":"Os caminhos de cultivo ligam abrigos comunitários; algumas entradas foram discretamente cobertas.",
                   "wetland":"Em época de chuva, os trabalhadores utilizam galerias abaixo dos baixios.",
                   "desert":"As marcas no arenito indicam refúgios de viajantes e depósitos esquecidos.",
                   "dark_castle":"Anotações de vigília registram rotas de abastecimento e câmaras protegidas.",
                   "ships":"As cargas circulam entre conveses e compartimentos inferiores; escotilhas dão acesso às reservas."}
            self.text(screen,"Pergaminho • pista de exploração",44,121,self.head,GOLD)
            self.wrap(screen,notes[theme],44,158,1160,self.body)
            self.text(screen,"Vasculhe os poços escondidos; alguns bilhetes iniciam missões.",44,220,self.small,GOLD)
        else:
            records=c.journal.records(stage)
            y=125
            for _,title,body in records:
                self.text(screen,title,44,y,self.head,GOLD);y=self.wrap(screen,body,44,y+26,1160,self.small)+8
            if not records:self.text(screen,"Nenhum pergaminho recuperado nesta fase.",44,130,self.body)
        if inv.has_chart(stage):
            self.text(screen,"Croqui • procure o abrigo desta fase; a chave está na galeria.",44,245,self.small,GOLD)
        if has("artifact"):
            names={14:"Selo de arenito",18:"Fragmento do farol",20:"Insígnia da vigília",24:"Marca da travessia",25:"Emblema do estreito"}
            self.text(screen,"Achado singular • "+names.get(stage,"Artefato regional")+" (guardado no acervo)",44,246,self.small,GOLD)
        from settlements import SECRET_BY_STAGE
        site=SECRET_BY_STAGE.get(stage)
        if site and inv.claimed(stage,f"site:{site.id}:reward:artifact"):
            self.text(screen,"Artefato singular • "+site.name,44,268,self.small,GOLD)
        if has("map"):
            rects,doors,boxes,width=map_geometry(stage,c.seed_for_stage(stage),stage in c.legacy_stages,classic=stage in c.classic_stages)
            low=min(y for _,y,_,_ in rects);high=max(y for _,y,_,_ in rects)
            panel=pygame.Rect(44,270,1190,290)
            pygame.draw.rect(screen,UI_BG,panel,border_radius=8)
            sx=(panel.width-30)/width;sy=min(.20,(panel.height-40)/max(1,high-low+100))
            coords=lambda x,y:(panel.x+15+round(x*sx),panel.y+24+round((y-low)*sy))
            for x,y,w,h in rects:
                a,b=coords(x,y)
                pygame.draw.rect(screen,(128,174,133) if h>36 else (188,145,88),(a,b,max(2,round(w*sx)),max(2,min(6,round(h*sy)))))
            for x,y in doors:pygame.draw.circle(screen,(85,180,204),coords(x,y),4)
            for x,y in boxes:pygame.draw.circle(screen,GOLD,coords(x,y),4)
            self.text(screen,"Azul: passagens   •   Dourado: baús   •   Verde: terreno",44,576,self.small,GOLD)
        else:self.text(screen,"Mapa ainda não encontrado. Procure em baús e caminhos elevados.",44,310,self.body)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.draw_tab(screen,4)

    def draw_caverns(self,screen,c,stage):
        from stage_catalog import STAGE_BY_ID
        from caverns import TITLES
        screen.fill((20,26,34))
        self.text(screen,"Diário subterrâneo",44,24,self.title,GOLD)
        self.text(screen,f"Fase {stage} • {STAGE_BY_ID[stage].name} • ↑ ↓ mudar fase",44,72,self.body)
        events={e for sid,e in c.inventory._claimed if sid==stage}
        count=sum(e.startswith("cavern:discover:") for e in events)
        self.text(screen,f"Galerias descobertas: {count}",44,130,self.head,GOLD)
        keys=sum(e.startswith("cavern:key:") for e in events)
        boxes=sum(e.startswith("chest:rock:") and e.count(":")==2 for e in events)
        self.text(screen,f"Chaves de baús encontradas: {keys} • Baús rochosos abertos: {boxes}",44,177,self.body)
        y=240
        for e in sorted(events):
            if not (e.startswith("cavern:quest:") and e.endswith(":accept")):continue
            kind=e.split(":")[2];base=e.removesuffix(":accept")
            done=base+":complete" in events
            self.text(screen,TITLES[kind]+" • "+("Concluída" if done else "Em andamento"),44,y,self.head,GOLD)
            self.text(screen,("Recompensa recebida." if done else {"aid":"Entregue um kit de curativos ao viajante.","search":"Recupere o pertence no outro piso e retorne.","rescue":"Derrote o guarda e fale com o prisioneiro."}[kind]),44,y+38,self.body)
            y+=92
        if y==240:self.text(screen,"Nenhuma missão subterrânea aceita nesta fase.",44,y,self.body)
        if "cavern:exit:key" in events:
            self.text(screen,"Chave de passagem antiga recuperada • procure o selo nas galerias.",44,430,self.body,GOLD)
        if "cavern:alternate" in events:self.text(screen,"Saída alternativa concluída.",44,475,self.body,GOLD)
        self.text(screen,"Explore os lados das escarpas e os poços interiores. R interage com contatos e portas.",44,570,self.small)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.draw_tab(screen,5)


@lru_cache(maxsize=6)
def map_geometry(stage,seed,legacy,source="",classic=False):
    level=map_level(stage,seed,legacy,source,classic)
    return (tuple(tuple(r) for r in level["platforms"]),
            tuple((o.x,o.feet) for o in (*level["portals"],*level.get("hatches",()))),
            tuple((o.x,o.feet) for o in level["chests"]),level["width"])


@lru_cache(maxsize=32)
def map_focus(stage,seed,legacy,source,classic=False):
    """Mapa de um trecho realmente existente, sem inventar geometria."""
    level=map_level(stage,seed,legacy,source,classic)
    event=source.rsplit(":",1)[0]
    if source.endswith(":chart"):
        event="chest:surface"
    chest=next((o for o in level["chests"] if o.id==event),None)
    if chest:return chest.x,chest.feet
    if source.endswith(":chart"):
        found=next((o for o in level["chests"] if o.id==source.rsplit(":",1)[0]),None)
        if found:return found.x,found.feet
    pickup=next((p for p in level["pickups"] if p.xp_key==event),None)
    if pickup:return pickup.rect.center
    # Mapas de interiores não têm coordenadas na superfície; a carta
    # continua no acervo com seu próprio nome e panorama da região.
    return None


def map_level(stage,seed,legacy,source,classic=False):
    if source=="chest:depth:map":
        from extra_exploration import build_depth
        from exploration import Portal
        from stage_catalog import STAGE_BY_ID
        return build_depth(stage,Portal("depth",0,0,"Galeria profunda"),seed,STAGE_BY_ID[stage].theme)
    from levels import build_level
    return build_level(stage,seed,legacy,classic)
