"""Enquadramento de retrato compartilhado; arte pictórica local quando disponível."""
from pathlib import Path
from functools import lru_cache
import pygame
import json
from constants import CHARACTERS
from assets import get_assets
from npc_art import npc_sprite,PALETTES

CAST_ROOT=Path(__file__).parent/"art"/"portraits"/"cast"

@lru_cache(maxsize=1)
def cast_manifest():
    try:return json.loads((CAST_ROOT/"manifest.json").read_text(encoding="utf-8"))
    except (OSError,ValueError):return {}

@lru_cache(maxsize=6)
def cast_sheet(filename):
    return pygame.image.load(str(CAST_ROOT/filename)).convert()

def cast_photo(key):
    entry=cast_manifest().get(key)
    if not entry:return None
    filename,*rect=entry
    try:return cast_sheet(filename).subsurface(pygame.Rect(rect))
    except (OSError,ValueError,pygame.error):return None

@lru_cache(maxsize=160)
def bust(key,size):
    w,h=size
    path=Path(__file__).parent/"art"/"portraits"/(key+".webp")
    photo=pygame.image.load(str(path)).convert() if path.exists() else cast_photo(key)
    if photo is not None:
        pw,ph=photo.get_size()
        crop_h=min(ph,round(pw*h/w));crop_w=min(pw,round(crop_h*w/h))
        return pygame.transform.smoothscale(photo.subsurface(((pw-crop_w)//2,0,crop_w,crop_h)),size)
    if key in CHARACTERS:return get_assets().profile(key,size,closeup=True)
    if key=="vigia":
        source=pygame.image.load(str(path.parent.parent/"vigia.png")).convert_alpha()
    elif key in PALETTES or key.startswith("nogard_") or __import__("npc_cast").person(key):
        source=npc_sprite(key,(216,288),0,True)
    else:return None
    # Generic inhabitants retain their own likeness; crop their bust and
    # place it on a subdued vignette rather than enlarging full-body sprites.
    sw,sh=source.get_size()
    crop=source.subsurface((int(sw*.14),0,int(sw*.72),max(1,int(sh*.76))))
    canvas=pygame.Surface(size)
    for y in range(h):
        f=y/max(1,h-1);pygame.draw.line(canvas,(int(70-33*f),int(83-38*f),int(78-37*f)),(0,y),(w,y))
    ratio=min(w/crop.get_width(),h/crop.get_height())
    face=pygame.transform.smoothscale(crop,(max(1,int(crop.get_width()*ratio)),max(1,int(crop.get_height()*ratio))))
    canvas.blit(face,face.get_rect(midbottom=(w//2,h)))
    return canvas
