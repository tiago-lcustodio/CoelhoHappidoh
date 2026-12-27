"""Atlas articulado exclusivo de Liana (conceito A), em resolução 2x."""
import pygame

# (coluna, linha, largura, altura, pivô x/y), em unidades lógicas.
# As dimensões compensam a escala vertical élfica já aplicada pelo rig.
PARTS = {
    "profile": (0,0,29,27,19,23),
    "front":   (1,0,29,27,14.5,23),
    "body":    (2,0,23,33,13,15),
    "upper":   (0,1,10,17,5,2),
    "fore":    (1,1,9,19,4.5,2),
    "thigh":   (2,1,11,18,5.5,2),
    "boot":    (0,2,14,21,5,2),
    "scarf":   (1,2,23,33,20,3),
    "tail":    (2,2,16,28,11,10),
}
CELL=80

def part(atlas, name, region):
    key=("front" if region=="h_front" else "profile") if name=="head" else name.split("_")[-1]
    if key not in PARTS:return None
    col,row,w,h,px,py=PARTS[key]
    return atlas.subsurface((col*CELL,row*CELL,w*2,h*2)),(px*2,py*2)

def load(directory):
    try:
        atlas=pygame.image.load(str(directory/"liana.png"))
        if atlas.get_size()!=(CELL*3,CELL*3):return None
        return atlas.convert_alpha() if pygame.display.get_surface() is not None else atlas
    except (OSError,pygame.error):return None
