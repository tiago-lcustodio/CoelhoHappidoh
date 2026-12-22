"""Peças vetoriais originais dos quatro oficiais, articuladas pelo rig existente.

Os caminhos SVG usam a malha e os pivôs das peças do atlas; nenhuma mudança
na colisão, na IA ou na duração de um golpe.
"""
from functools import lru_cache
from io import BytesIO
import pygame

# Cor de tecido, luz, metal, dourado e sombra. Cada oficial tem elmo, brasão e arma próprios.
PALETTES = {
    5: ("#456346","#a4b97b","#9ba89b","#cfb778","#313e35"),
    10: ("#355872","#8ab5cc","#b0c2c8","#cfbd8b","#283d4d"),
    15: ("#783d30","#d68a50","#a9a49b","#d3a56b","#4c302b"),
    20: ("#59416b","#bd9ad2","#c0b6ca","#dec298","#352c46"),
    25: ("#215957","#80c5b3","#a4b8b7","#e0bd74","#263d43"),
    28: ("#675032","#d8ad63","#a7a9a4","#eac980","#3b352a"),
    30: ("#592a35","#d07476","#c5bfc0","#f0cf83","#35252f"),
}
CRESTS = {
    5: '<path d="M11 9 17 4 23 9 19 9 25 15 9 15 15 9Z"/>',
    10: '<path d="M5 8 Q10 3 16 8 T27 8 L27 12 Q22 7 16 12 T5 12Z M5 15 Q10 10 16 15 T27 15 V18 Q22 13 16 18 T5 18Z"/>',
    15: '<path d="M16 3 22 12 18 12 23 20 9 20 14 12 10 12Z"/>',
    20: '<path d="M16 2 20 9 28 12 20 15 16 23 12 15 4 12 12 9Z"/>',
    25: '<path d="M14 3H18V18L25 14 29 16Q16 29 3 16L7 14 14 18Z"/>',
    28: '<path d="M7 3H12V8H20V3H25V12H22V23H10V12H7Z"/>',
    30: '<path d="M4 6 11 12 16 2 21 12 28 6 25 20 7 20Z M12 23H20V26H12Z"/>',
}

@lru_cache(maxsize=32)
def part(stage, region, size):
    cloth,light,metal,gold,dark=PALETTES[stage]
    def p(path,fill,stroke="#292a30",w=".65"):
        return f'<path d="{path}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>'
    if region=="b_n_head":
        vw,vh=40,33
        # Wolf-like angular muzzle, visible cheeks and eye, four distinct helmet profiles.
        body=p("M6 12 4 6 10 4 15 9 25 7 29 5 33 10 32 16 38 21 35 26 26 29 12 28 5 22Z","#927657")
        shapes={
            5:"M4 11 6 4 12 3 17 7 26 4 32 8 35 14 24 15 22 22 11 22 10 15 4 16Z",
            10:"M3 13 3 8 8 6 15 7 15 3 21 1 27 5 31 7 36 12 35 17 21 16 19 22 8 22 9 16Z",
            15:"M3 14 4 7 10 4 17 3 25 4 33 8 37 14 34 18 34 25 27 29 15 27 12 19 5 18Z",
            25:"M3 14 8 4 15 7 20 1 25 7 34 4 37 15 28 20 32 26 21 29 12 24 7 17Z",
            28:"M3 13 5 3 12 6 15 2 24 2 27 7 35 4 38 14 29 20 30 27 20 30 11 23 6 19Z",
            30:"M2 15 3 2 10 8 15 1 20 7 25 1 31 8 37 2 38 15 31 19 32 27 22 31 12 27 8 19Z",
            20:"M3 15 1 6 7 11 10 6 11 1 17 5 21 1 25 7 31 4 35 1 34 13 38 16 29 18 26 26 20 28 12 23 9 17Z"}
        body+=p(shapes[stage],metal)+p("M5 12 14 7 28 8 34 13 20 12 16 15 5 15Z",gold)
        body+=p("M21 15 34 14 31 18 23 19Z","#27252b")+p("M26 15.5 30 15.5 29 17.5 26 17.5Z","#f1ca7e","none")
        if stage==15:body+=p("M22 20 33 19 34 25 27 28 22 26Z",dark)+p("M26 21 27 25 M30 21 31 24","none",metal)
        elif stage==10:body+=p("M7 8 2 5 7 1 14 4 17 8Z",light)
        elif stage==20:body+=p("M16 6 20 3 24 6 20 11Z",light)
    elif region=="b_n_body":
        vw,vh=38,37
        body=p("M6 4 30 4 36 13 30 26 35 34 3 34 8 26 2 12Z",cloth)
        body+=p("M9 5 29 5 32 13 27 25 11 25 6 13Z",metal)
        body+=p("M10 7 19 15 28 7 27 19 19 24 11 19Z",dark)
        body+=f'<g transform="translate(10 7) scale(.55)" fill="{gold}">{CRESTS[stage]}</g>'
        body+=p("M1 12 4 4 10 2 14 8 10 14Z",gold)+p("M25 8 29 2 35 5 37 12 28 15Z",gold)
        if stage==15:body+=p("M1 9 1 1 7 5 11 0 14 9Z",metal)+p("M25 9 29 0 33 4 38 1 37 10Z",metal)
        body+=p("M4 25 34 25 34 30 4 30Z","#47372d")+p("M15 24 23 24 23 31 15 31Z",gold)
        body+=p("M7 31 13 31 12 35 5 35Z M25 31 32 31 33 35 26 35Z",dark)
    elif region=="b_cape":
        vw,vh=32,60
        hem={5:"4 55 12 50 20 55 28 51",10:"3 53 12 58 21 52 28 55",15:"1 58 9 54 16 58 25 50",20:"2 54 9 59 16 49 23 58 30 49",25:"3 57 11 54 16 59 23 54 30 57",28:"3 55 10 55 16 60 23 53 30 55",30:"2 58 9 54 16 60 24 54 30 58"}[stage]
        body=p(f"M29 2 17 4 9 12 6 31 {hem} 27 34 31 19Z",cloth)
        body+=p("M23 6 12 27 9 51 16 30 28 8Z",dark)+p("M27 8 22 29 23 49","none",light,"1")
        body+=f'<g transform="translate(7 30) scale(.42)" fill="{gold}">{CRESTS[stage]}</g>'
    elif region=="b_n_spear":
        vw,vh=22,70
        body=p("M4 12 7 12 7 67 4 67Z","#7f6346")+p("M3 45 8 45 8 54 3 54Z",dark)
        blades={5:"M5 0 10 10 8 16 3 16 0 10Z M8 6 17 3 19 10 11 16 8 14Z",
                10:"M5 1 10 8 8 17 3 17 1 8Z M8 5 19 1 21 7 15 11 19 17 8 16Z",
                15:"M1 2 15 0 20 4 20 14 14 19 1 17Z",
                25:"M5 0 12 8 10 18 4 20 0 10Z M9 8 20 1 21 13 10 19Z",
                28:"M1 2 17 2 21 11 13 20 3 19Z",
                30:"M5 0 12 9 9 18 3 18 0 9Z M8 3 21 0 18 12 21 20 8 17Z",
                20:"M5 0 10 9 8 18 3 18 0 9Z M8 4 17 1 21 8 14 14 17 21 8 18Z"}
        body+=p(blades[stage],metal)+p("M5 3 5 15 M9 5 15 4","none","#e7ddd0",".9")
        body+=p("M3 17 9 17 9 20 3 20Z",gold)
    else:
        return None
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}" viewBox="0 0 {vw} {vh}">{body}</svg>'
    # O SDL_image do Pygame rasteriza somente estas peças e as mantém em cache.
    try:
        return pygame.image.load(BytesIO(svg.encode()),"part.svg")
    except pygame.error:
        return None
