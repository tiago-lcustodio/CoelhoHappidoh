"""Terminal local de homologação. Não executa Python nem comandos do sistema."""
import pygame

def execute(campaign,command):
    key=" ".join(command.casefold().split())
    if key=="unlock all places":
        campaign.testing_all_places=True
        return True,"Todos os destinos liberados — progresso preservado."
    if key=="unlock all heroes":
        campaign.story.testing_all_heroes=True
        return True,"Os cinco heróis estão disponíveis para seleção."
    return False,"Comando desconhecido. Use um dos comandos abaixo."

class TestConsole:
    def __init__(self):
        self.title=pygame.font.SysFont("georgia",29,bold=True)
        self.font=pygame.font.SysFont("consolas",20)
        self.small=pygame.font.SysFont("georgia",17)
        self.reset()
    def reset(self):
        self.value="";self.notice="";self.ok=False
    def backspace(self):self.value=self.value[:-1]
    def insert(self,txt):
        self.value=(self.value+"".join(c for c in txt if 32<=ord(c)<127))[:64]
    def submit(self,campaign):
        self.ok,self.notice=execute(campaign,self.value)
        self.value=""
        return self.ok
    def draw(self,screen,campaign,t):
        overlay=pygame.Surface(screen.get_size(),pygame.SRCALPHA);overlay.fill((0,0,0,170));screen.blit(overlay,(0,0))
        panel=pygame.Rect(210,164,860,390)
        pygame.draw.rect(screen,(22,28,34),panel,border_radius=10)
        pygame.draw.rect(screen,(192,164,101),panel,1,border_radius=10)
        def label(value,x,y,font=self.font,color=(231,233,226)):
            screen.blit(font.render(value,True,color),(x,y))
        label("Terminal de homologação",240,188,self.title,(230,195,112))
        label("Unlock All Places",240,246);label("Desbloquear fases, localidades e expedições",240,273,self.small)
        label("Unlock All Heroes",240,306);label("Disponibilizar os cinco personagens jogáveis",240,333,self.small)
        box=pygame.Rect(240,374,800,43);pygame.draw.rect(screen,(10,15,19),box,border_radius=5)
        pygame.draw.rect(screen,(117,148,137),box,1,border_radius=5)
        label("> "+self.value+("_" if int(t*2)%2==0 else ""),252,385)
        if self.notice:label(self.notice,240,434,self.small,(153,218,169) if self.ok else (238,166,132))
        state=("Destinos: liberados" if campaign.testing_all_places else "Destinos: normais")+"  |  "+("Heróis: liberados" if campaign.story.testing_all_heroes else "Heróis: normais")
        label(state,240,470,self.small)
        label("ENTER executar    ESC fechar    •    Desbloqueios salvos nesta campanha",240,516,self.small,(192,164,101))
