"""Benchmark local reproduzível do custo de animação (sem música ou VSync).

Execute: python tools/benchmark_animation.py
Os números dependem do computador; não representam o FPS da campanha.
"""
import os
import statistics
import sys
import time
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
from assets import AssetManager


def run():
    pygame.init()
    pygame.display.set_mode((1,1))
    assets = AssetManager()
    surface = pygame.Surface((1280,720))
    kinds = ("nogard_scout","nogard_archer","nogard_guard","wolf","scorpion",
             "nogard_lancer","nogard_heavy","nogard_cavalry")
    heroes = ("happidoh","form","forty")
    samples = []
    for i in range(720):
        t=i/60
        state=("walk","idle","attack","jump")[i//45%4]
        start=time.perf_counter()
        surface.blit(assets.hero(heroes[i//240],1 if i//30%2 else -1,state,t),(0,0))
        for j,kind in enumerate(kinds):
            st=("patrol","patrol","windup","attack","retreat")[(i//60+j)%5]
            surface.blit(assets.enemy(kind,1 if (i//24+j)%2 else -1,0,st,t+j*.13),
                         (100+j*130,100))
        samples.append((time.perf_counter()-start)*1000)
    print(f"720 quadros; média {statistics.mean(samples):.3f} ms; "
          f"p95 {sorted(samples)[int(.95*len(samples))]:.3f} ms; pico {max(samples):.3f} ms")
    for name,cache in vars(assets).items():
        if hasattr(cache,"hits"):
            print(f"{name}: {cache.hits} acertos, {cache.misses} faltas, {cache.bytes/1048576:.2f} MiB")
    pygame.quit()


if __name__ == "__main__":
    run()
