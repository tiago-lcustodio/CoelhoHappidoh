"""Animação 2D por articulações. Não conhece física, IA nem regras do jogo."""
import math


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
        return local

    def world_pose(self, state, time_s):
        local = self.pose(state, time_s)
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
