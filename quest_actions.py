"""Objetivos de campo com interação real, fora dos pontos de coleta."""
from dataclasses import dataclass
import pygame
from exploration import choose_access

# Cada ação tem um contexto e um segundo objetivo distinto.
ACTIONS={
    4:("Reabrir os depósitos","Acione a válvula do depósito e encontre o vigia para confirmar que a passagem está livre.","válvula","vigia"),
    7:("Sinais no cais","Acenda o sinal de navegação e procure o trabalhador do cais.","sinal","trabalhador"),
    8:("Água para as famílias","Restabeleça a fonte e informe à curandeira no outro trecho.","fonte","curandeira"),
    11:("A catacumba dos lobos","Investigue a catacumba, afaste os lobos selvagens e avise o guia.","catacumba","guia"),
    12:("A rota da caravana","Ative o marco de orientação e encontre o guia das dunas.","marco","guia"),
    14:("O selo das ruínas","Acione o mecanismo antigo e encontre o explorador.","mecanismo","explorador"),
    17:("Luzes dos estaleiros","Acenda o sinal do estaleiro e encontre o carpinteiro.","sinal","carpinteiro"),
    19:("Vigília em perigo","Acione o alarme e encontre o vigia isolado.","alarme","vigia"),
    24:("Um caminho pela ilha","Ative a baliza costeira e encontre o guia.","baliza","guia"),
    27:("Água sob as pedras","Abra a comporta antiga e informe à curandeira que o acesso às águas está livre.","comporta","curandeira"),
    28:("O mensageiro isolado","Acenda a baliza da vigília para orientar o mensageiro e encontre-o no outro setor.","baliza","mensageiro"),
}
@dataclass(frozen=True)
class Action:
    x:int
    feet:int
    event:str
    label:str
    def nearby(self,p):return abs(p.rect.centerx-self.x)<55 and abs(p.rect.bottom-self.feet)<45

def install(level):
    stage=level["stage_id"];level["quest_actions"]=[]
    if stage not in ACTIONS:return
    _,_,first,second=ACTIONS[stage]
    for fraction,event,label in ((.33,"action:activate",first),(.72,"action:contact",second)):
        try:x,y=choose_access(level,fraction,reserved=(*level["quest_actions"],*level.get("gear_caches",()),*level.get("cavern_exits",())))
        except ValueError:
            r=level["ground"][-1];x,y=r.left+80+100*len(level["quest_actions"]),r.top
        if stage==11 and event=="action:activate":
            from entities import Enemy
            from enemy_design import PROFILES
            candidates=[]
            for g in level.get("caverns",()):
                for floor,lo,hi in g["floors"]:
                    if hi-lo<250:continue
                    left,right=sorted((g["face"]+g["sign"]*(lo+50),g["face"]+g["sign"]*(hi-50)))
                    if right-left>=150:candidates.append((floor,left,right))
            if candidates:
                y,left,right=max(candidates);x=(left+right)//2
            else:
                r=next(r for r in level["ground"][1:] if r.left<=x<r.right)
                left,right=x-60,min(r.right-25,x+180)
            for n in range(2):
                ex=left+(right-left)*(n+1)//3
                wolf=Enemy("wolf",ex-PROFILES["wolf"].width//2,y-PROFILES["wolf"].height,left,right)
                wolf.xp_key="quest:wolf:"+str(n);wolf.quest_wolf=True
                level["enemies"].append(wolf)
        level["quest_actions"].append(Action(x,y,event,label))

def draw(screen,level,c,cam_x,cam_y):
    stage=level["stage_id"]
    if stage not in c.journal.accepted:return
    for a in level.get("quest_actions",()):
        x,y=round(a.x-cam_x),round(a.feet-cam_y)
        if not screen.get_rect().inflate(80,80).collidepoint(x,y):continue
        color=(98,188,139) if a.event in c.journal.facts[stage] else (228,186,86)
        if a.event=="action:activate":
            pygame.draw.rect(screen,(77,65,49),(x-17,y-37,34,37),border_radius=5)
            pygame.draw.circle(screen,color,(x,y-32),11,4)
        else:
            from npc_art import npc_sprite
            screen.blit(npc_sprite("tracker",(76,104)),(x-38,y-104))
        pygame.draw.circle(screen,color,(x,y-(118 if a.event!="action:activate" else 57)),6)
