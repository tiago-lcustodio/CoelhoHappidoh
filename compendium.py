"""Compêndio descoberto em jogo: eventos persistentes, sem mudar o formato do save."""
from dataclasses import dataclass
from constants import CHARACTERS
from stage_catalog import STAGE_BY_ID
from lore_questions import TOPICS
import re
import npc_cast

CATEGORIES=("Todos","Personagens","Bestiário","Geografia","Povos e culturas","Religiões","História")
@dataclass(frozen=True)
class Article:
    category:str
    title:str
    body:str
    portrait:str=""

TOPIC_META={
 "maelis":("Personagens","Maelis Varen"),"mira":("Personagens","Mira Olek"),
 "ima":("Personagens","Ima Olek"),"nancy":("Religiões","Nancy"),"varesh":("Religiões","Varesh"),
 "azh":("Personagens","Azhren da Primeira Escama"),"vigilia":("História","Vigília das Escamas"),
 "lastro":("Povos e culturas","Mesa do Lastro"),"uniao":("Povos e culturas","União das Tocas"),
 "olek":("Povos e culturas","Olek e Eomundus")}
BEASTS={
 "wolf":("Lobo selvagem","Fauna terrestre que investe contra viajantes. Ataques baixos exigem atenção."),
 "scorpion":("Escorpião","Criatura rasteira de terrenos secos. Evite o alcance de seu ferrão."),
 "cliff_bird":("Ave das falésias","Fauna aérea que aproveita as alturas para atacar."),
 "burrower":("Criatura escavadora","Habitante de solos e galerias; pode emergir diante do viajante."),
 "camouflage_guard":("Guarda camuflado","Combatente que esconde a presença durante a patrulha."),
 "nogard_scout":("Batedor nogard","Patrulheiro veloz, responsável por reconhecer passagens."),
 "nogard_archer":("Arqueiro nogard","Combatente que mantém distância e dispara projéteis."),
 "nogard_guard":("Guarda nogard","Soldado de proteção territorial; não representa todos os habitantes de Nogard."),
 "nogard_lancer":("Lanceiro nogard","Soldado de alcance estendido, perigoso em passagens estreitas."),
 "nogard_heavy":("Soldado pesado nogard","Combatente de maior resistência e golpes fortes."),
 "nogard_cavalry":("Cavalaria nogard","Unidade montada que utiliza o espaço para investir."),
 "nogard_boarder":("Abordador nogard","Combatente empregado em abordagens e conveses."),
 "nogard_mariner":("Marinheiro militar nogard","Tripulante armado de uma patrulha naval."),
}
from enemy_design import VARIANTS
BEASTS.update({k:(v[2],v[3]) for k,v in VARIANTS.items()})
INSPECTIONS={
 "rabbit_carving":("Escultura de madeira","Os entalhes recordam os moradores das tocas. Artesãos usam madeira local para preservar memórias familiares; a figura não é necessariamente uma imagem religiosa."),
 "shelter":("Reserva de caminho","Caixas, mantas e ferramentas ficam em abrigos dispersos para que uma única perda não comprometa todos os recursos de uma comunidade."),
 "carved_trunk":("Marcas em troncos","Entalhes de retorno ajudam guardatrilhas a reconhecer percursos mesmo depois das chuvas."),
 "tide":("Marca das marés","Estacas e marcas nas margens ajudam trabalhadores a reconhecer a variação da água e escolher onde deixar redes e cargas."),
}
def mark(c,sid,key):
    event="codex:"+key
    if not c.inventory.claimed(sid,event):c.inventory.mark(sid,event);return True
    return False

def observe_text(c,sid,text,speaker=None):
    from quests import NPC_NAMES
    if speaker in NPC_NAMES or speaker in CHARACTERS or speaker=="vigia" or npc_cast.person(speaker):mark(c,sid,"person:"+speaker)
    for key,pattern,_,_ in TOPICS:
        if re.search(pattern,text,re.I):mark(c,sid,"topic:"+key)
    for key,label in (("oleakes","oleakes"),("nogards","nogards")):
        if re.search(r"\b"+label+r"\b",text,re.I):mark(c,sid,"culture:"+key)

def encounter(c,sid,enemy):
    key=enemy.kind
    if key=="nogard_boss":mark(c,sid,"boss:"+str(sid))
    elif key in BEASTS:mark(c,sid,"beast:"+key)

def articles(c):
    from quests import NPC_NAMES,QUESTS
    from settlements import SITE_BY_ID
    from enemy_design import BOSSES
    from lore_questions import BY_ID
    claims=c.inventory._claimed
    events={e for _,e in claims}
    seen={e[6:] for e in events if e.startswith("codex:")}
    out={}
    def add(k,cat,title,body,portrait=""):out[k]=Article(cat,title,body,portrait)
    for h in c.story.party:
        add("person:"+h,"Personagens",CHARACTERS[h]["name"],"Integrante do grupo. Consulte a ficha (I) para conhecer suas técnicas e equipamentos.",h)
    if "culture:oleakes" in seen or c.inventory.claimed(1,"document:book"):
        add("morphology:oleakes","Povos e culturas","A diversidade dos oleakes",
            "Entre os oleakes há uma ampla variedade de traços físicos. Alguns têm focinho, pelagem espessa e aspecto mais próximo de um coelho; outros apresentam rosto e proporções mais humanoides, conservando as orelhas longas. São variações do mesmo povo, não espécies ou castas distintas. A aparência não determina ofício, valor ou pertencimento às comunidades.")
    # Compatibilidade com campanhas anteriores: contatos e localidades já registrados.
    for sid in c.journal.accepted:
        seen.add("person:"+npc_cast.field(sid))
    for sid,e in claims:
        if e.startswith("lore:topic:"):seen.add("topic:"+e.removeprefix("lore:topic:"))
        if e.startswith("site:") and e.endswith(":visit"):seen.add("site:"+e.split(":")[1])
        if e.startswith("testimony:"):
            role=e.split(":")[1]
            if npc_cast.person(role):seen.add("person:"+role)
            elif sid in QUESTS and QUESTS[sid].npc==role:seen.add("person:"+npc_cast.field(sid))
        if ":talk:" in e and e.startswith("site:"):
            _,site,_,role=e.split(":",3)
            seen.add("person:"+npc_cast.street(site,role))
    for key in c.completed:seen.add("stage:"+str(c.nodes[key].stage_id))
    from journal_entries import entries as journal_entries
    known_lore=[r for r in journal_entries(c) if r.category=="Lore"]
    for key,pattern,_,_ in TOPICS:
        if any(re.search(pattern,r.title+" "+r.body,re.I) for r in known_lore):seen.add("topic:"+key)
    for v in sorted(seen):
        kind,_,key=v.partition(":")
        if kind=="topic" and key in TOPIC_META:
            cat,title=TOPIC_META[key];body=BY_ID[key][1].replace("comigo","com Rima Vel")
            if "lore:topic:"+key not in events:body="Nome mencionado em um relato. Pergunte sobre este assunto para ampliar o verbete."
            pattern=next(p for k,p,_,_ in TOPICS if k==key)
            fragments=[]
            for record in known_lore:
                if record.title==BY_ID[key][0]:continue
                for sentence in re.split(r"(?<=[.!?])\s+",record.body):
                    if re.search(pattern,sentence,re.I) and len(sentence)<240 and sentence not in fragments:
                        fragments.append(sentence.strip())
                        break
                if len(fragments)>=2:break
            if fragments:body+="\n\nRegistros encontrados: "+" ".join(fragments)
            add("person:"+key if cat=="Personagens" else v,cat,title,body,key if cat=="Personagens" else "")
        elif kind=="person" and key in ("neria","liana") and key not in c.story.party:
            add(v,"Personagens",CHARACTERS[key]["name"],CHARACTERS[key]["role"]+" • "+CHARACTERS[key]["desc"],key)
        elif kind=="person" and key not in CHARACTERS:
            if "topic:"+key in seen:continue
            title=npc_cast.name(key)
            add(v,"Personagens",title,npc_cast.description(key),key)
        elif kind=="stage" and key.isdigit() and int(key) in STAGE_BY_ID:
            st=STAGE_BY_ID[int(key)];add(v,"Geografia",st.name,st.region+" — "+st.subtitle+".")
        elif kind=="site" and key in SITE_BY_ID:
            site=SITE_BY_ID[key];add(v,"Geografia",site.name,"Localidade visitada na jornada.")
        elif kind=="beast" and key in BEASTS:add(v,"Bestiário",*BEASTS[key])
        elif kind=="boss" and key.isdigit() and int(key) in BOSSES:add(v,"Bestiário",BOSSES[int(key)].name,"Comandante encontrado em uma fortificação da campanha.")
        elif kind=="inspect" and key in INSPECTIONS:add(v,"Povos e culturas",*INSPECTIONS[key])
        elif kind=="inspect" and key in ("house_book","culture"):
            from culture import culture
            for sid,e in claims:
                if e=="codex:"+v:
                    st=STAGE_BY_ID[sid];add(v+str(sid),"Povos e culturas",("Caderno • " if key=="house_book" else "Costume • ")+st.name,culture(sid)[1]+"\n\n"+culture(sid)[5])
        elif kind=="culture":
            if key=="oleakes":add(v,"Povos e culturas","Oleakes","Povo das tocas e comunidades de Oleakia, com biotipos e tradições variados.")
            elif key=="nogards":add(v,"Povos e culturas","Nogards","Povo de Nogard com cristas e feições dracônicas ou humanoides. Adultos têm estatura próxima à humana e élfica, com pequenas variações para cima, normalmente acima dos oleakes. A fisionomia não determina a altura nem o ofício.")
    return sorted(out.values(),key=lambda a:(a.category,a.title))
