"""Animação 2D por articulações. Não conhece física, IA nem regras do jogo."""
import math
from organic_motion import organic_pose


def lerp(a, b, t):
    return a + (b - a) * t


def rotate_offset(x, y, angle):
    """Ângulo positivo anti-horário, como pygame.transform.rotate."""
    radians = math.radians(angle)
    c, s = math.cos(radians), math.sin(radians)
    return x*c + y*s, -x*s + y*c


class Rig:
    """Esqueleto hierárquico + clipes de poses locais [dx, dy, ângulo]."""

    def __init__(self, data):
        self.size = tuple(data["size"])
        self.render_scale = data.get("render_scale", 1)
        if self.render_scale not in (1, 2):
            raise ValueError("Escala do rig deve ser 1 ou 2")
        self.ground_y = data.get("ground_y")
        self.state_regions = data.get("state_regions", {})
        self.bones = data["bones"]
        self.order = data["draw_order"]
        self.clips = data["clips"]
        if len(self.size) != 2 or any(n <= 0 for n in self.size):
            raise ValueError("Tamanho inválido do rig")
        if self.ground_y is not None and not 0 < self.ground_y <= self.size[1]:
            raise ValueError("Âncora vertical fora do canvas")
        if set(self.order) != set(self.bones) or len(self.order) != len(self.bones):
            raise ValueError("Ordem de desenho deve conter cada osso uma vez")
        for name, bone in self.bones.items():
            if len(bone["offset"]) != 2 or len(bone["pivot"]) != 2:
                raise ValueError(f"Transformação inválida: {name}")
            if bone.get("parent") is not None and bone["parent"] not in self.bones:
                raise ValueError(f"Pai inexistente: {name}")
            seen = {name}
            parent = bone.get("parent")
            while parent is not None:
                if parent in seen:
                    raise ValueError("Ciclo na hierarquia do rig")
                seen.add(parent)
                parent = self.bones[parent].get("parent")
        for state, mapping in self.state_regions.items():
            if state not in self.clips or any(name not in self.bones for name in mapping):
                raise ValueError(f"Substituição de região inválida: {state}")
        if "idle" not in self.clips:
            raise ValueError("Rig exige clipe idle")
        for name, clip in self.clips.items():
            if any(b not in self.bones for b in clip.get("hide", ())):
                raise ValueError(f"Osso oculto inválido: {name}")
            duration = clip["duration"]
            frames = clip["frames"]
            if duration <= 0 or not frames or frames[0]["t"] != 0:
                raise ValueError(f"Clipe inválido: {name}")
            times = [f["t"] for f in frames]
            if times[-1] != duration or any(b <= a for a,b in zip(times,times[1:])):
                raise ValueError(f"Tempos inválidos: {name}")
            for frame in frames:
                for bone, transform in frame.get("pose", {}).items():
                    if bone not in self.bones or len(transform) != 3:
                        raise ValueError(f"Pose inválida: {name}/{bone}")

    def clip(self, state):
        return self.clips.get(state, self.clips["idle"])

    def sample_time(self, state, time_s):
        clip = self.clip(state)
        duration = clip["duration"]
        return max(0.0, time_s) % duration if clip.get("loop", False) else min(duration, max(0.0, time_s))

    def pose(self, state, time_s):
        clip = self.clip(state)
        time_s = self.sample_time(state, time_s)
        frames = clip["frames"]
        a, b = frames[0], frames[-1]
        for left, right in zip(frames, frames[1:]):
            if time_s <= right["t"]:
                a,b = left,right
                break
        t = (time_s-a["t"]) / (b["t"]-a["t"])
        local = {}
        for bone in self.bones:
            start = a.get("pose", {}).get(bone, (0,0,0))
            end = b.get("pose", {}).get(bone, (0,0,0))
            local[bone] = tuple(lerp(x,y,t) for x,y in zip(start,end))
        return organic_pose(self,state,time_s,local)

    def world_pose(self, state, time_s, local=None):
        if local is None:local = self.pose(state, time_s)
        world = {}

        def solve(name):
            if name in world:
                return world[name]
            bone = self.bones[name]
            x,y = bone["offset"]
            dx,dy,angle = local[name]
            x,y = x+dx,y+dy
            parent = bone.get("parent")
            if parent is not None:
                px,py,pa = solve(parent)
                x,y = rotate_offset(x,y,pa)
                x,y,angle = px+x,py+y,pa+angle
            world[name] = (x,y,angle)
            return world[name]

        for name in self.order:
            solve(name)
        return world


def resting_pose(hero, elapsed, facing):
    """Sequência cosmética; nunca altera a direção física nem o ataque."""
    # Intervalos diferentes por herói; a pose frontal é passagem, não destino.
    period = {"happidoh": 14.0, "forty": 16.0, "form": 15.0,"neria":14.5,"liana":16.0}[hero]
    t = max(0, elapsed) % period
    if t < 3.0:
        return facing, "idle", t
    if t < 3.8:
        return facing, "idle_front", t-3
    if t < 6.1:
        return -facing, "idle", t-3.8
    if t < 6.9:
        return facing, "idle_front", t-6.1
    if t < 9.1:
        return facing, "idle_gear", t-6.9
    return facing, "idle", t-9.1


def add_resting_clip(rig, hero):
    """Gestos de manutenção próprios do equipamento, com retorno à base."""
    from copy import deepcopy
    base = rig.clips["idle"]["frames"][0]["pose"]
    def pose(**changes):
        p = deepcopy(base)
        p.update(deepcopy(changes))
        return p
    # Happidoh inspeciona a lâmina; Form confere o lançador de dardos;
    # Forty ergue o escudo e ajeita a correia com o outro braço.
    if hero == "forty":
        raised = dict(head=[0,1,-8], near_upper=[0,0,18], near_fore=[0,0,27],
                      dagger=[0,0,-35], far_upper=[0,0,35], far_fore=[0,0,32])
        check = dict(raised, far_fore=[0,0,45], head=[0,1,-12])
    elif hero == "form":
        raised = dict(head=[0,1,-9],near_upper=[0,0,24],near_fore=[0,0,33],
                      dagger=[0,0,-25],far_upper=[0,0,29],far_fore=[0,0,32])
        check = dict(raised, near_fore=[0,0,43],far_fore=[0,0,42])
    else:
        raised = dict(head=[0,1,-10],near_upper=[0,0,24],near_fore=[0,0,38],
                      dagger=[0,0,-16],far_upper=[0,0,26],far_fore=[0,0,35])
        check = dict(raised, far_fore=[0,0,46],near_fore=[0,0,31])
    rig.clips["idle_gear"] = {"duration":2.2,"loop":False,"frames":[
        {"t":0,"pose":pose()},{"t":.45,"pose":pose(**raised)},
        {"t":.85,"pose":pose(**check)},{"t":1.25,"pose":pose(**raised)},
        {"t":1.6,"pose":pose(**check)},{"t":2.2,"pose":pose()}]}


    # Escalada: mãos alternam alcance e apoio, joelhos sobem em oposição.
    # O ciclo não é uma pose de caminhada com as mãos para cima.
    frames=[]
    for i in range(9):
        phase=2*math.pi*i/8
        step=math.cos(phase)
        near=max(0.,step);far=max(0.,-step)
        weight=1-abs(step)
        p=pose(body=[0,2*weight,3*step],head=[0,-1,-4*step],
               near_upper=[0,0,112+48*near],near_fore=[0,0,52-33*near],
               far_upper=[0,0,-112-48*far],far_fore=[0,0,-52+33*far],
               near_thigh=[0,0,8+36*far],near_boot=[0,0,-12-42*far],
               far_thigh=[0,0,-8-36*near],far_boot=[0,0,12+42*near],
               scarf=[0,0,4*step],near_ear=[0,0,5*step],far_ear=[0,0,-4*step])
        frames.append({"t":.72*i/8,"pose":p})
    rig.clips["climb"]={"duration":.72,"loop":True,"hide":["dagger"],"frames":frames}
    h = pose(near_upper=[0,0,-153], near_fore=[0,0,-15], far_upper=[0,0,150],
             far_fore=[0,0,15], near_thigh=[0,0,12], near_boot=[0,0,-16],
             far_thigh=[0,0,-12])
    h2 = deepcopy(h)
    h2.update(near_thigh=[0,0,18],far_thigh=[0,0,3],near_boot=[0,0,-22])
    rig.clips["hang"] = {"duration":1.0,"loop":True,"hide":["dagger"],"frames":[
        {"t":0,"pose":h},{"t":.5,"pose":h2},{"t":1.0,"pose":h}]}
