"""Elenco estável de 786. Identidade narrativa separada do papel mecânico.

A chave de papel continua em missões, comércio e eventos antigos. A identidade
individual é resolvida pelo lugar e registrada separadamente no compêndio.
"""
from dataclasses import dataclass
from hashlib import sha256

@dataclass(frozen=True)
class Person:
    key: str
    role: str
    name: str
    home: str
    age: str
    gender: str
    fur: str
    coat: str
    detail: str

PEOPLE={}
FIELD={}
STREETS={}
HOUSES={}
CIVILS={}

# IDs curtos e permanentes. Nomes originais de gameplay, não fatos já canônicos.
FIELD_DATA=(
 ("rima","rima"),("tima","tima"),("fisher","fisher"),("lookout","lookout"),
 ("refuge","refuge"),("tracker","tracker"),("dockworker","dockworker"),("healer","healer"),
 ("carrier","carrier"),("lookout","Varek Den"),("tracker","Eline Sar"),("farmer","farmer"),
 ("fisher","Belan Miro"),("carrier","Rovan Tesk"),("refuge","Sira Val"),
 ("healer","Niva Ter"),("carpenter","carpenter"),("tracker","Loran Tave"),
 ("dockworker","Darin Orl"),("lookout","Merik Venn"),("dockworker","Toren Sael"),
 ("fisher","Vela Nor"),("lookout","Arven Daro"),("tracker","Yara Fen"),
 ("carrier","Dalen Vos"),("tracker","Koren Vash"),("healer","Selen Ar"),
 ("lookout","Varen Tull"),("tracker","Maris Den"),("carrier","Boren Kall"),
)
SITE_DATA=(
 ("posto_bosque","Entreposto de Aurenval",1,False,(("merchant_forest","merchant_forest"),("tima","tima"))),
 ("tocas_bosque","Tocas do Bosque",2,False,(("rima","rima"),("farmer","Lira Sol"),("ima","ima"))),
 ("posto_leste","Entreposto dos Ancoradouros",6,False,(("merchant_east","merchant_east"),("dockworker","dockworker"))),
 ("patio_leste","Pátio dos Ancoradouros",9,False,(("fisher","Orin Val"),("healer","healer"))),
 ("posto_sul","Entreposto Meridional",11,False,(("merchant_south","merchant_south"),("tracker","Eline Sar"))),
 ("refugio_sul","Refúgio Meridional",14,False,(("refuge","Sira Val"),("carrier","Rovan Tesk"))),
 ("posto_ponta","Entreposto da Ponta",16,True,(("merchant_tip","merchant_tip"),("carpenter","carpenter"))),
 ("aldeia_ponta","Aldeia dos Estaleiros",19,True,(("carpenter","Joren Vel"),("lookout","Merik Venn"))),
 ("refugio_raizes","Refúgio das Raízes",2,False,(("rima","Rima Vel"),("healer","Mela Sar"))),
 ("posto_brejo","Entreposto dos Canais",8,False,(("merchant_east","Haren Tol"),("fisher","Ferna Mor"))),
 ("posto_arenito","Entreposto das Fendas",14,False,(("merchant_south","Tessa Var"),("tracker","Rian Kel"))),
 ("abrigo_nogard","Abrigo além das Falésias",24,True,(("refuge","Alda Sen"),("carrier","Dalen Vos"))),
 ("refugio_margens","Tocas da Margem",3,False,(("tracker","Narel Dov"),)),
 ("posto_trilhas","Entreposto dos Batedores",6,False,(("tracker","Davi Tern"),)),
 ("refugio_salgueiros","Refúgio dos Salgueiros",11,False,(("tracker","Iria Tern"),)),
 ("posto_brejos","Entreposto das Águas",16,False,(("tracker","Sora Len"),)),
 ("posto_partida","Ancoradouro Escondido",21,True,(("tracker","Taren Pel"),)),
)
CIVIL_DATA={7:("nogard_fisher","nogard_fisher"),13:("nogard_fisher","Veshari"),
 17:("nogard_carpenter","nogard_carpenter"),19:("nogard_sailor","nogard_sailor"),
 21:("nogard_fisher","Sahrek"),22:("nogard_sailor","Zarek Thal"),
 24:("nogard_keeper","nogard_keeper"),26:("nogard_carpenter","Rashven"),
 27:("nogard_keeper","Ishera"),29:("nogard_fisher","Thessari")}
# Três moradores de interior por local, com nomes próprios e histórias regionais.
HOUSE_NAMES=(
 ("Eda Nor","Tovin Mar","Miro Sel"),("Anel Vel","Varo Len","Olia Fen"),
 ("Mira Tal","Dovan Sel","Nerin Vos"),("Luma Tern","Ravel Or","Sali Nen"),
 ("Fara Il","Bren Tor","Arel Vin"),("Cira Den","Oren Dal","Vina Lor"),
 ("Zharessa","Khorven","Sireth"),("Azhara","Dreshan","Velshar"),
 ("Lena Sol","Noren Vel","Vira Sar"),("Tera Min","Sorin Del","Evan Tir"),
 ("Nara Fen","Tavel Ren","Dira Mol"),("Shavira","Keshan","Rheza"),
 ("Eli Nor","Ralven","Tina Dar"),("Nessa Vil","Dorin Fal","Ona Vell"),
 ("Sera Tol","Karin Del","Mara Tir"),("Ilen Sar","Baren Mor","Vala Ren"),
 ("Neshira","Varkesh","Sarekh"),
)
ROLE_LABELS={"merchant_forest":"Mercadora","merchant_east":"Comerciante","merchant_south":"Mercadora","merchant_tip":"Comerciante",
 "fisher":"Pescador","lookout":"Vigia","refuge":"Morador refugiado","carrier":"Carregador","healer":"Curandeira",
 "dockworker":"Trabalhador do cais","tracker":"Guia das trilhas","farmer":"Cultivadora","carpenter":"Carpinteiro",
 "nogard_fisher":"Pescadora nogard","nogard_carpenter":"Artífice nogard","nogard_keeper":"Guardião civil nogard","nogard_sailor":"Marinheiro nogard"}
BASE_NAMES={"merchant_forest":"Lessa Val","merchant_east":"Oren Vell","merchant_south":"Mara Orel","merchant_tip":"Darek Sol",
 "fisher":"Fenn Ar","lookout":"Velan Mor","refuge":"Anor Sil","carrier":"Bren Val","healer":"Lira Nen",
 "dockworker":"Doran Pell","tracker":"Taren Orel","farmer":"Celia Mor","carpenter":"Tovin Ker",
 "nogard_fisher":"Neshari","nogard_carpenter":"Kharven","nogard_keeper":"Seshara","nogard_sailor":"Varekesh"}
FURS=("tawny brown","silver grey","cream","russet","dark charcoal","warm beige","chestnut","grey taupe")
COATS=("olive green","muted slate blue","ochre brown","deep burgundy","teal green","grey brown")
AGES=("young adult","middle-aged","older adult")
DETAILS=("short swept hair","wavy hair","small braid","short cropped hair","weathered features","long swept hair")
def make(key,role,name,home):
    if key in PEOPLE:return key
    if role in ("rima","tima","ima"):return role
    digest=sha256(key.encode()).digest()
    nogard=role.startswith("nogard_")
    gender=("female" if role in ("healer","farmer","merchant_forest","merchant_south","nogard_fisher") else "male" if role in ("lookout","carrier","carpenter","nogard_carpenter","nogard_sailor") else ("female","male")[digest[0]%2])
    PEOPLE[key]=Person(key,role,BASE_NAMES.get(name,name),home,AGES[digest[1]%3],gender,
        ("copper","olive green","slate grey","bronze","sand")[digest[2]%5] if nogard else FURS[digest[2]%8],
        COATS[digest[3]%6],DETAILS[digest[4]%6])
    return key

def assigned(key,role,name,home):
    if name in ("rima","tima","ima"):return name
    if name=="Rima Vel":return "rima"
    if name==role:return make(role,role,name,home)
    existing=next((p.key for p in PEOPLE.values() if p.name==name),None)
    return existing or make(key,role,name,home)

from stage_catalog import STAGE_BY_ID
for i,(role,name) in enumerate(FIELD_DATA,1):
    FIELD[i]=assigned(f"npc_f{i:02}",role,name,STAGE_BY_ID[i].name)
for i,(site,home,anchor,marine,rows) in enumerate(SITE_DATA):
    for j,(role,name) in enumerate(rows):
        STREETS[site,role]=assigned(f"npc_s{i:02}_{j}",role,name,home)
    for j,(role,name) in enumerate(zip(("nogard_keeper","nogard_carpenter","nogard_fisher") if marine else ("healer","carpenter","carrier"),HOUSE_NAMES[i])):
        # A casa de um morador da rua pode ser a mesma residência real.
        HOUSES[site,j]=STREETS.get((site,role)) or make(f"npc_h{i:02}_{j}",role,name,home)
for stage,(role,name) in CIVIL_DATA.items():
    CIVILS[stage]=assigned(f"npc_c{stage:02}",role,name,STAGE_BY_ID[stage].name)

def field(stage):return FIELD[stage]
def street(site,role):return STREETS.get((site,role),role)
def house(site,x):return HOUSES.get((site,0 if x<600 else 1 if x<1000 else 2))
def civil(stage,role):return CIVILS.get(stage,role)
def person(key):return PEOPLE.get(key)
def role_of(key):return PEOPLE[key].role if key in PEOPLE else key
def name(key):
    from constants import CHARACTERS
    if key in CHARACTERS:return CHARACTERS[key]["name"]
    if key in PEOPLE:return PEOPLE[key].name
    from quests import NPC_NAMES
    return NPC_NAMES.get(key,"Vigia de Aurenval" if key=="vigia" else key)
def description(key):
    p=person(key)
    if not p:return "Contato conhecido durante a jornada."
    return f"{ROLE_LABELS.get(p.role,p.role)} • {p.home}. Seus testemunhos e pedidos ficam registrados no Diário."

def recruit_at(c,site,x):
    from narrative import RECRUITS
    if x>=600:return None
    for h,(where,*_) in RECRUITS.items():
        if where==site and h not in c.story.party and (h!="liana" or "form" in c.story.party):return h
    return None
