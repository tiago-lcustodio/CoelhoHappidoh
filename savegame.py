"""Persistência local de campanha, sem objetos Pygame nem pickle.

O ponto de retomada é o mapa. Tentativas e checkpoints físicos pertencem
à sessão; sementes, recompensas já creditadas e progresso são duráveis.
"""
from dataclasses import asdict
import json
import os
from pathlib import Path
import tempfile
from campaign import Campaign
from constants import CHARACTERS, FPS
from inventory import CONSUMABLES, EQUIPMENT, TRADE_GOODS, CATALOG
from progression import THRESHOLDS,LEGACY_THRESHOLDS,XP_CURVE,legacy_xp_to_current
from quests import QUESTS
from enemy_design import PROFILES

SCHEMA = 7
MAX_BYTES = 2_000_000
SCENES = {"intro","routes","forty","form","forte5","forte10","forte15","ending","departure","landing","coastal_victory","island","towers","citadel","finale","recruit_neria","recruit_liana"}


def default_path():
    base = (Path(os.environ.get("LOCALAPPDATA", Path.home()/"AppData"/"Local"))
            if os.name=="nt" else Path(os.environ.get("XDG_DATA_HOME",Path.home()/".local"/"share")))
    return base/"CoelhoHappidoh"/"campaign.json"


def snapshot(campaign, hero, low_effects=False, muted=False):
    p=campaign.progress;i=campaign.inventory;j=campaign.journal
    return {
        "schema": SCHEMA, "legacy_stages": sorted(campaign.legacy_stages), "classic_stages":sorted(campaign.classic_stages), "seed": campaign.seed, "focus": campaign.focus,
        "records": dict(campaign.records), "hero": hero,
        "story": {"seen":sorted(campaign.story.seen),"party":list(campaign.story._party)},
        "testing":{"all_places":campaign.testing_all_places,"all_heroes":campaign.story.testing_all_heroes},
        "progress": {"xp_curve":XP_CURVE,"xp":dict(p._xp),"claimed":{h:sorted(p._claimed[h]) for h in CHARACTERS}},
        "inventory": {"coins":i.coins,"scrolls":i.scrolls,"supplies":dict(i.supplies),"goods":dict(i.goods),
                      "equipment":{h:sorted(i.equipment[h]) for h in CHARACTERS},
                      "active":i.active,"acquired":{h:sorted(i.owned_catalog(h)) for h in CHARACTERS},
                      "disabled_gear":{h:sorted(v) for h,v in i.disabled_gear.items()},"sold_gear":i.sold_gear,"upgrades":i.upgrades,"supply_levels":i.supply_levels,"claimed":sorted(i._claimed)},
        "journal": {"tracked":getattr(campaign,"tracked_stage",None),"tracked_entry":getattr(campaign,"tracked_entry",None),"accepted":sorted(j.accepted),"completed":sorted(j.completed),
                    "facts":{str(s):sorted(v) for s,v in j.facts.items()}},
        "journey":asdict(campaign.journey),
        "settings":{"low_effects":bool(low_effects),"muted":bool(muted),"controls":getattr(campaign,"control_scheme","modern")},
    }


def integer(value,maximum=2**63-1):
    if type(value) is not int or not 0<=value<=maximum:
        raise ValueError("Número inválido no salvamento.")
    return value


def exact_keys(value,keys):
    if not isinstance(value,dict) or set(value)!=set(keys):
        raise ValueError("Campos inválidos no salvamento.")
    return value


def subset(values,allowed):
    if not isinstance(values,list) or any(v not in allowed for v in values) or len(set(values))!=len(values):
        raise ValueError("Lista inválida no salvamento.")
    return set(values)


def claims(values):
    if not isinstance(values,list) or len(values)>10000:
        raise ValueError("Lista de recompensas inválida.")
    out=set()
    for pair in values:
        if not isinstance(pair,(list,tuple)) or len(pair)!=2:
            raise ValueError("Recompensa inválida.")
        stage,event=pair
        if type(stage) is not int or stage not in QUESTS or not isinstance(event,str) or not 0<len(event)<=100:
            raise ValueError("Identificador inválido.")
        out.add((stage,event))
    if len(out)!=len(values):raise ValueError("Recompensas duplicadas.")
    return out


def restore(data):
    """Valida tudo antes de devolver uma nova campanha, sem mutar a atual."""
    if not isinstance(data,dict) or type(data.get("schema")) is not int or data["schema"] not in (1,2,3,4,5,6,SCHEMA):
        raise ValueError("Versão de salvamento incompatível.")
    c=Campaign(seed=integer(data["seed"],2**64-1))
    testing=exact_keys(data.get("testing",{"all_places":False,"all_heroes":False}),("all_places","all_heroes"))
    if any(type(v) is not bool for v in testing.values()):raise ValueError("Modo de teste inválido.")
    c.testing_all_places=testing["all_places"]
    c.story.testing_all_heroes=testing["all_heroes"]
    records=data["records"]
    if not isinstance(records,dict) or not set(records)<=set(c.nodes):
        raise ValueError("Fases inválidas.")
    for key,n in sorted(c.nodes.items(),key=lambda item:item[1].stage_id):
        if key in records:
            c.complete(key,integer(records[key]))
    focus=data["focus"]
    if focus not in c.nodes:raise ValueError("Destino inválido.")
    c.focus=focus
    story=data["story"]
    seen=subset(story["seen"],SCENES)
    if data["schema"]<6 and "finale" in seen:
        seen.remove("finale");seen.add("coastal_victory")
    party=["happidoh"]+["forty"]*("forty" in seen)+["form"]*("form" in seen)
    expected=set(party)|{h for h in ("neria","liana") if "recruit_"+h in seen}
    stored=story["party"]
    if not isinstance(stored,list) or not stored or stored[0]!="happidoh" or len(stored)!=len(expected) or set(stored)!=expected or ("form" in seen and "forty" not in seen):
        raise ValueError("Grupo inconsistente.")
    if [h for h in stored if h in ("happidoh","forty","form")]!=party:raise ValueError("Ordem do grupo inconsistente.")
    party=stored
    if data["hero"] not in (CHARACTERS if c.story.testing_all_heroes else party):raise ValueError("Herói inválido.")
    c.story._seen=seen;c.story._party=party
    def hero_keys(value,default):
        from constants import CHAR_ORDER
        if data["schema"]<7 and isinstance(value,dict) and set(value)==set(CHAR_ORDER):
            return {**value,**{h:default() for h in CHARACTERS if h not in value}}
        return exact_keys(value,CHARACTERS)
    p=data["progress"]
    curve=p.get("xp_curve",1)
    if type(curve) is not int or curve not in (1,XP_CURVE):raise ValueError("Curva de XP inválida.")
    raw={h:integer(v,(LEGACY_THRESHOLDS if curve==1 else THRESHOLDS)[-1]) for h,v in hero_keys(p["xp"],lambda:0).items()}
    c.progress._xp={h:legacy_xp_to_current(v) if curve==1 else v for h,v in raw.items()}
    c.progress._claimed={h:claims(v) for h,v in hero_keys(p["claimed"],list).items()}
    i=data["inventory"]; inv=c.inventory
    inv.coins=integer(i["coins"]);inv.scrolls=integer(i["scrolls"])
    inv.supplies={k:integer(v) for k,v in exact_keys(i["supplies"],CONSUMABLES).items()}
    inv.equipment={h:subset(v,EQUIPMENT) for h,v in hero_keys(i["equipment"],list).items()}
    if any(len({CATALOG[k].stat for k in gear})!=len(gear) for gear in inv.equipment.values()):
        raise ValueError("Equipamentos conflitantes.")
    inv._claimed=claims(i["claimed"])
    from hero_gear import select,owned,BY_ID,physical
    from crafting import MAX_RANK
    sold=hero_keys(i.get("sold_gear",{h:{} for h in CHARACTERS}),dict)
    for h,items in sold.items():
        if not isinstance(items,dict) or any(k!="weapon_personal" and (k not in BY_ID or BY_ID[k].hero!=h or not physical(BY_ID[k]) or not inv.claimed(BY_ID[k].stage,BY_ID[k].event)) for k in items):
            raise ValueError("Equipamento vendido inválido.")
        inv.sold_gear[h]={k:integer(n,MAX_RANK) for k,n in items.items()}
    inv.acquired={h:subset(v,EQUIPMENT) for h,v in hero_keys(i.get("acquired",i["equipment"]),list).items()}
    if any(not inv.equipment[h]<=inv.acquired[h] or set(inv.sold_gear[h]) & inv.acquired[h] for h in CHARACTERS):raise ValueError("Equipamento não adquirido ou vendido.")
    disabled=i.get("disabled_gear",{h:[] for h in CHARACTERS})
    inv.disabled_gear={h:subset(v,{g.id for g in owned(inv,h) if not g.profile}) for h,v in hero_keys(disabled,list).items()}
    active=i.get("active",{})
    if not isinstance(active,dict):raise ValueError("Seleção inválida.")
    for hero,slots in active.items():
        if hero not in CHARACTERS or not isinstance(slots,dict):raise ValueError("Seleção inválida.")
        for slot,item in slots.items():
            if slot not in ("primary","secondary") or not select(inv,hero,slot,item):raise ValueError("Arma indisponível.")
    from crafting import owned_keys,MAX_RANK
    upgrades=hero_keys(i.get("upgrades",{h:{} for h in CHARACTERS}),dict)
    for h,levels in upgrades.items():
        if not isinstance(levels,dict) or not set(levels)<=owned_keys(inv,h):raise ValueError("Aprimoramento inválido.")
        inv.upgrades[h]={k:integer(n,MAX_RANK) for k,n in levels.items()}
    inv.supply_levels={k:integer(n,MAX_RANK) for k,n in exact_keys(i.get("supply_levels",{k:0 for k in CONSUMABLES}),CONSUMABLES).items()}
    if data["schema"] >= 3:
        goods=i["goods"]
        if not isinstance(goods,dict) or not {"dispatch","amber","relic"}<=set(goods) or not set(goods)<=set(TRADE_GOODS):
            raise ValueError("Mercadorias inválidas.")
        inv.goods={k:integer(goods.get(k,0)) for k in TRADE_GOODS}
    j=data["journal"]; journal=c.journal
    journal.accepted=subset(j["accepted"],QUESTS)
    journal.completed=subset(j["completed"],journal.accepted)
    c.tracked_stage=j.get("tracked") if j.get("tracked") in journal.accepted else None
    pin=j.get("tracked_entry")
    c.tracked_entry=pin if isinstance(pin,list) and len(pin)==4 and pin[0] in ("Secundárias","Pessoais") and type(pin[1]) is int and pin[1] in QUESTS and isinstance(pin[2],str) and len(pin[2])<150 and pin[3] in ("",*CHARACTERS) else None
    allowed={"gallery","record:0","record:1","action:activate","action:contact"}|{"defeat:"+kind for kind in PROFILES}
    if data["schema"] < 6:
        old_stages={str(s) for s in QUESTS if s<=(20 if data["schema"]<5 else 25)}
        facts=exact_keys(j["facts"],old_stages)
        journal.facts.update({int(s):subset(v,allowed) for s,v in facts.items()})
    else:
        journal.facts={int(s):subset(v,allowed) for s,v in exact_keys(j["facts"],map(str,QUESTS)).items()}
    for s in journal.completed:
        if not all(event in journal.facts[s] for event,_ in QUESTS[s].objectives):
            from quests import LEGACY_OBJECTIVES
            if not all(event in journal.facts[s] for event,_ in LEGACY_OBJECTIVES[s]):
                raise ValueError("Missão concluída sem objetivos.")
            journal.facts[s].update(event for event,_ in QUESTS[s].objectives)
    if data["schema"] == 1:
        c.journey.legacy = True
    else:
        stats=exact_keys(data["journey"],("ticks","attempts","defeats","legacy","acknowledged"))
        for key in ("ticks","attempts","defeats"):
            setattr(c.journey,key,integer(stats[key]))
        for key in ("legacy","acknowledged"):
            if type(stats[key]) is not bool:raise ValueError("Jornada inválida.")
            setattr(c.journey,key,stats[key])
        if data["schema"] < 5 and c.journey.acknowledged:
            if "forte_ponta" not in c.records:raise ValueError("Jornada inconsistente.")
            c.journey.acknowledged=False
        if data["schema"]==5 and c.journey.acknowledged:
            if "forte_nogard" not in c.records:raise ValueError("Jornada inconsistente.")
            c.journey.acknowledged=False
        if c.journey.defeats > c.journey.attempts or (c.journey.acknowledged and not c.finished):
            raise ValueError("Jornada inconsistente.")
    if data["schema"] >= 4:
        c.legacy_stages=subset(data["legacy_stages"],QUESTS)
    else:
        c.legacy_stages={c.nodes[k].stage_id for k in c.records}
        c.legacy_stages.update(s for s,e in inv._claimed if e.startswith(("pickup:","tunnel:","enemy:","chest:")))
        c.legacy_stages.update(s for entries in c.progress._claimed.values() for s,e in entries if e.startswith(("pickup:","tunnel:","enemy:")))
        c.legacy_stages.update(s for s,facts in journal.facts.items() if facts)
    if "classic_stages" in data:
        c.classic_stages=subset(data["classic_stages"],QUESTS)
    else:
        c.classic_stages={c.nodes[k].stage_id for k in c.records}
        c.classic_stages.update(s for s,_ in inv._claimed)
        c.classic_stages.update(s for entries in c.progress._claimed.values() for s,_ in entries)
        c.classic_stages.update(s for s,facts in journal.facts.items() if facts)
        c.classic_stages.update(journal.accepted)
    if data["schema"]<5 and "forte_ponta" in c.records and c.focus=="forte_ponta":
        c.focus="partida"
    if data["schema"]<6 and "forte_nogard" in c.records and c.focus=="forte_nogard":
        c.focus="ravinas_nogard"
    settings=data["settings"]
    if not isinstance(settings,dict) or not {"low_effects","muted"}<=set(settings) or not set(settings)<={"low_effects","muted","controls"}:raise ValueError("Preferências inválidas.")
    if any(type(settings[k]) is not bool for k in ("low_effects","muted")):raise ValueError("Preferências inválidas.")
    c.control_scheme=settings.get("controls","modern")
    if c.control_scheme not in ("modern","classic"):raise ValueError("Controles inválidos.")
    return c,data["hero"],settings["low_effects"],settings["muted"]


def encode(data):
    return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")


class SaveStore:
    def __init__(self,path):
        self.path=Path(path);self.backup=self.path.with_suffix(".bak")
        self.last=None
        self.blocked=False

    def _read(self,path):
        with path.open("rb") as file:
            raw=file.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("Arquivo muito grande.")
        data=json.loads(raw)
        return restore(data),encode(data)

    def load(self):
        errors=[]
        for path in (self.path,self.backup):
            try:
                result,raw=self._read(path)
                self.last=raw if path==self.path else None
                return result,("Cópia de segurança recuperada." if path==self.backup else "Campanha recuperada.")
            except FileNotFoundError:
                continue
            except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError) as exc:
                errors.append(exc)
        self.blocked=bool(errors)
        return None,("Salvamento inválido. Pressione N para iniciar outro." if errors else "")

    @staticmethod
    def _atomic(path,raw):
        tmp=None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent,prefix=path.name+".",suffix=".tmp",delete=False) as file:
                tmp=Path(file.name)
                file.write(raw);file.flush();os.fsync(file.fileno())
            os.replace(tmp,path)
        finally:
            if tmp is not None:tmp.unlink(missing_ok=True)

    def write(self,data,replace=False,periodic=False):
        if self.blocked and not replace:raise ValueError("Salvamento protegido contra substituição.")
        raw=encode(data)
        if self.last==raw and not replace and self.path.exists():return False
        if periodic and self.last and not replace and self.path.exists():
            prior=json.loads(self.last)
            if prior.get("schema")==SCHEMA and data.get("schema")==SCHEMA:
                # O relógio muda a cada quadro. Não fazer dois fsyncs a cada
                # 2 s apenas por ele; mudanças reais continuam imediatas.
                ticks=data["journey"]["ticks"]-prior["journey"]["ticks"]
                prior["journey"]["ticks"]=data["journey"]["ticks"]
                if 0<=ticks<30*FPS and encode(prior)==raw:
                    return False
        if len(raw)>MAX_BYTES:raise ValueError("Salvamento excede o limite.")
        restore(json.loads(raw))  # não persistir dados inconsistentes
        self.path.parent.mkdir(parents=True,exist_ok=True)
        if self.path.exists():
            try:
                _,previous=self._read(self.path)
            except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):
                previous=None
            if previous is not None:self._atomic(self.backup,previous)
        self._atomic(self.path,raw)
        self.last=raw;self.blocked=False
        return True
