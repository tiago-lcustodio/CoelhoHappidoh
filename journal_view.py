"""Diário de missões e registros; navegação de leitura, sem alterar estado."""
import pygame
from constants import GOLD, WHITE, UI_BG, UI_BORDER
from quests import QUESTS, NPC_NAMES
from npc_art import npc_sprite


class JournalView:
    def __init__(self):
        self.title=pygame.font.SysFont("georgia",32,bold=True)
        self.head=pygame.font.SysFont("georgia",23,bold=True)
        self.body=pygame.font.SysFont("georgia",18)
        self.small=pygame.font.SysFont("georgia",16)
        self.rows=[pygame.Rect(44,130+i*92,440,80) for i in range(5)]
        self.back=pygame.Rect(44,636,178,44)

    def visible_stages(self,selected):
        stages=list(QUESTS); start=stages.index(selected)//5*5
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

    def draw(self,screen,campaign,selected):
        j=campaign.journal
        screen.fill((20,26,34))
        self.text(screen,"Diário de Oleakia",44,24,self.title,GOLD)
        self.text(screen,f"Missões concluídas: {len(j.completed)}/{len(QUESTS)} • Registros: {sum(len(j.records(s)) for s in QUESTS)}/{sum(len(q.records) for q in QUESTS.values())}",44,72)
        for i,stage in enumerate(self.visible_stages(selected)):
            q=QUESTS[stage]
            r=self.rows[i];state=j.status(stage)
            available=campaign.available(campaign.node_for_stage(stage))
            label={"complete":"Concluída","active":"Em andamento","open":"A encontrar" if available else "Região bloqueada"}[state]
            pygame.draw.rect(screen,(43,53,62) if stage==selected else UI_BG,r,border_radius=8)
            pygame.draw.rect(screen,GOLD if stage==selected else (82,83,79),r,2,border_radius=8)
            self.text(screen,f"Fase {stage} • {q.title if available else 'Ainda desconhecida'}",r.x+14,r.y+12,self.body,GOLD if stage==selected else WHITE)
            self.text(screen,label,r.x+14,r.y+43,self.small,(140,207,166) if state=="complete" else WHITE)
        self.text(screen,f"Página {(selected-1)//5+1}/{(len(QUESTS)+4)//5}",44,596,self.small,GOLD)
        q=QUESTS[selected];available=campaign.available(campaign.node_for_stage(selected))
        panel=pygame.Rect(508,118,728,500)
        pygame.draw.rect(screen,UI_BG,panel,border_radius=10);pygame.draw.rect(screen,UI_BORDER,panel,2,border_radius=10)
        x=530
        if not available:
            self.text(screen,"Esta região ainda está bloqueada.",x,142,self.head,GOLD)
        else:
            screen.blit(npc_sprite(q.npc,(77,103)),(x,136))
            self.text(screen,q.title,620,142,self.head,GOLD)
            self.text(screen,NPC_NAMES[q.npc],620,174,self.small)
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
                   "A guarnição da ponta registra a movimentação rumo ao estreito.")[(selected-1)//5]
            self.text(screen,"Ordem militar • "+intel,530,96,self.small,GOLD)
        if available and inv.has_chart(selected):
            status=("Baú do abrigo já aberto." if inv.claimed(selected,"chest:surface") else
                    "Chave na bolsa: volte ao abrigo do início." if inv.has_key(selected) else
                    "Procure a chave no fundo da primeira galeria; volte ao abrigo inicial.")
            self.text(screen,"Croqui • "+status,530,622,self.small,GOLD)
        elif available and inv.has_key(selected):
            self.text(screen,"Chave do abrigo na bolsa • volte ao início da fase.",530,622,self.small,GOLD)
        pygame.draw.rect(screen,(48,58,66),self.back,border_radius=6)
        self.text(screen,"ESC • Voltar",63,647,self.body,GOLD)
        self.text(screen,"↑ ↓ Selecionar fase • J fechar diário",260,649,self.small)
