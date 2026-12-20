"""Pequenas composições originais, sintetizadas em PCM mono, sem downloads."""
import array
import math
from functools import lru_cache

# Quatro compassos de oito colcheias. -1 = pausa. Harmonia e ritmo de cada região.
# MIDI: notas de flauta/cordas; baixo em oitavas, sem amostras protegidas.
TRACKS = {
    "hub": (104,(67,-1,69,71,74,-1,71,69,67,64,-1,62,64,67,69,-1,72,-1,71,69,67,69,64,-1,62,64,67,64,62,-1,67,-1),(48,45,41,43)),
    "deep_forest": (92,(64,-1,67,69,71,-1,69,67,64,62,60,-1,62,64,67,-1,69,-1,72,71,67,64,67,-1,62,-1,64,67,64,62,64,-1),(48,45,53,43)),
    "meadow": (116,(72,76,79,-1,76,74,72,-1,69,72,76,74,72,-1,69,67,71,74,77,-1,76,74,71,-1,72,74,76,79,76,74,72,-1),(48,45,43,48)),
    "wetland": (82,(62,-1,65,-1,69,67,65,-1,60,-1,63,65,67,-1,63,-1,58,60,65,-1,67,65,60,-1,62,-1,65,67,65,-1,62,-1),(50,48,46,50)),
    "desert": (108,(62,65,67,69,-1,70,69,67,65,-1,62,65,67,65,62,-1,60,62,65,67,-1,65,67,70,69,67,65,-1,62,65,62,-1),(50,46,48,50)),
    "ships": (112,(67,67,71,74,76,74,71,-1,69,72,76,79,76,72,69,-1,66,69,74,76,74,69,66,-1,67,71,74,71,67,69,67,-1),(43,48,50,43)),
    "dark_castle": (88,(57,-1,60,-1,64,60,57,-1,55,-1,58,62,65,-1,62,-1,53,-1,57,60,65,60,57,-1,56,59,62,-1,64,59,56,-1),(45,43,41,40)),
    "battle": (140,(69,69,72,69,76,74,72,69,67,67,70,67,74,72,70,67,65,65,69,65,72,70,69,65,68,68,71,68,76,74,71,68),(45,43,41,40)),
}

def hz(note):return 440*2**((note-69)/12)

@lru_cache(maxsize=8)
def pcm(track,rate=22050):
    bpm,melody,roots=TRACKS[track]
    beat=int(rate*30/bpm)
    out=array.array("h")
    urgent=track=="battle"
    for i,note in enumerate(melody):
        root=roots[i//8]
        f=hz(note) if note>=0 else 0
        bass=hz(root+(12 if i%4==2 else 0))
        third=hz(root+7)
        for j in range(beat):
            t=j/rate;u=j/beat
            env=min(1,u/.065,(1-u)/.22)
            # Flute-like lead with a quiet harmonic; plucked accompaniment,
            # lower sustained fifth and subtle drum accents in fortress/battle.
            lead=(math.sin(math.tau*f*t)+.20*math.sin(math.tau*f*2*t))*.18*env if f else 0
            pluck=math.sin(math.tau*bass*t)*.13*env*(1-u)**1.5
            strings=math.sin(math.tau*third*t)*.064*env
            drum=math.sin(math.tau*(72*t-40*t*t))*.13*min(1,u/.025)*math.exp(-u*12) if urgent and i%2==0 else 0
            sample=int(32767*(lead+pluck+strings+drum))
            out.append(max(-32767,min(32767,sample)))
    return out.tobytes()
