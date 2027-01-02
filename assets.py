"""Gerenciador gráfico central: atlas, rigs e fallback procedural da v7."""
from collections import OrderedDict
import json
import logging
import math
from pathlib import Path

import pygame
import sprites as legacy
from animation import Rig, rotate_offset, add_resting_clip
from hero_motion import personalize_rig
from organic_motion import configure_motion
from nogard_motion import humanize_rig, FOOT_SOLDIERS
import character_art

ART_DIR = Path(__file__).resolve().parent / "art"
LOG = logging.getLogger(__name__)
FRAME_RATE = 30
WALK_FRAME_RATE = 48
ENEMY_FRAME_RATE = 24


class SurfaceCache:
    """LRU limitado por quantidade: superfícies retornadas são somente leitura."""
    def __init__(self, capacity=384, max_bytes=24*1024*1024):
        if capacity < 1:
            raise ValueError("Capacidade deve ser positiva")
        self.capacity = capacity
        self.items = OrderedDict()
        self.max_bytes = max_bytes
        self.bytes = 0
        self.hits = self.misses = 0

    def get(self, key, factory):
        if key in self.items:
            self.hits += 1
            self.items.move_to_end(key)
            return self.items[key]
        self.misses += 1
        result = factory()
        size = self.size(result)
        if size > self.max_bytes:
            return result
        self.items[key] = result
        self.bytes += size
        while len(self.items) > self.capacity or self.bytes > self.max_bytes:
            _, old = self.items.popitem(last=False)
            self.bytes -= self.size(old)
        return result

    @staticmethod
    def size(value):
        return value.get_pitch()*value.get_height() if isinstance(value,pygame.Surface) else 0


class AssetManager:
    def __init__(self, directory=None, preview=False, capacity=384):
        self.directory = Path(directory) if directory is not None else ART_DIR
        self.preview = preview
        # Orçamentos independentes: regiões e UI não expulsam quadros de ação.
        # A soma permanece limitada aos 24 MiB anteriores.
        self.cache = SurfaceCache(capacity,4*1024*1024)
        self.hero_cache = SurfaceCache(capacity,7*1024*1024)
        self.enemy_cache = SurfaceCache(capacity,11*1024*1024)
        self.part_cache = SurfaceCache(capacity,2*1024*1024)
        self.scenery_cache = SurfaceCache(128,16*1024*1024)
        self.atlas = None
        self.regions = {}
        self.rigs = {}
        self.actors = {}
        self.errors = []
        self.scenery = None
        self.scenery_regions = {}
        self._profiles = {}
        from liana_art import load
        self.liana_atlas = load(self.directory)
        self.paint_atlases = {k:character_art.load(self.directory,k) for k in (*character_art.HEROES,"nogard","fauna")}
        self._paint_pieces = {}
        self._load()
        self._load_scenery()

    def _warn(self, message):
        if message not in self.errors:
            self.errors.append(message)
            LOG.warning(message)

    def _load(self):
        try:
            data = json.loads((self.directory / "atlas.json").read_text(encoding="utf-8"))
            if data["schema"] != 1:
                raise ValueError("Versão de manifesto desconhecida")
            image = pygame.image.load(str(self.directory / data["image"]))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()
            regions = {}
            for name, coords in data["regions"].items():
                rect = pygame.Rect(coords)
                if rect.width <= 0 or rect.height <= 0 or not image.get_rect().contains(rect):
                    raise ValueError(f"Região inválida: {name}")
                regions[name] = rect
            rigs = {name: Rig(rig) for name, rig in data.get("rigs", {}).items()}
            for rig in rigs.values():
                for bone in rig.bones.values():
                    if bone["region"] not in regions:
                        raise ValueError(f"Região ausente: {bone['region']}")
                for mapping in rig.state_regions.values():
                    if any(region not in regions for region in mapping.values()):
                        raise ValueError("Região alternativa ausente")
            actors = dict(data.get("actors", {}))
            if self.preview:
                actors.update(data.get("preview_actors", {}))
            if any(rig not in rigs for rig in actors.values()):
                raise ValueError("Ator referencia rig inexistente")
            for actor, name in actors.items():
                if actor.startswith("hero:") and "near_fore" in rigs[name].bones:
                    add_resting_clip(rigs[name],actor.split(":")[1])
                    personalize_rig(rigs[name],actor.split(":")[1])
                if actor.startswith("enemy:"):
                    humanize_rig(rigs[name],actor.split(":")[1])
                if name != "prototype_oleake":
                    configure_motion(rigs[name],actor.split(":")[1])
            self.atlas, self.regions, self.rigs, self.actors = image, regions, rigs, actors
            from copy import deepcopy
            for secret,base in (("neria","happidoh"),("liana","happidoh")):
                source=actors.get("hero:"+base)
                if source:
                    rig=deepcopy(rigs[source]);rig.secret_actor=secret
                    if secret=="liana":
                        rig.order=[n for n in rig.order if n not in ("near_ear","far_ear","tail")]
                        if self.liana_atlas is not None and {"tail","scarf","dagger"} <= rig.bones.keys():
                            rig.liana_art=True
                            # Capa e aljava atrás das pernas e do tronco;
                            # conservar a articulação da adaga para o IK do arco.
                            rig.order=["scarf","tail"]+[n for n in rig.order if n!="scarf"]
                            rig.bones["tail"]["offset"]=[-10,-7]
                    rigs["secret_"+secret]=rig
                    actors["hero:"+secret]="secret_"+secret
        except (OSError, ValueError, TypeError, KeyError, AttributeError, pygame.error) as exc:
            self._warn(f"Atlas indisponível; arte procedural mantida: {exc}")

    def _load_scenery(self):
        try:
            data = json.loads((self.directory / "aurenval.json").read_text(encoding="utf-8"))
            if data["schema"] != 1:
                raise ValueError("Versão de manifesto desconhecida")
            image = pygame.image.load(str(self.directory / data["image"]))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()
            regions = {name:pygame.Rect(coords) for name,coords in data["regions"].items()}
            if any(r.width <= 0 or r.height <= 0 or not image.get_rect().contains(r)
                   for r in regions.values()):
                raise ValueError("Região de cenário inválida")
            self.scenery, self.scenery_regions = image, regions
        except (OSError, ValueError, TypeError, KeyError, pygame.error) as exc:
            self._warn(f"Cenário vetorial indisponível; cenário original mantido: {exc}")

    def scenery_region(self, name, size=None):
        if self.scenery is None or name not in self.scenery_regions:
            return None
        key = ("scenery", name, tuple(size) if size else None)
        def create():
            sprite = self.scenery.subsurface(self.scenery_regions[name]).copy()
            return pygame.transform.smoothscale(sprite,size) if size else sprite
        return self.scenery_cache.get(key,create)

    def item_icon(self, kind, size=26):
        region = "item_" + kind
        if region not in self.regions:
            return None
        return self.cache.get(("item",kind,size),lambda:
                              pygame.transform.smoothscale(self.region(region),(size,size)))

    def region(self, name):
        """Retorna área recortada do atlas, ou None quando indisponível."""
        if self.atlas is None or name not in self.regions:
            return None
        return self.cache.get(("region", name), lambda: self.atlas.subsurface(self.regions[name]).copy())

    @staticmethod
    def _facing(facing):
        return -1 if facing < 0 else 1

    def _rig_sprite(self, rig_name, facing, state, sample, boss_stage=None, weapon_style=None, bow_frame=0, native_resolution=False, phenotype=None):
        rig = self.rigs[rig_name]
        actor=getattr(rig,"secret_actor",None) or getattr(rig,"organic_actor",None)
        scale = rig.render_scale
        surf = pygame.Surface(tuple(n*scale for n in rig.size), pygame.SRCALPHA)
        # Ordem de pintura independente da ordem hierárquica.
        bow=None;weapon=None
        if actor=="neria" and self.paint_atlases.get("neria") is not None and weapon_style is None and state not in ("climb","hang","victory"):
            weapon_style="staff_melee"
        if weapon_style=="bow":
            from bow_motion import pose
            world,*bow=pose(rig,state,sample,bow_frame)
        elif weapon_style in ("sword","staff","staff_melee","staff_spin","fireball"):
            from weapon_motion import pose
            world,grip,angle=pose(rig,state,sample,weapon_style)
            weapon=(grip,angle)
        else:world = rig.world_pose(state, sample)
        # O cavaleiro segue a escala humana quando sentado, sem ampliar o
        # cavalo nem modificar o alcance da lança. A sela é a âncora.
        rider_names=("rider","rider_head","rider_leg","rider_boot","arm","forearm","spear")
        rider_scale=1.18
        hidden = rig.clip(state).get("hide", ())
        dirty = None
        foot_bottom = None
        for name in rig.order:
            if name in hidden:
                continue
            if name=="dagger" and bow is not None:continue
            if name=="dagger" and weapon_style in ("staff","staff_melee","staff_spin","fireball"):continue
            bone = rig.bones[name]
            x,y,angle = world[name]
            mounted_rider=actor=="nogard_cavalry" and name in rider_names
            if mounted_rider:
                rx,ry,_=world["rider"]
                x,y=rx+(x-rx)*rider_scale,ry+(y-ry)*rider_scale
            if name=="spear" and actor in ("nogard_scout","nogard_lancer","nogard_heavy","nogard_boss","nogard_cavalry") and (
                    state in ("idle","patrol","chase","retreat") or state.endswith("_start")):
                # Lança/maça levemente à frente no repouso, não diante
                # dos olhos. A antecipação e a trajetória do golpe não mudam.
                angle=-22+angle*.3
            region = rig.state_regions.get(state, {}).get(name, bone["region"])
            original = self.region(region)
            secret=getattr(rig,"secret_actor",None)
            custom_liana=None
            if getattr(rig,"liana_art",False):
                if name=="dagger":continue
                from liana_art import part as liana_part
                custom_liana=liana_part(self.liana_atlas,name,region)
                if custom_liana is not None:
                    original,pivot=custom_liana
                if name=="tail":
                    # Aljava presa ao cinto/correia, sem a oscilação da cauda oleake.
                    bx,by,angle=world["body"]
                    dx,dy=rotate_offset(-12,-7,angle)
                    x,y=bx+dx,by+dy
                    if bow is None:
                        from gear_art import draw
                        gx,gy=rotate_offset(-20,-7,angle)
                        draw(surf,"bow",bx+gx,by+gy,angle-23,scale)
                        extra=pygame.Rect(round((bx-46)*scale),round((by-37)*scale),70*scale,74*scale).clip(surf.get_rect())
                        dirty=extra if dirty is None else dirty.union(extra)
            painted=False
            if custom_liana is None:
                key=(actor,name,region,phenotype,boss_stage)
                if key not in self._paint_pieces:
                    piece=None
                    if actor in character_art.HEROES:
                        sheet=self.paint_atlases.get(actor)
                        if sheet is not None:
                            piece=character_art.hero_part(sheet,name,region,original,actor)
                    elif actor in ("wolf","scorpion") or region.startswith("mount_"):
                        sheet=self.paint_atlases.get("fauna")
                        if sheet is not None:
                            piece=character_art.fauna_part(sheet,name,region,original,actor)
                    elif actor and actor.startswith("nogard_"):
                        sheet=self.paint_atlases.get("nogard")
                        if sheet is not None:
                            piece=character_art.nogard_part(sheet,name,region,original,actor,phenotype,boss_stage)
                    self._paint_pieces[key]=piece
                new=self._paint_pieces[key]
                if new is not None:
                    original=new;painted=True
            if secret and custom_liana is None and not painted:
                from secret_art import part
                original=self.part_cache.get(("secret_part",secret,region,name),lambda:part(original,secret,name,region))
            if boss_stage is not None and not painted:
                from boss_art import part
                custom = part(boss_stage,region,original.get_size())
                if custom is not None:
                    original = custom
            face_variant=phenotype if name in ("head","rider_head") and region!="mount_head" else None
            if face_variant is not None and not painted:
                from nogard_art import head
                original=head(original.get_size(),face_variant,boss_stage)
            ox,oy = (v*scale for v in bone["pivot"])
            sx,sy = getattr(rig, "part_scales", {}).get(name, (1.,1.))
            if mounted_rider and name!="spear":
                sx,sy=sx*rider_scale,sy*rider_scale
            if (actor and actor.startswith("nogard_") and name in ("head","rider_head")
                    and region!="mount_head"):
                # Escala anatômica em torno do encaixe do pescoço,
                # não do centro do sprite.
                head_scale=(character_art.NOGARD_HUMANOID_HEAD_SCALE if character_art.humanoid_nogard_face(phenotype,boss_stage)
                            else character_art.NOGARD_REPTILIAN_HEAD_SCALE)
                # A correção da anatomia em pé não altera o cavaleiro.
                if mounted_rider:
                    head_scale=.48 if character_art.humanoid_nogard_face(phenotype,boss_stage) else .52
                sx*=head_scale
                sy*=head_scale
            if custom_liana is not None:
                ox,oy=pivot
                sx,sy=1.,1.
            if (sx,sy) != (1.,1.):
                w,h = original.get_size()
                size = (max(1, round(w*sx)), max(1, round(h*sy)))
                original = self.part_cache.get(("body_part",rig_name,region,name if painted else None,face_variant,boss_stage,size),
                    lambda: pygame.transform.smoothscale(original,size))
                ox,oy = ox*size[0]/w, oy*size[1]/h
            # Rotação inteira em graus: diferença subpixel para as peças,
            # e muito mais reutilização entre quadros/atores.
            angle = round(angle/2)*2 if getattr(rig,"organic_actor",None) and getattr(rig,"organic_actor",None) not in ("happidoh","form","forty") else round(angle)
            rotated = self.part_cache.get(("rot",secret,boss_stage,face_variant,region,(actor,name) if painted else name if custom_liana else None,original.get_size(),angle),
                lambda: pygame.transform.rotate(original,angle))
            # A rotação ocorre ao redor do centro da superfície. Corrigir para
            # o pivô definido pelo artista (ombro, joelho, orelha etc).
            dx,dy = rotate_offset(original.get_width()/2-ox, original.get_height()/2-oy, angle)
            dest = rotated.get_rect(center=(round(x*scale+dx),round(y*scale+dy)))
            if (custom_liana is not None or (painted and actor in character_art.HEROES)) and name.endswith("_boot") and state in (
                    "idle","idle_front","idle_gear","walk","crouch","crouch_walk","attack","block"):
                # A bota tem ponta humana, diferente da pata oleake. Corrigir
                # a ultrapassagem visual do chão sem deslocar o corpo físico.
                sole=dest.top+rotated.get_bounding_rect().bottom
                dest.y-=max(0,sole-round(rig.ground_y*scale))
            if actor in FOOT_SOLDIERS and name.endswith("_boot"):
                sole=dest.top+rotated.get_bounding_rect().bottom
                foot_bottom=sole if foot_bottom is None else max(foot_bottom,sole)
            rect = surf.blit(rotated, dest)
            if rect.w and rect.h:
                dirty = rect.copy() if dirty is None else dirty.union(rect)
            if name=="far_fore" and bow is not None:
                from gear_art import archer_bow
                archer_bow(surf,*bow,scale)
                gx,gy=bow[0]
                extra=pygame.Rect(round((gx-45)*scale),round((gy-35)*scale),90*scale,70*scale).clip(surf.get_rect())
                dirty=extra if dirty is None else dirty.union(extra)
            if name=="far_fore" and weapon is not None:
                from gear_art import draw
                (gx,gy),wa=weapon
                draw(surf,weapon_style,gx,gy,wa,scale)
                extra=pygame.Rect(round((gx-45)*scale),round((gy-45)*scale),90*scale,90*scale).clip(surf.get_rect())
                dirty=extra if dirty is None else dirty.union(extra)
        if foot_bottom is not None and not state.startswith(("jump","fall")):
            # Todo o rig acompanha o apoio pintado, sem deslocar peças
            # isoladamente, sem afundar botas no cenário ou mover a hitbox.
            delta=foot_bottom-round(rig.ground_y*scale)
            # No ciclo de caminhada a sola pintada deve tocar o piso,
            # inclusive quando o desenho da ponta da bota é mais curto.
            lift=delta if state in ("patrol","chase","retreat","guard_walk") else max(0,delta)
            if lift:
                adjusted=pygame.Surface(surf.get_size(),pygame.SRCALPHA)
                adjusted.blit(surf,(0,-lift))
                surf=adjusted
                if dirty is not None:dirty=dirty.move(0,-lift).clip(surf.get_rect())
        if scale != 1 and not native_resolution:
            # Reduz apenas a região ocupada (alinhada a pixels lógicos).
            # A superfície final conserva dimensões e âncora do rig.
            result = pygame.Surface(rig.size,pygame.SRCALPHA)
            if dirty is not None:
                x,y = dirty.left//scale*scale,dirty.top//scale*scale
                right = min(surf.get_width(),math.ceil(dirty.right/scale)*scale)
                bottom = min(surf.get_height(),math.ceil(dirty.bottom/scale)*scale)
                crop = surf.subsurface((x,y,right-x,bottom-y))
                result.blit(pygame.transform.smoothscale(crop,
                    ((right-x)//scale,(bottom-y)//scale)),(x//scale,y//scale))
            surf = result
        if getattr(rig,"secret_actor",None)=="liana":
            surf=pygame.transform.smoothscale(surf,(surf.get_width(),round(surf.get_height()*1.32)))
        return pygame.transform.flip(surf, True, False) if facing < 0 else surf

    def _cached_rig(self,cache,rig_name,facing,state,frame,rate,boss_stage=None,phenotype=None):
        key=("frame",rig_name,boss_stage,phenotype,state,frame,rate)
        def canonical():
            return cache.get(key,lambda:self._rig_sprite(rig_name,1,state,frame/rate,boss_stage,phenotype=phenotype))
        if facing < 0:
            return cache.get(("mirror",key),lambda:pygame.transform.flip(canonical(),True,False))
        return canonical()

    def _legacy_time(self, state, time_s):
        if state in ("jump", "fall", "attack", "crouch", "dash"):
            return 0
        # Aproximadamente cinco ciclos de caminhada; demais poses preservam
        # respiração/piscadas por uma janela longa, sem cache infinito.
        duration = 10*math.pi/11.2 if state == "walk" else 12.0
        return int((max(0.0, time_s) % duration)*FRAME_RATE)

    @staticmethod
    def _hero_frame_rate(state):
        return WALK_FRAME_RATE if state=="walk" else FRAME_RATE

    def _hero_key(self, char_id, facing, state, time_s, state_t):
        facing = self._facing(facing)
        rig_name = self.actors.get("hero:"+char_id)
        if rig_name is not None:
            rig = self.rigs[rig_name]
            if state not in rig.clips:
                state = {"crouch_walk":"crouch","guard_walk":"block","land":"idle"}.get(state, "walk" if state.endswith("_start") else "idle")
            t = rig.sample_time(state, state_t if state_t is not None else time_s)
            rate=self._hero_frame_rate(state)
            frame = round(t*rate/2)*2 if state.startswith("idle") else round(t*rate)
            return ("rig", rig_name, facing, state, frame)
        state = {"crouch_walk":"crouch","guard_walk":"block","land":"idle"}.get(state,state)
        if state.endswith("_start"): state = "walk"
        if "_stop_" in state: state = "idle"
        return ("hero", char_id, facing, state, self._legacy_time(state, state_t if state=="climb" and state_t is not None else time_s))

    def hero(self, char_id, facing=1, state="idle", time_s=0.0, state_t=None):
        if state=="climb":
            rig=self.rigs.get(self.actors.get("hero:"+char_id))
            duration=rig.clip("climb")["duration"] if rig else .56
            phase=(max(0.,state_t if state_t is not None else time_s)/duration)%1
            return self.climb_hero(char_id,phase,facing)
        key = self._hero_key(char_id, facing, state, time_s, state_t)
        kind, name, facing, state, frame = key
        if kind == "rig":
            return self._cached_rig(self.hero_cache,name,facing,state,frame,self._hero_frame_rate(state))
        return self.cache.get(key, lambda: legacy.make_oleake_sprite(name, facing, state, frame/FRAME_RATE))

    def armed_hero(self,char_id,facing,state,time_s,state_t,style,bow_frame=0):
        if style=="bow" and state in ("idle_front","idle_gear"):state="idle"
        key=self._hero_key(char_id,facing,state,time_s,state_t)
        kind,name,facing,state,frame=key
        if kind!="rig" or state in ("climb","hang"):return self.hero(char_id,facing,state,time_s,state_t)
        k=("armed",name,state,frame,style,bow_frame if style=="bow" else 0)
        def canonical():return self.hero_cache.get(k,lambda:self._rig_sprite(name,1,state,frame/self._hero_frame_rate(state),weapon_style=style,bow_frame=bow_frame))
        return self.hero_cache.get(("mirror",k),lambda:pygame.transform.flip(canonical(),True,False)) if facing<0 else canonical()

    def bow_origin(self, char_id, facing, state, time_s, state_t, bow_frame):
        from bow_motion import pose,LOW_SHOT_OFFSET
        name=self.actors.get("hero:"+char_id)
        if not name:return facing*24,-LOW_SHOT_OFFSET if state in ("crouch","crouch_walk") else -40
        _,name,_,state,frame=self._hero_key(char_id,facing,state,time_s,state_t)
        rig=self.rigs[name]
        _,grip,*_=pose(rig,state,frame/self._hero_frame_rate(state),bow_frame)
        return facing*(grip[0]-rig.size[0]/2+5),(grip[1]-rig.ground_y)*(1.32 if char_id=="liana" else 1.)

    def climb_hero(self,char_id,phase,facing=1,top_clearance=None):
        from climb_art import render
        rig=self.rigs.get(self.actors.get("hero:"+char_id))
        # 36 posições cobrem dois degraus sem crescimento ilimitado do cache.
        frame=round((phase%1)*36)%36
        size=rig.size if rig else (112,98)
        ground=(rig.ground_y or 90) if rig else 90
        # Cinco níveis de aproximação ao corrimão superior.
        cap=None if top_clearance is None or top_clearance>=42 else max(0,round(top_clearance/9)*9)
        key=("climb_rear",char_id,frame,size,cap)
        def create():
            if char_id=="liana" and rig:
                # A altura maior fica no tronco, não na distância dos degraus.
                return render(char_id,frame/36,(size[0],round(size[1]*1.32)),round(ground*1.32),cap)
            return render(char_id,frame/36,size,ground,cap,self.directory)
        def canonical():return self.hero_cache.get(key,create)
        return self.hero_cache.get(("mirror",key),lambda:pygame.transform.flip(canonical(),True,False)) if facing<0 else canonical()

    def scaled_hero(self, char_id, facing, state, time_s, size):
        key = self._hero_key(char_id, facing, state, time_s, None)
        def create():
            sprite = self.hero(char_id, facing, state, time_s)
            # A margem das poses de jogo não deve reduzir a silhueta na seleção.
            if self.hero_ground_y(char_id) != 90:
                bounds = sprite.get_bounding_rect()
                if bounds.w and bounds.h:
                    sprite = sprite.subsurface(bounds)
                    ratio = min((size[0]-8)/bounds.w, (size[1]-8)/bounds.h)
                    fitted = pygame.transform.smoothscale(sprite, (max(1, round(bounds.w*ratio)),
                                                                  max(1, round(bounds.h*ratio))))
                    result = pygame.Surface(size, pygame.SRCALPHA)
                    result.blit(fitted, fitted.get_rect(center=(size[0]//2, size[1]//2)))
                    return result
            return pygame.transform.smoothscale(sprite, size)
        return self.cache.get(("scaled", key, tuple(size)), create)

    def gait_time(self,actor,state,phase,kind="hero"):
        name=self.actors.get(kind+":"+actor)
        if name is None:
            return phase*.56
        return self.rigs[name].clip(state)["duration"]*(phase%1)

    def hero_ground_y(self, char_id):
        rig_name = self.actors.get("hero:"+char_id)
        ground=(self.rigs[rig_name].ground_y or 90) if rig_name else 90
        return round(ground*1.32) if char_id=="liana" and rig_name else ground

    def profile(self, char_id, size, closeup=False):
        """Retrato local do personagem, sem deformação; fallback para o sprite."""
        size = tuple(size)
        if char_id not in self._profiles:
            try:
                path = self.directory / "portraits" / (char_id + ".webp")
                source = pygame.image.load(str(path))
                if pygame.display.get_surface() is not None:
                    source = source.convert()
                # Cópia moderada em RAM, suficiente para os painéis.
                ratio = min(1.0, 600 / source.get_height())
                self._profiles[char_id] = pygame.transform.smoothscale(
                    source, (round(source.get_width()*ratio), round(source.get_height()*ratio)))
            except (OSError, pygame.error):
                self._profiles[char_id] = None
        source = self._profiles[char_id]
        if source is None:
            if closeup and size[0] == size[1]:
                return self._sprite_portrait(char_id, size[0])
            return self.scaled_hero(char_id, 1, "idle_front", 0, size)
        def create():
            photo = source
            if closeup:
                # Rosto e orelhas na metade superior; os originais ficam intactos.
                w,h = source.get_size()
                aspect = size[0] / size[1]
                crop_h = min(h, round(w / aspect))
                crop_w = min(w, round(crop_h * aspect))
                photo = source.subsurface(((w-crop_w)//2, 0, crop_w, crop_h))
            ratio = min(size[0]/photo.get_width(), size[1]/photo.get_height())
            fitted = pygame.transform.smoothscale(photo, (max(1, round(photo.get_width()*ratio)),
                                                         max(1, round(photo.get_height()*ratio))))
            result = pygame.Surface(size, pygame.SRCALPHA)
            result.blit(fitted, fitted.get_rect(center=result.get_rect().center))
            return result
        return self.cache.get(("profile",char_id,size,closeup),create)

    def portrait(self, char_id, size=52):
        return self.profile(char_id, (size,size), closeup=True)

    def _sprite_portrait(self, char_id, size=52):
        key = ("portrait", char_id, size)
        def create():
            sprite = self.hero(char_id, state="idle_front")
            # Enquadramento histórico das artes legadas; demonstração usa cabeça central.
            crop = ((sprite.get_width()//2-26, self.hero_ground_y(char_id)-89, 52, 52)
                    if "hero:"+char_id in self.actors else (20,0,52,52))
            return pygame.transform.smoothscale(sprite.subsurface(crop), (size,size))
        return self.cache.get(key, create)

    def enemy_ground_y(self, kind):
        rig_name = self.actors.get("enemy:"+kind)
        return self.rigs[rig_name].ground_y if rig_name else None

    def _enemy_frame(self,rig,state,time_s):
        # Uma quantidade fixa de fases de apoio evita que marchas lentas
        # lotem o cache; clipes idênticos compartilham a mesma chave.
        if state in ("patrol","chase","retreat","guard_walk"):
            if rig.clip(state) is rig.clip("patrol"):
                state="patrol"
            duration=rig.clip(state)["duration"]
            samples=24 if getattr(rig,"organic_actor",None) in FOOT_SOLDIERS else 14
            rate=samples/duration
            return state,round(rig.sample_time(state,time_s)*rate)%samples,rate
        return state,round(rig.sample_time(state,time_s)*ENEMY_FRAME_RATE),ENEMY_FRAME_RATE

    def boss(self,stage,facing,state,time_s,phenotype=None):
        rig_name=self.actors.get("enemy:nogard_boss")
        if rig_name is None:
            return self.enemy("nogard_boss",facing,0,state,time_s)
        rig=self.rigs[rig_name]
        state = state if state in rig.clips else "idle"
        state,frame,rate=self._enemy_frame(rig,state,time_s)
        return self._cached_rig(self.enemy_cache,rig_name,self._facing(facing),state,frame,rate,stage,phenotype)

    def enemy(self, kind, facing=-1, frame=0, ai_state="patrol", state_t=None, phenotype=None):
        rig_name = self.actors.get("enemy:"+kind)
        if rig_name is not None:
            rig = self.rigs[rig_name]
            state = ai_state if ai_state in rig.clips else "idle"
            state,frame,rate=self._enemy_frame(rig,state,state_t if state_t is not None else frame/6)
            return self._cached_rig(self.enemy_cache,rig_name,self._facing(facing),state,frame,rate,phenotype=phenotype)
        key = ("enemy", kind, self._facing(facing), int(frame)%2, ai_state)
        return self.cache.get(key, lambda: legacy.make_enemy_sprite(*key[1:]))


_manager = None


def configure_assets(preview=False):
    global _manager
    _manager = AssetManager(preview=preview)
    return _manager


def get_assets():
    global _manager
    if _manager is None:
        _manager = AssetManager()
    return _manager


# Fachada compatível com chamadas antigas.
def make_oleake_sprite(char_id, facing=1, state="idle", anim_t=0.0, state_t=None):
    return get_assets().hero(char_id, facing, state, anim_t, state_t)


def make_enemy_sprite(kind, facing=-1, frame=0, ai_state="patrol", state_t=None, phenotype=None):
    return get_assets().enemy(kind, facing, frame, ai_state, state_t, phenotype)


def make_portrait(char_id, size=52):
    return get_assets().portrait(char_id, size)
