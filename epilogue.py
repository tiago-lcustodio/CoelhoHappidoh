"""Epílogo original, com quatro pinturas e créditos, sem mudar o cânone."""
from pathlib import Path
import pygame
from constants import GOLD, WHITE, CHARACTERS
from assets import get_assets

def chapters(campaign):
    present=set(campaign.story.party)
    extra=[]
    if "neria" in present:
        extra.append("Néria ajudou os viajantes e protegeu os caminhos de retorno.")
    if "liana" in present:
        extra.append("Liana, a arqueira de Thaelorien, guardou com discrição a memória de sua passagem por Oleakia.")
    if not extra:
        extra.append("Muitas pessoas que cruzaram o caminho do grupo ainda tinham suas próprias jornadas pela frente.")
    return (
      ("O fim da interdição", "A cidadela já não sustentava a interdição como antes. O grupo deixou Nogard sem pretensão de governar a ilha, levando registros e testemunhos para que as duas margens pudessem discutir a crise.",0),
      ("Duas margens, um estreito", "Os barcos civis voltaram a encontrar caminhos para navegar. A confiança não retornaria em um único dia: as comunidades precisavam de tempo, segurança e condições de circulação negociadas.",1),
      ("O retorno a Oleakia", "Nas vilas, os relatos da jornada começaram a circular. "+" ".join(extra),2),
      ("Para além de Aurenval", "Happidoh retornou às trilhas onde tudo começou, sabendo que Virtude ainda guardava muitos caminhos desconhecidos. A jornada de 786 chegava ao fim; novas histórias poderiam começar.",3),
    )

class EpilogueView:
    def __init__(self):
        self.heading=pygame.font.SysFont("georgia",36,bold=True)
        self.body=pygame.font.SysFont("georgia",23)
        self.small=pygame.font.SysFont("georgia",17)
        self.credit=pygame.font.SysFont("georgia",48,bold=True)
        self.next_rect=pygame.Rect(1000,652,238,43)
        self.back_rect=pygame.Rect(42,652,165,43)
        self.index=0;self.pages=();self.images=None
        self.credits_party=()
    def reset(self,campaign):
        self.index=0;self.pages=chapters(campaign)
        self.credits_party=tuple(campaign.story.party)
        # Quatro quadros 16:9 no atlas. Cache único; sem escala por frame.
        if self.images is None:
            try:
                img=pygame.image.load(str(Path(__file__).resolve().parent/"art"/"epilogue.webp")).convert()
                w,h=img.get_size();frames=[]
                for i in range(4):
                    x=(i%2)*w//2;y=(i//2)*h//2
                    r=pygame.Rect(x,y,w//2,h//2)
                    frames.append(pygame.transform.smoothscale(img.subsurface(r),(1280,720)))
                self.images=tuple(frames)
            except (OSError,pygame.error):
                self.images=()
        self.scrim=pygame.Surface((1280,720),pygame.SRCALPHA)
        for y in range(420,720):
            pygame.draw.line(self.scrim,(12,17,23,round(228*min(1,(y-420)/110)+20)),(0,y),(1280,y))
    def advance(self):
        if self.index>=len(self.pages):return True
        self.index+=1;return False
    def back(self):self.index=max(0,self.index-1)
    def text(self,screen,value,x,y,font=None,color=WHITE,center=False):
        img=(font or self.body).render(value,True,color)
        screen.blit(img,img.get_rect(center=(x,y)) if center else (x,y))
    def wrap(self,screen,value,y):
        line=""
        for word in value.split():
            trial=(line+" "+word).strip()
            if line and self.body.size(trial)[0]>1186:
                self.text(screen,line,48,y);y+=29;line=word
            else:line=trial
        if line:self.text(screen,line,48,y)
    def draw(self,screen,t):
        credit=self.index==len(self.pages)
        screen.fill((22,29,38))
        if self.images:screen.blit(self.images[3 if credit else self.index],(0,0))
        if credit:
            dim=pygame.Surface(screen.get_size(),pygame.SRCALPHA);dim.fill((8,14,22,190));screen.blit(dim,(0,0))
            self.text(screen,"TLC SOFTWARE",640,130,self.credit,GOLD,True)
            self.text(screen,"Coelho Happidoh: A Crise Naval de Nogard",640,200,self.heading,WHITE,True)
            self.text(screen,"Uma aventura no universo de Virtude",640,250,self.body,WHITE,True)
            self.text(screen,"Desenvolvimento, roteiro e direção artística",640,326,self.body,GOLD,True)
            self.text(screen,"TLC Software • Arte e trilha originais do jogo",640,366,self.body,WHITE,True)
            self.text(screen,"Obrigado por percorrer estes caminhos!",640,516,self.heading,GOLD,True)
        else:
            screen.blit(self.scrim,(0,0))
            title,body,_=self.pages[self.index]
            self.text(screen,title,48,500,self.heading,GOLD)
            self.wrap(screen,body,552)
            if self.index==2:
                # Apenas membros disponíveis, sem revelar as secretas em partida normal.
                for i,hero in enumerate(self.credits_party):
                    pic=get_assets().profile(hero,(70,84),closeup=True)
                    x=48+i*84
                    pygame.draw.rect(screen,(25,33,41),(x-3,403,76,90),border_radius=4)
                    screen.blit(pic,(x,406))
        pygame.draw.rect(screen,(135,100,49),self.next_rect,border_radius=5)
        self.text(screen,"Resumo da jornada" if credit else "Continuar  →",self.next_rect.centerx,self.next_rect.centery,self.small,WHITE,True)
        if self.index:
            pygame.draw.rect(screen,(38,47,55),self.back_rect,border_radius=5)
            self.text(screen,"← Voltar",self.back_rect.centerx,self.back_rect.centery,self.small,WHITE,True)
        self.text(screen,"ESC pular   •   ENTER / → avançar",640,675,self.small,(218,219,211),True)
        self.text(screen,f"{self.index+1}/{len(self.pages)+1}",1240,22,self.small,GOLD,True)
