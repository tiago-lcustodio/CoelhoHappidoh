"""Empacota folhas de arte autorizadas em texturas compactas para o jogo.

Uso: python tools/pack_character_art.py <chave> <folha.png>
As folhas originais ficam intactas. Componentes conectados preservam as bordas
de peças que não obedecem exatamente à grade do esboço.
"""
from pathlib import Path
import argparse
import pygame

def pack(images,columns,rows,cell,dest):
    result=pygame.Surface((columns*cell[0],rows*cell[1]),pygame.SRCALPHA)
    for i,im in enumerate(images):
        ratio=min((cell[0]-4)/im.get_width(),(cell[1]-4)/im.get_height())
        fitted=pygame.transform.smoothscale(im,(round(im.get_width()*ratio),round(im.get_height()*ratio)))
        container=pygame.Rect(i%columns*cell[0],i//columns*cell[1],*cell)
        result.blit(fitted,fitted.get_rect(center=container.center))
    pygame.image.save(result,str(dest))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("key",choices=("happidoh","forty","form","neria","nogard","oleake_civilians","nogard_civilians","rear","fauna","nogard_special","oleake_variants"))
    p.add_argument("source",type=Path);a=p.parse_args()
    cols,rows=(3,3) if a.key in ("happidoh","forty","form","neria") else (4,2) if a.key=="rear" else (2,2) if a.key=="nogard_special" else (4,4)
    sheet=pygame.image.load(str(a.source))
    components=[r for r in pygame.mask.from_surface(sheet,45).get_bounding_rects()
                if r.width*r.height>2000]
    if len(components)!=cols*rows:raise ValueError(f"Esperava {cols*rows} peças; encontrei {len(components)}")
    components.sort(key=lambda r:r.centery)
    parts=[]
    for offset in range(0,len(components),cols):
        for rect in sorted(components[offset:offset+cols],key=lambda r:r.centerx):
            rect=rect.inflate(4,4).clip(sheet.get_rect())
            parts.append(sheet.subsurface(rect))
    dest=Path(__file__).resolve().parents[1]/"art"
    if a.key=="nogard":
        pack(parts[:12],4,3,(80,80),dest/"paint_nogard.png")
        pack(parts[12:],4,1,(88,128),dest/"paint_nogard_roles.png")
    else:
        cell=(88,128) if a.key.endswith("civilians") or a.key in ("nogard_special","oleake_variants") else (80,80)
        pack(parts,cols,rows,cell,dest/f"paint_{a.key}.png")
if __name__=="__main__":main()
