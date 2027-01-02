"""Partituras originais de Oleakia: três stems PCM sincronizados, sem dependências.

Cada região dispõe de duas frases de quatro compassos. A melodia e o
contracanto, a harmonia/baixo e a percussão são renderizados separadamente.
As partituras e os timbres são determinísticos; o jogo só mistura volumes.
"""
import array
import math
from dataclasses import dataclass
from functools import lru_cache

TAU=math.tau
LAYERS=("melody","harmony","rhythm")


@dataclass(frozen=True)
class Score:
    bpm: int
    chords: tuple  # (fundamental MIDI, qualidade)
    patterns: tuple  # índices de frase, uma por compasso
    lead: str
    support: str
    bass: str
    feel: str


# As tríades são próprias de cada compasso; as frases usam graus da escala
# relativa ao acorde, com notas longas, silêncios e respostas na segunda frase.
MAJOR=(0,2,4,5,7,9,11,12,14,16)
MINOR=(0,2,3,5,7,8,10,12,14,15)
PHRASES=(
    (4,None,5,7,6,4,2,None),
    (2,4,None,5,4,2,1,None),
    (0,None,2,4,7,None,5,4),
    (4,2,1,None,0,None,None,None),
    (7,None,6,4,5,7,None,5),
    (2,None,4,5,4,2,0,None),
    (4,5,7,9,7,None,4,2),
    (2,1,0,None,0,None,None,None),
    (0,0,2,4,0,4,5,4),
    (4,4,2,1,0,2,4,2),
    (4,None,None,2,None,0,None,None),
    (7,None,5,None,4,None,2,None),
    (0,None,2,None,4,None,7,None),
    (7,5,4,2,4,2,0,None),
)
TRACKS={
    "hub":Score(104,((48,"m"),(53,"M"),(48,"m"),(55,"M")),(0,1,2,3),"flute","lute","cello","gentle"),
    "deep_forest":Score(92,((48,"m"),(44,"M"),(53,"m"),(55,"M"),(48,"m"),(51,"M"),(53,"m"),(48,"m")),(0,10,2,3,4,5,6,7),"flute","harp","cello","gentle"),
    "meadow":Score(116,((48,"M"),(45,"m"),(53,"M"),(55,"M"),(48,"M"),(50,"m"),(55,"M"),(48,"M")),(2,0,6,3,4,1,13,7),"flute","lute","cello","dance"),
    "wetland":Score(82,((50,"m"),(46,"M"),(48,"M"),(50,"m"),(50,"m"),(43,"m"),(46,"M"),(50,"m")),(10,11,12,3,10,5,11,7),"reed","bell","cello","sparse"),
    "desert":Score(108,((50,"m"),(48,"M"),(46,"M"),(45,"M"),(50,"m"),(43,"m"),(45,"M"),(50,"m")),(0,8,1,3,4,5,13,7),"reed","lute","cello","march"),
    "ships":Score(112,((43,"M"),(48,"M"),(50,"M"),(43,"M"),(40,"m"),(48,"M"),(50,"M"),(43,"M")),(2,6,0,3,4,8,13,7),"accordion","lute","cello","dance"),
    "dark_castle":Score(88,((45,"m"),(43,"m"),(41,"M"),(40,"M"),(45,"m"),(38,"m"),(40,"M"),(45,"m")),(10,8,11,3,12,9,13,7),"horn","strings","cello","march"),
    "battle":Score(132,((45,"m"),(41,"M"),(43,"M"),(40,"M"),(45,"m"),(38,"m"),(40,"M"),(45,"m")),(8,9,8,13,9,6,8,7),"horn","strings","cello","battle"),
    "battle_coast":Score(126,((43,"m"),(48,"m"),(46,"M"),(50,"M"),(43,"m"),(46,"M"),(50,"M"),(43,"m")),(8,6,9,13,8,4,13,7),"horn","lute","cello","battle"),
    "battle_south":Score(136,((50,"m"),(46,"M"),(43,"m"),(45,"M"),(50,"m"),(48,"M"),(45,"M"),(50,"m")),(9,8,9,13,6,8,13,7),"reed","strings","cello","battle"),
    "battle_tip":Score(144,((45,"m"),(41,"M"),(38,"m"),(40,"M"),(45,"m"),(43,"m"),(40,"M"),(45,"m")),(8,9,6,13,9,8,13,7),"horn","strings","cello","battle"),
    "village":Score(100,((48,"M"),(53,"M"),(55,"M"),(48,"M")),(2,0,1,7),"accordion","harp","cello","gentle"),
    "secret":Score(76,((50,"m"),(46,"M"),(43,"m"),(50,"m")),(12,10,11,7),"bell","harp","strings","sparse"),
    "strait":Score(96,((43,"m"),(46,"M"),(48,"m"),(50,"M"),(43,"m"),(41,"m"),(50,"M"),(43,"m")),(10,4,11,3,2,5,13,7),"accordion","harp","cello","gentle"),
    "blockade":Score(124,((45,"m"),(43,"M"),(41,"M"),(40,"M"),(45,"m"),(50,"m"),(40,"M"),(45,"m")),(8,6,11,3,9,4,13,7),"reed","lute","cello","march"),
    "citadel":Score(96,((43,"m"),(46,"M"),(41,"m"),(50,"M"),(43,"m"),(48,"m"),(40,"M"),(43,"m")),(4,8,6,11,13,7,4,9),"horn","strings","cello","march"),
    "battle_citadel":Score(146,((43,"m"),(44,"M"),(46,"M"),(50,"M"),(43,"m"),(48,"m"),(40,"M"),(43,"m")),(9,13,6,8,11,4,13,7),"horn","strings","cello","battle"),
    "battle_strait":Score(140,((43,"m"),(48,"m"),(46,"M"),(50,"M"),(43,"m"),(41,"m"),(50,"M"),(43,"m")),(9,6,8,13,4,9,13,7),"horn","strings","cello","battle"),
    "green_paths":Score(110,((53,"M"),(50,"m"),(48,"M"),(55,"M"),(53,"M"),(46,"M"),(50,"m"),(53,"M")),(2,1,4,3,6,5,0,7),"flute","harp","cello","dance"),
    "coast_watch":Score(106,((48,"m"),(46,"M"),(43,"m"),(55,"M"),(48,"m"),(41,"m"),(55,"M"),(48,"m")),(10,8,2,3,11,5,9,7),"reed","lute","cello","march"),
    "island_march":Score(118,((43,"m"),(44,"M"),(46,"M"),(38,"m"),(43,"m"),(41,"m"),(50,"M"),(43,"m")),(8,10,9,11,13,8,4,7),"horn","strings","cello","march"),
    # De uma abertura melancólica a uma resolução luminosa, com 16 compassos
    # e três camadas sincronizadas no mesmo mixer das demais partituras.
    "epilogue":Score(80,((50,"m"),(46,"M"),(48,"M"),(45,"m"),(50,"m"),(43,"m"),(46,"M"),(48,"M"),
                          (53,"M"),(50,"m"),(46,"M"),(48,"M"),(53,"M"),(55,"m"),(48,"M"),(53,"M")),
                     (10,12,2,3,0,11,6,5,2,4,6,1,0,13,6,7),"flute","harp","cello","gentle"),
    "ending":Score(88,((48,"M"),(45,"m"),(53,"M"),(55,"M"),(48,"M"),(53,"M"),(55,"M"),(48,"M")),(2,10,4,3,0,6,13,7),"flute","strings","cello","gentle"),
}
# Motivos curtos reutilizados em recrutamento, início de fase e descobertas.
MOTIFS={
    "happidoh":("flute",(67,69,72,76,74,72)),
    "forty":("horn",(48,48,55,60,55,60)),
    "form":("reed",(62,65,64,69,67,65)),
    "victory":("horn",(60,64,67,72,76,79)),
    "discovery":("bell",(60,67,72,76,79)),
}
HARMONICS={
    "flute":(1,.18,.06,.025),
    "reed":(1,.32,.42,.08,.14),
    "lute":(1,.48,.26,.16,.10,.06),
    "harp":(1,.35,.10,.075),
    "strings":(1,.56,.32,.24,.14,.10),
    "cello":(1,.62,.24,.18,.09),
    "horn":(1,.47,.30,.12,.06),
    "accordion":(1,.31,.31,.18,.13,.08),
    "bell":(1,.08,.32,.10,.13),
}
PLUCKS={"lute","harp","bell"}


def hz(note):return 440*2**((note-69)/12)


@lru_cache(maxsize=24)
def wave_table(instrument):
    hs=HARMONICS[instrument]
    size=1024
    norm=sum(hs)
    return tuple(sum(a*math.sin(TAU*(i/size)*j) for j,a in enumerate(hs,1))/norm for i in range(size))


@lru_cache(maxsize=96)
def tone(instrument,note,n,rate):
    """Cache pequeno de notas, com ataque e cauda reais, vibrato e harmônicos."""
    table=wave_table(instrument)
    step=hz(note)*len(table)/rate
    pluck=instrument in PLUCKS
    attack=max(1,min(n//4,int(rate*(.008 if pluck else .045))))
    release=max(1,min(n//2,int(rate*(.075 if pluck else .10))))
    phase=0.;out=array.array("h")
    for i in range(n):
        env=min(1.,i/attack,(n-1-i)/release)
        if pluck:env*= (1-i/n)**1.5
        else:env*=.90+.10*math.sin(TAU*3.2*i/rate)
        if instrument=="bell":
            value=table[int(phase)&1023]*.80+.16*math.sin(TAU*hz(note)*2.76*i/rate)*(1-i/n)
        else:value=table[int(phase)&1023]
        out.append(int(12000*env*value))
        phase+=step*(1+.003*math.sin(TAU*5*i/rate) if not pluck else 1)
    return out


@lru_cache(maxsize=12)
def drum(kind,n,rate):
    out=array.array("h")
    for i in range(n):
        t=i/rate;u=i/n
        freq=72 if kind=="low" else 166
        value=math.sin(TAU*(freq*t-28*t*t))
        if kind!="low":value=.65*value+.35*math.sin(TAU*421*t)
        out.append(int(10000*value*min(1,i/max(1,rate*.005))*math.exp(-8*u)*(1-u)))
    return out


def add(buffer,start,signal,gain):
    stop=min(len(signal),len(buffer)-start)
    for i in range(max(0,stop)):
        buffer[start+i]+=int(signal[i]*gain)


def finish(buffer):
    # A rampa na emenda impede cliques de loop; normalização não altera
    # a relação entre stems, preservando headroom no mixer.
    n=len(buffer)
    ramp=min(128,n//2)
    for i in range(ramp):
        buffer[i]=int(buffer[i]*i/ramp)
        buffer[n-1-i]=int(buffer[n-1-i]*i/ramp)
    return array.array("h",(max(-32767,min(32767,v)) for v in buffer)).tobytes()


def stems(track,rate=22050):
    score=TRACKS[track]
    step=round(rate*30/score.bpm)
    n=step*8*len(score.chords)
    lead,harmony,rhythm=(array.array("i",[0])*n for _ in LAYERS)
    for bar,((root,quality),pattern) in enumerate(zip(score.chords,score.patterns)):
        base=bar*8*step
        scale=MAJOR if quality=="M" else MINOR
        third=scale[2]
        # Na segunda metade do epílogo, a harpa cede espaço às cordas
        # e à trompa. Mantém a mesma arquitetura de três stems.
        support="strings" if track=="epilogue" and bar>=8 else score.support
        solo="horn" if track=="epilogue" and 10<=bar<=13 else score.lead
        # Baixo expressivo e tríade arpejada, com inversões no meio da frase.
        for i,interval in ((0,0),(4,7 if bar%2 else 0)):
            add(harmony,base+i*step,tone(score.bass,root+interval,4*step,rate),.50)
        for i,interval in enumerate((0,third,7,third,12,7,third,7)):
            add(harmony,base+i*step,tone(support,root+12+interval,2*step,rate),.25 if i%2 else .33)
        for interval in (0,third,7):
            add(harmony,base,tone("strings",root+12+interval,8*step,rate),.10)
        phrase=PHRASES[pattern]
        for i,degree in enumerate(phrase):
            if degree is None:continue
            length=min(8-i,2 if i+1<8 and phrase[i+1] is None else 1)
            note=root+12+scale[degree]
            add(lead,base+i*step,tone(solo,note,length*step,rate),.88 if i%4==0 else .73)
        # Contracanto entra entre as frases, sem duplicar a linha principal.
        for i in (2,6):
            if bar%2 or score.feel=="sparse":
                add(lead,base+i*step,tone("bell" if score.feel=="sparse" else "flute",root+19+(third if i==6 else 0),2*step,rate),.20)
        accents={"gentle":(0,4),"dance":(0,3,4,6),"sparse":(0,),"march":(0,2,4,6),"battle":(0,1,2,3,4,5,6,7)}[score.feel]
        for i in accents:
            add(rhythm,base+i*step,drum("low" if i%4==0 else "tap",step,rate),.72 if i%4==0 else .40)
            if score.feel in ("march","battle") and i%4==0:
                add(rhythm,base+i*step,tone("horn",root+12,2*step,rate),.35)
    return tuple(finish(v) for v in (lead,harmony,rhythm))


def pcm(track,rate=22050):
    """Mix de referência para testes/exportação; o jogo usa os stems."""
    buffers=[array.array("h",v) for v in stems(track,rate)]
    return array.array("h",(int(a*.72+b*.75+c*.65) for a,b,c in zip(*buffers))).tobytes()


def motif(key,rate=22050):
    instrument,notes=MOTIFS[key]
    step=round(.20*rate)
    buf=array.array("i",[0])*(step*(len(notes)+2))
    for i,note in enumerate(notes):
        add(buf,i*step,tone(instrument,note,step*(3 if i==len(notes)-1 else 2),rate),.85)
        if i in (0,len(notes)-1):
            add(buf,i*step,tone("harp",note-12,2*step,rate),.32)
    return finish(buf)


def clear_render_cache():
    tone.cache_clear()
    drum.cache_clear()
