"""Jornadas pessoais de 786; falas e objetos ficcionais de gameplay."""
from dataclasses import dataclass
from story import Scene, Line
from constants import CHARACTERS

@dataclass(frozen=True)
class PersonalQuest:
    id: str
    hero: str
    site: str
    npc: str
    anchor: int
    stage: int
    secret: str
    title: str
    token: str
    briefing: str
    reflection: str
    gear: str
    coins: int
    xp: int

    def event(self,kind):return f"personal:{self.id}:{kind}"

    def status(self,c):
        inv=c.inventory
        if inv.claimed(self.anchor,self.event("complete")):return "complete"
        if inv.claimed(self.stage,self.event("token")):return "ready"
        if inv.claimed(self.anchor,self.event("accept")):return "active"
        from settlements import SITE_BY_ID
        return "open" if self.hero in c.story.party and SITE_BY_ID[self.site].available(c) else "locked"

QUESTS_PERSONAL=(
    PersonalQuest("scout_roots","happidoh","tocas_bosque","rima",2,2,"scout_canopy",
        "O roteiro do batedor","Croqui de trilhas",
        "Você conhece os atalhos do bosque. Revisite o mirante da fase 2 e recupere o croqui: as famílias precisam de caminhos seguros.",
        "Reconhecer um caminho é mais do que chegar primeiro. É garantir que alguém possa voltar por ele.",
        "weapon_personal",45,80),
    PersonalQuest("scout_wind","happidoh","posto_sul","tracker",11,12,"scout_wind",
        "O vento do sul","Marca de vigília",
        "O mirante da fase 12 guarda uma marca dos vigias. Recupere-a para orientar quem atravessa as falésias.",
        "Aprendi a distinguir velocidade de pressa. Um batedor deve voltar com notícias úteis.",
        "technique",70,120),
    PersonalQuest("guard_roots","forty","tocas_bosque","ima",2,4,"shield_vault",
        "A força das tocas","Selo de proteção",
        "A defesa pertence às comunidades. Recupere o selo guardado no cofre da fase 4, usando sua investida.",
        "O escudo serve para proteger os outros, não para impor a minha vontade.",
        "weapon_personal",45,80),
    PersonalQuest("guard_south","forty","refugio_sul","carrier",14,14,"shield_gate",
        "O peso do escudo","Insígnia das reservas",
        "Na fase 14, uma reserva permanece selada. Abra a passagem com seu escudo e traga a insígnia para os carregadores.",
        "Proteger a saída de uma família vale mais do que exibir uma vitória.",
        "technique",70,120),
    PersonalQuest("verify_roots","form","posto_bosque","tima",1,5,"dart_archive",
        "A palavra e a prova","Caderno de conferência",
        "Um relato isolado não basta. Use o dardo perfurante no arquivo da fase 5 e traga o caderno de conferência.",
        "A precisão de uma palavra importa tanto quanto a precisão de um dardo.",
        "weapon_personal",45,80),
    PersonalQuest("verify_tide","form","aldeia_ponta","lookout",19,15,"dart_lock",
        "A verdade da passagem","Registro dos contrapesos",
        "Volte à fase 15 e recupere o registro na câmara dos contrapesos. Precisamos confrontar as anotações antes de chegar ao estreito.",
        "Não basta repetir o que ouvi. É preciso conferir o que aconteceu.",
        "technique",70,120),
)
BY_SECRET={q.secret:q for q in QUESTS_PERSONAL}
BY_ID={q.id:q for q in QUESTS_PERSONAL}

def contact(c,site,npc,hero):
    return next((q for q in QUESTS_PERSONAL if (q.site,q.npc,q.hero)==(site.id,npc.key,hero)
                 and q.status(c) in ("open","active","ready")),None)

def dialogue(c,site,npc,hero,base):
    q=contact(c,site,npc,hero)
    if not q:return base
    status=q.status(c)
    if status=="open":
        from discoveries import BY_CONTACT
        extra=(Line(npc.key,q.briefing),Line(hero,"Está combinado. Quando encontrar o que você procura, volto aqui para conversarmos com calma."))
        # A pista antiga da câmara narrativa continua sendo a última fala.
        lines=(*base.lines[:-1],*extra,base.lines[-1]) if (site.id,npc.key) in BY_CONTACT else (*base.lines,*extra)
        return Scene(f"personal:{q.id}:accept",site.name,q.title,lines)
    if status=="ready":
        return Scene(f"personal:{q.id}:turnin",site.name,q.title,
                     (Line(hero,f"Encontrei: {q.token}."),Line(npc.key,"Ah, conseguiu mesmo! Isso nos ajuda a compreender o que aconteceu. Quero que leve esta recompensa pelo trabalho, não só pelas notícias que trouxe."),Line(hero,q.reflection)))
    return Scene(f"personal:{q.id}:reminder",site.name,q.title,(Line(npc.key,q.briefing),Line(hero,"Ainda estou procurando. Assim que encontrar, volto aqui.")))

def finish_dialogue(c,site,npc,hero,scene):
    q=contact(c,site,npc,hero)
    if not q:return None
    status=q.status(c)
    inv=c.inventory
    if scene.id==f"personal:{q.id}:accept" and status=="open":
        inv.mark(q.anchor,q.event("accept"))
        return f"Missão pessoal iniciada: {q.title}"
    if scene.id==f"personal:{q.id}:turnin" and status=="ready":
        if not inv.collect(q.anchor,q.event("complete"),"coin",q.coins):return None
        c.progress.award(hero,q.stage,q.event("xp"),q.xp)
        equipped=inv.grant_equipment(q.gear,hero,c.story.party)
        from inventory import article_for
        item=article_for(hero,q.gear).name
        return f"+{q.coins} moedas · {item}" if equipped else f"+{q.coins} moedas · equipamento atual superior"
    return None

def install_token(room,c,secret,hero):
    q=BY_SECRET.get(secret)
    if not q or q.hero!=hero or q.status(c)!="active":return False
    from entities import Pickup
    item=Pickup(988,515,"keepsake");item.xp_key=q.event("token");item.t=0
    room["pickups"].append(item)
    return True
