"""Achados exclusivos de classe, persistentes pelos IDs de recompensa existentes."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Gear:
    id:str
    hero:str
    stage:int
    name:str
    detail:str
    bonuses:tuple=()
    profile:tuple=()
    @property
    def event(self):return "gear:"+self.id

GEAR=(
    Gear("h_bow","happidoh",4,"Arco do Batedor","F dispara flechas; o secundário mantém o corte de adaga.",(("attack_dmg",2),),(("attack_type","ranged"),("primary_style","bow"),("primary_name","Arco do Batedor"))),
    Gear("h_boots","happidoh",7,"Botas das trilhas","Velocidade +0,25; esquiva custa 2 a menos.",(("speed",.25),("dodge_cost",-2))),
    Gear("h_quiver","happidoh",10,"Aljava de teixo","Ataque +4; cadência mais rápida.",(("attack_dmg",4),("attack_cd",-.025))),
    Gear("h_cloak","happidoh",13,"Manto das raízes","Defesa +5 pontos percentuais.",(("defense",.05),)),
    Gear("h_ring","happidoh",17,"Anel do vento","Stamina +14; regeneração +3.",(("stamina",14),("regen",3))),
    Gear("h_longbow","happidoh",21,"Arco dos estreitos","Ataque +6; flechas mais velozes.",(("attack_dmg",6),),(("attack_type","ranged"),("primary_style","bow"),("primary_name","Arco dos estreitos"),("arrow_speed",15.5))),
    Gear("t_sword","forty",6,"Espada da Guarda","Espada F e escudo no secundário/guarda; ataque +4.",(("attack_dmg",4),("attack_range",13),("attack_cd",-.035)),(("primary_style","sword"),("primary_name","Espada da Guarda"))),
    Gear("t_bracer","forty",8,"Braçadeiras de ferro","Guarda custa 2 a menos; vida +8.",(("guard_cost",-2),("hp",8))),
    Gear("t_shield","forty",11,"Escudo da muralha","Defesa +4 pontos; guarda +5 pontos.",(("defense",.04),("guard_bonus",.05))),
    Gear("t_armor","forty",15,"Couraça da vigília","Vida +22; defesa +3 pontos.",(("hp",22),("defense",.03))),
    Gear("t_charm","forty",19,"Talismã da coragem","Stamina +18; Secundário custa 4 a menos.",(("stamina",18),("secondary_cost",-4))),
    Gear("t_blade","forty",23,"Espada do estreito","Ataque +7 e alcance +7.",(("attack_dmg",7),("attack_range",7)),(("primary_style","sword"),("primary_name","Espada do estreito"))),
    Gear("f_fire","form",7,"Tomo da Fireball","O secundário conjura uma bola de fogo; atravessa dois alvos.",(("secondary_mult",.15),),(("secondary_style","fireball"),("secondary_name","Fireball"))),
    Gear("f_staff","form",9,"Cajado de salgueiro","F lança orbes arcanos em vez de dardos.",(("attack_dmg",3),),(("primary_style","staff"),("primary_name","Cajado de salgueiro"))),
    Gear("f_robe","form",12,"Manto do estudioso","Vida +14; defesa +3 pontos.",(("hp",14),("defense",.03))),
    Gear("f_ring","form",16,"Anel de concentração","Stamina +16; regeneração +3.",(("stamina",16),("regen",3))),
    Gear("f_crystal","form",20,"Cristal de âmbar","Ataque +5; Secundário custa 4 a menos.",(("attack_dmg",5),("secondary_cost",-4))),
    Gear("f_grimoire","form",24,"Grimório da chama","Fireball ampliada: +0,25 multiplicador; recarga menor.",(("secondary_mult",.25),("secondary_cd",-.18)),(("secondary_style","fireball"),("fire_radius",15),("secondary_name","Fireball maior"))),
    Gear("h_crest","happidoh",29,"Broche das Cristas","Lendário • vigor e esquivas mais econômicas.",(("stamina",12),("dodge_cost",-2))),
    Gear("t_aegis","forty",28,"Égide da Vigília","Lendário • guarda mais firme e vida adicional.",(("guard_bonus",.04),("hp",12))),
    Gear("f_tide","form",27,"Foco das Nascentes","Lendário • magia mais eficiente e regeneração.",(("secondary_cost",-3),("regen",2))),
)
BONUS_GEAR=(
    Gear("f_cistern","form",8,"Selo das Cisternas","Raro • stamina +10; magia aprimorada.",(("stamina",10),("secondary_mult",.12))),
    Gear("t_rail","forty",11,"Broche dos Coletores","Raro • defesa e guarda aprimoradas.",(("defense",.04),("guard_bonus",.03))),
    Gear("h_wind","happidoh",14,"Manto das Correntes","Raro • velocidade e vigor.",(("speed",.18),("stamina",8))),
    Gear("h_lantern","happidoh",21,"Arco do Farol","Lendário • flechas velozes e potentes.",(("attack_dmg",8),),(("attack_type","ranged"),("primary_style","bow"),("primary_name","Arco do Farol"),("arrow_speed",16.5))),
)
SECRET_GEAR=(
 Gear("n_staff","neria",16,"Bastão dos abrigos","Alcance +10; vigor +8.",(("attack_range",10),("stamina",8))),
 Gear("n_cloak","neria",8,"Faixa das águas","Regeneração +3.",(("regen",3),)),
 Gear("l_bow","liana",24,"Arco das duas margens","Flechas mais rápidas, dano +4.",(("attack_dmg",4),),(("primary_style","bow"),("attack_type","ranged"),("arrow_speed",21.),("primary_name","Arco das duas margens"))),
 Gear("l_quiver","liana",18,"Aljava de rastreamento","Alcance e cadência aprimorados.",(("attack_range",35),("attack_cd",-.015))),
)
FIELD_ADDITIONS=(
    Gear('h_ricochet','happidoh',9,'Flecha de ricochete','Projétil muda de direção uma vez ao atingir parede.',(),(("secondary_style",'ricochet'),("secondary_name",'Flecha de ricochete'),("secondary_cost",32),("secondary_cd",1.55),("secondary_range",0),("secondary_mult",1.6))),
    Gear('h_lunge','happidoh',18,'Estocada do batedor','Corte longo e preciso; exige maior recuperação.',(),(("secondary_style",'lunge'),("secondary_name",'Estocada do batedor'),("secondary_cost",35),("secondary_cd",1.55),("secondary_range",150),("secondary_mult",2.05))),
    Gear('t_break','forty',10,'Ruptura da guarda','Golpe de escudo que ignora defesa frontal.',(),(("secondary_style",'shield_break'),("secondary_name",'Ruptura da guarda'),("secondary_cost",42),("secondary_cd",1.9),("secondary_range",105),("secondary_mult",1.5))),
    Gear('t_sweep','forty',20,'Varredura da muralha','Golpe em área que repele ao redor.',(),(("secondary_style",'shield_sweep'),("secondary_name",'Varredura da muralha'),("secondary_cost",44),("secondary_cd",2.1),("secondary_range",100),("secondary_mult",1.4))),
    Gear('f_frost','form',13,'Orbe de geada','Projétil que retarda o deslocamento do alvo.',(),(("secondary_style",'frost'),("secondary_name",'Orbe de geada'),("secondary_cost",34),("secondary_cd",1.5),("secondary_range",0),("secondary_mult",1.35))),
    Gear('f_arc','form',21,'Pulso arcano','Dois orbes em ângulos distintos.',(),(("secondary_style",'arc_burst'),("secondary_name",'Pulso arcano'),("secondary_cost",39),("secondary_cd",1.8),("secondary_range",0),("secondary_mult",1.25))),
    Gear('n_spin','neria',10,'Giro do bastão','Varredura circular que atinge ambos os lados.',(),(("secondary_style",'staff_spin'),("secondary_name",'Giro do bastão'),("secondary_cost",30),("secondary_cd",1.45),("secondary_range",100),("secondary_mult",1.45))),
    Gear('n_push','neria',19,'Avanço dos abrigos','Golpe longo com forte repulsão.',(),(("secondary_style",'staff_push'),("secondary_name",'Avanço dos abrigos'),("secondary_cost",28),("secondary_cd",1.35),("secondary_range",150),("secondary_mult",1.35))),
    Gear('l_precision','liana',20,'Flecha de precisão','Um disparo potente que perfura três inimigos.',(),(("secondary_style",'precision'),("secondary_name",'Flecha de precisão'),("secondary_cost",30),("secondary_cd",1.55),("secondary_range",0),("secondary_mult",2.15))),
    Gear('l_cross','liana',26,'Disparo cruzado','Duas flechas em ângulos diferentes.',(),(("secondary_style",'cross_shot'),("secondary_name",'Disparo cruzado'),("secondary_cost",35),("secondary_cd",1.45),("secondary_range",0),("secondary_mult",1.45))),
    Gear("n_boots","neria",12,"Botas dos refúgios","Velocidade e economia de esquiva.",(("speed",.18),("dodge_cost",-2))),
    Gear("n_staff2","neria",22,"Bastão de freixo","Alcance e ataque ampliados.",(("attack_dmg",5),("attack_range",14)),(("primary_style","staff_melee"),("primary_name","Bastão de freixo"))),
    Gear("n_armor","neria",25,"Manto da nascente","Vida, defesa e regeneração; ligeiramente pesado.",(("hp",16),("defense",.04),("regen",2),("speed",-.12))),
    Gear("n_charm","neria",28,"Anel do regresso","Stamina e regeneração.",(("stamina",15),("regen",2))),
    Gear("l_boots","liana",19,"Botas da mata antiga","Velocidade e economia de esquiva.",(("speed",.20),("dodge_cost",-2))),
    Gear("l_armor","liana",23,"Manto de Thaelorien","Defesa e mobilidade em troca de menos vida extra.",(("defense",.045),("hp",8),("speed",.10))),
    Gear("l_charm","liana",27,"Pingente do horizonte","Stamina e cadência.",(("stamina",12),("attack_cd",-.012))),
    Gear("l_final","liana",29,"Arco da fronteira","Arco de alto dano, disparo mais lento.",(("attack_dmg",8),("attack_cd",.035)),(("primary_style","bow"),("attack_type","ranged"),("arrow_speed",22.),("primary_name","Arco da fronteira"))),
)
FIELD_GEAR=(*GEAR,*FIELD_ADDITIONS)
ALL_GEAR=(*FIELD_GEAR,*BONUS_GEAR,*SECRET_GEAR)
BY_ID={g.id:g for g in ALL_GEAR}

# Itens ativos de uma mesma categoria não se somam. IDs preservam saves antigos.
GROUPS={
 "armor":("h_cloak","h_wind","t_armor","f_robe","n_cloak","n_armor","l_armor"),
 "charm":("h_ring","h_crest","t_charm","t_rail","f_ring","f_cistern","f_tide","n_charm","l_charm"),
 "boots":("h_boots","n_boots","l_boots"),
 "offhand":("h_quiver","t_shield","t_aegis","f_crystal","l_quiver"),
 "accessory":("t_bracer","n_staff"),
}
GROUP_BY_ID={item:group for group,items in GROUPS.items() for item in items}
GROUP_LABELS={"armor":"Armadura","charm":"Amuleto","boots":"Botas","offhand":"Mão auxiliar","accessory":"Acessório"}
def group_of(g):return GROUP_BY_ID.get(g.id,"accessory")
def group_choice(inv,hero,group):
    candidates=[g for g in owned(inv,hero) if not g.profile and group_of(g)==group and g.id not in inv.disabled_gear[hero]]
    return max(candidates,key=lambda g:(g.stage,g.id),default=None)
def disable_group(inv,hero,group):
    inv.disabled_gear[hero].update(g.id for g in owned(inv,hero) if not g.profile and group_of(g)==group)
def toggle_passive(inv,hero,g):
    was=enabled(inv,hero,g)
    disable_group(inv,hero,group_of(g))
    if not was:inv.disabled_gear[hero].discard(g.id)
    return True
def active_style(inv,hero,slot):
    return inv.active.get(hero,{}).get(slot,choices(inv,hero,slot)[-1][0])
def catalog_active(inv,hero,item):
    from inventory import CATALOG
    stat=CATALOG[item].stat
    if stat in ("attack_dmg","secondary_mult"):
        return active_style(inv,hero,"primary" if stat=="attack_dmg" else "secondary")=="base"
    return not group_choice(inv,hero,"armor" if stat=="hp" else "charm")

def physical(g):
    # Técnicas e magia aprendida não são mercadoria. Demais achados são peças físicas.
    return not any(k=="secondary_style" for k,_ in g.profile)

def owned(inv,hero):return tuple(g for g in ALL_GEAR if g.hero==hero and inv.claimed(g.stage,g.event) and g.id not in inv.sold_gear[hero])
def choices(inv,hero,slot):
    from constants import CHARACTERS
    from inventory import base_article,article_for
    upgrade=inv.equipped_for(hero,"attack_dmg") if slot=="primary" else None
    base=article_for(hero,upgrade).name if upgrade else base_article(hero,"weapon" if slot=="primary" else "technique")
    return (("base",base),*((g.id,g.name) for g in owned(inv,hero) if any(k==slot+"_style" for k,_ in g.profile)))

def select(inv,hero,slot,item):
    if item not in dict(choices(inv,hero,slot)):return False
    inv.active.setdefault(hero,{})[slot]=item
    inv.disabled_gear[hero].discard(item)
    return True

def enabled(inv,hero,g):
    if g.id in inv.disabled_gear[hero]:return False
    for slot in ("primary","secondary"):
        if any(k==slot+"_style" for k,_ in g.profile):
            chosen=inv.active.get(hero,{}).get(slot,choices(inv,hero,slot)[-1][0])
            return chosen==g.id
    return group_choice(inv,hero,group_of(g))==g

def bonuses(inv,hero):
    result={}
    for g in owned(inv,hero):
        if not enabled(inv,hero,g):continue
        for name,value in g.bonuses:result[name]=result.get(name,0)+value
    return result
def profile(inv,hero):
    result={}
    for g in owned(inv,hero):
        if enabled(inv,hero,g):result.update(g.profile)
    return result

@dataclass(frozen=True)
class GearCache:
    gear:Gear
    x:int
    feet:int
    def nearby(self,p):return abs(p.rect.centerx-self.x)<=45 and abs(p.rect.bottom-self.feet)<=30
    def draw(self,screen,cam_x,cam_y,claimed):
        import pygame
        x,y=self.x-round(cam_x),self.feet-round(cam_y)
        if not screen.get_rect().inflate(100,100).collidepoint(x,y):return
        d=pygame.draw
        d.ellipse(screen,(40,34,28),(x-27,y-7,54,9))
        d.rect(screen,(51,40,31),(x-26,y-30,52,30),border_radius=5)
        d.rect(screen,(97,75,43) if claimed else (136,104,59),(x-23,y-27,46,25),border_radius=4)
        for dx in (-19,14):d.rect(screen,(177,148,85),(x+dx,y-28,5,27),border_radius=2)
        if not claimed:
            d.rect(screen,(221,190,105),(x-5,y-40,10,18),border_radius=2)
            d.polygon(screen,(239,212,131),[(x,y-52),(x+8,y-44),(x,y-36),(x-8,y-44)])
        else:d.line(screen,(61,49,36),(x-23,y-30),(x+23,y-30),4)

def install(level):
    import pygame
    level["gear_caches"]=[]
    sid=level["stage_id"];ps=level["platforms"]
    for n,g in enumerate(g for g in FIELD_GEAR if g.stage==sid):
        # Equipamento que muda o combate é garantidamente acessível pela rota
        # principal; acessórios podem estar em patamares ou galerias visitáveis.
        signature=bool(g.profile) and g.id in ("h_bow","t_sword","f_fire","f_staff")
        surfaces=[(r,r.top) for r in level["ground"][1:-1] if r.h>36]
        if not signature:
            surfaces=([(r,r.top) for r,_,_ in level["ledges"] if r.w>=125]+
                      [(r,r.top) for r in ps if r.w>=200 and any(r.top==y for c in level.get("caverns",()) for y,_,_ in c["floors"])]+surfaces)
        target=level["width"]*min(.83,.36+.14*n+.09*((sid+level["seed"])%3))
        occupied=(*level["portals"],*level.get("hatches",()),*level.get("secret_doors",()),*level["chests"],*level.get("cavern_exits",()),*level.get("cavern_links",()),*level.get("springs",()),*level["gear_caches"])
        opts=[]
        for r,y in surfaces:
            for x in range(r.left+55,r.right-54,45):
                body=pygame.Rect(x-22,y-82,44,82)
                if any(body.colliderect(p) for p in ps):continue
                if not any(p.top==y and p.left<=x-22 and p.right>=x+22 for p in ps):continue
                if body.colliderect(level["camp"].inflate(100,20)):continue
                if any(abs(o.x-x)<110 and abs(o.feet-y)<60 for o in occupied):continue
                if any(abs(l.x-x)<65 and l.top-30<=y<=l.bottom+30 for l in level["ladders"]):continue
                if any(abs(q.rect.centerx-x)<115 and abs(q.rect.bottom-y)<60 for q in level.get("cavern_contacts",())):continue
                if any(abs(p.rect.centerx-x)<32 and abs(p.rect.bottom-y)<65 for p in level["pickups"]):continue
                if any(abs(x-z)<80 and abs(y-top)<60 for z,top,_ in level.get("surface_shafts",())):continue
                opts.append((abs(x-target)-(320 if not signature and r not in level["ground"] else 0),x,y))
        if opts:
            _,x,y=min(opts);level["gear_caches"].append(GearCache(g,x,y))
        else:
            # A arena final é sempre uma superfície larga, fora da zona da bandeira.
            r=level["ground"][-1];level["gear_caches"].append(GearCache(g,r.left+75+130*n,r.top))
