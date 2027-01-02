"""Diagnóstico reproduzível, não uma homologação de gameplay.

python balance_report.py --seeds 5
Mostra o nível de entrada estimado em rota mínima e a resistência mediana
dos inimigos não chefes. As hipóteses de combate não simulam habilidade,
atalhos, perdas, cooperação nem escolhas de equipamentos.
"""
import argparse
import math
from statistics import median
from constants import HERO_ORDER
from levels import build_level
from progression import level_for_xp,hero_stats
from quests import QUESTS
from stage_catalog import recommended_level

SKIPPED={3,8,13,18}
def route_report(seeds=(786,123,456,789,1001)):
    rush=standard=explore=0
    for stage in range(1,31):
        counts=[];normal_xp=[];boss_xp=[];extra_xp=[];hp=[];damage=[]
        for seed in seeds:
            level=build_level(stage,seed)
            foes=[e for e in level["enemies"] if e.kind!="nogard_boss"]
            bosses=[e for e in level["enemies"] if e.kind=="nogard_boss"]
            counts.append(len(foes))
            normal_xp.append(sum(max(5,e.pts//10) for e in foes))
            boss_xp.append(sum(max(5,e.pts//10) for e in bosses))
            extra_xp.append(20*len(level["chests"])+30*len(level["gear_caches"])+QUESTS[stage].xp+50)
            hp.append(median(e.max_hp for e in foes))
            damage.append(median(e.dmg for e in foes))
        n,b,x=map(lambda seq:round(median(seq)),(normal_xp,boss_xp,extra_xp))
        mh,md=round(median(hp)),round(median(damage))
        rec=recommended_level(stage)
        # Sem equipamento, nem combos ou ataques especiais: referência conservadora.
        hits={h:math.ceil(mh/hero_stats(h,rec)["attack_dmg"]) for h in HERO_ORDER}
        yield dict(stage=stage,recommended=rec,rush=level_for_xp(rush),standard=level_for_xp(standard),
                   explore=level_for_xp(explore),foes=round(median(counts)),median_hp=mh,median_damage=md,hits=hits)
        if stage not in SKIPPED:
            rush+=round(n*.40)+b+135
            standard+=round(n*.65)+b+180
        explore+=n+b+100+x

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds",type=int,default=5)
    args=parser.parse_args()
    if args.seeds<1:parser.error("Use pelo menos uma semente.")
    seeds=tuple(786+123*i for i in range(args.seeds))
    print("Fase | Nv rec | Rápido | Normal | Explora | HP | Dano | Golpes sem equipamento (H/Fo/Fm/N/L)")
    for r in route_report(seeds):
        cols=[r[k] for k in ("stage","recommended","rush","standard","explore","median_hp","median_damage")]
        print(" | ".join(map(str,cols))+" | "+"/".join(str(r["hits"][h]) for h in HERO_ORDER))
if __name__=="__main__":main()
