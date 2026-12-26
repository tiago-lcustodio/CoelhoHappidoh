"""Assinaturas autorais por fase: começo, miolo e desfecho.
As letras são classes de terreno; os módulos são preferências, não bloqueios.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Identity:
    label: str
    widths: tuple
    modules: tuple
    galleries: tuple

# L=clareira, M=terraço, S=patamar estreito; cada grupo ocupa um terço.
DATA=(
 ("Trilha aberta",("LLML","LMSM","MLLL"),("quiet","terraces","quiet"),(.68,)),
 ("Terraços agrícolas",("LMLM","SSML","LLMS"),("terraces","bridge","quiet"),(.44,)),
 ("Margens do rio",("LSSM","MLLM","SSML"),("bridge","quiet","lookout"),(.32,.79)),
 ("Depósitos em níveis",("MLSM","MMLS","SMLL"),("ruins","terraces","bridge"),(.24,.66)),
 ("Forte de fronteira",("LLSM","MSLM","LLML"),("quiet","ruins","bridge"),(.38,.72)),
 ("Troncos e copas",("LSMS","SSML","MMLS"),("lookout","terraces","lookout"),(.47,.83)),
 ("Cais e guinchos",("MLML","LSML","MLLM"),("bridge","quiet","terraces"),(.27,.72)),
 ("Baixios inundados",("LMLS","LLMS","SSML"),("quiet","bridge","ruins"),(.22,.56)),
 ("Estrada de patrulha",("LLLM","MSML","SSML"),("quiet","lookout","terraces"),(.49,.8)),
 ("Ancoradouros murados",("MLSS","LLMS","LMLM"),("ruins","bridge","ruins"),(.21,.61)),
 ("Bosque em desníveis",("SSML","LSSM","MSML"),("lookout","terraces","bridge"),(.22,.53,.83)),
 ("Dunas partidas",("LLLS","SSML","LMLS"),("quiet","ruins","lookout"),(.33,.6,.86)),
 ("Pequenos cais",("MLML","LLSS","MLML"),("bridge","lookout","quiet"),(.2,.51,.72)),
 ("Ruínas soterradas",("MSLS","LMLM","SSML"),("ruins","ruins","terraces"),(.16,.48,.8)),
 ("Pátios e muralhas",("LLML","MSMS","LMLL"),("quiet","ruins","bridge"),(.27,.59,.8)),
 ("Brejos e canais",("LMSM","LLLS","MSMS"),("bridge","quiet","lookout"),(.18,.45,.78)),
 ("Estaleiros",("LLMM","SMLM","LLMS"),("terraces","bridge","ruins"),(.3,.54,.86)),
 ("Falésias expostas",("SSML","MSLS","LLSM"),("lookout","terraces","quiet"),(.24,.52,.78)),
 ("Vigília costeira",("MLSM","SSML","LMLL"),("bridge","lookout","ruins"),(.18,.55,.81)),
 ("Fortaleza da ponta",("MLLL","SSMS","LMLM"),("ruins","terraces","ruins"),(.22,.48,.77)),
 ("Embarque",("LLMM","MLML","SSML"),("quiet","bridge","lookout"),(.28,.57,.83)),
 ("Conveses do estreito",("LLLL","MMMM","LMLM"),("bridge","quiet","terraces"),(.2,.5,.8)),
 ("Bloqueio naval",("MSMS","LMLM","SMML"),("quiet","bridge","ruins"),(.31,.57,.85)),
 ("Desembarque escarpado",("LSSM","SSML","LLMS"),("terraces","lookout","ruins"),(.18,.48,.76)),
 ("Fortaleza costeira",("LLMS","MSSM","MLLL"),("ruins","bridge","terraces"),(.22,.55,.84)),
 ("Abismos da ilha",("SSMS","MLSM","SSML"),("lookout","ruins","terraces"),(.2,.53,.8)),
 ("Nascentes",("LMLS","LLSM","MSML"),("bridge","quiet","ruins"),(.18,.46,.72)),
 ("Torres fechadas",("MSML","SSML","LMLM"),("terraces","ruins","bridge"),(.25,.57,.82)),
 ("Cristas ventosas",("SSML","SMSS","LMLS"),("lookout","bridge","lookout"),(.2,.48,.78)),
 ("Cidadela",("LLML","MSMS","MLLM"),("ruins","ruins","bridge"),(.23,.53,.8)),
)
IDENTITIES=tuple(Identity(*row) for row in DATA)

def identity(stage):return IDENTITIES[stage-1]
def sector(fraction):return min(2,int(max(0,fraction)*3))
def module_pool(stage,fraction):
    mood=identity(stage).modules[sector(fraction)]
    return (mood,mood,mood,"quiet","terraces","bridge","lookout")+(("ruins",) if stage>=3 else ())
