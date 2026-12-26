"""Animation helpers: easing, gait cycles, camera, lip-sync lookup."""
import json
import math
import os
import numpy as np
import bpy
from mathutils import Vector, Matrix
from .script import FPS

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_v = None


def ease(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)


def K(t, *keys):
    """Smooth keyframe interpolation: K(t, (0, a), (1.5, b), ...) for scalars or vectors."""
    if t <= keys[0][0]: return np.array(keys[0][1], float) if np.ndim(keys[0][1]) else keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b: k = ease((t - a) / (b - a)); r = np.array(va, float) * (1 - k) + np.array(vb, float) * k; return r if np.ndim(va) else float(r)
    return np.array(keys[-1][1], float) if np.ndim(keys[-1][1]) else keys[-1][1]


def lin(t, a, b, va, vb): k = min(1, max(0, (t - a) / (b - a))); return np.array(va, float) * (1 - k) + np.array(vb, float) * k


def mouth(who, g, base=None):
    """Viseme weights for a speaker at global time g, blended on top of an expression."""
    global _v
    if _v is None: _v = json.load(open(os.path.join(HERE, "build", "voice", "visemes.json")))
    m = dict(base or {})
    for d in _v.values():
        k = (g - d["start"]) * FPS
        if d["who"] == who and 0 <= k < len(d["frames"]) - 1:
            i = int(k); f = k - i; a = np.array(d["frames"][i]) * (1 - f) + np.array(d["frames"][i + 1]) * f; tot = min(1., a.max() * 1.2)
            for n in m: m[n] *= 1 - .45 * tot
            for n, x in zip(("AA", "EE", "OO"), a): m[n] = m.get(n, 0) + float(x)
    return m


def blink(t, seed=0):
    """Natural blink pattern."""
    ph = (t + seed * 1.37) % 3.1; return max(0., 1 - abs(ph - .12) / .10) if ph < .25 else 0.


def walk(ch, dist, step=.52, side=1., lift=.085):
    """Walk pose from distance travelled: planted feet, hip sway, counter-swinging arms."""
    ph = (dist / (2 * step)) % 1; P = {}; d = .60
    for s, o in (("L", 0.), ("R", .5)):
        p = (ph + o) % 1
        if p < d: u = p / d; y = (-.5 + u) * 2 * step * d; z = 0; pit = -.32 * max(0, 1 - u * 5) + .75 * max(0, (u - .72) / .28) ** 1.5; z = .055 * max(0, (u - .72) / .28) ** 1.5
        else: u = (p - d) / (1 - d); k = ease(u); y = (.5 - k) * 2 * step * d; z = lift * math.sin(math.pi * u) + .055 * (1 - u) ** 2; pit = .75 * (1 - u) ** 1.2 - .32 * u ** 2
        P["foot" + s] = (0, y, z, pit)
        x = 1 if s == "L" else -1; h = ch.rest_hand(s); sw = math.cos(2 * math.pi * (ph + o)); amp = step * .34 * side; P["hand" + s] = h + np.array([0, sw * amp - .02, .045 * abs(sw) + .012])
    c = 2 * math.pi * ph; P["hips"] = (.012 * math.sin(c), 0, -.020 - .012 * math.cos(2 * c)); P["hips_r"] = (.02, .035 * math.sin(c), .10 * math.cos(c)); P["spine"] = (.03, 0, -.08 * math.cos(c)); P["chest"] = (.0, -.03 * math.sin(c), -.10 * math.cos(c)); P["head"] = (0, .0, .06 * math.cos(c)); return P


def run(ch, dist, step=.80, lean=.24):
    ph = (dist / (2 * step)) % 1; P = {}; d = .36; sc = ch.p["hip"] / .70
    for s, o in (("L", 0.), ("R", .5)):
        p = (ph + o) % 1
        if p < d: u = p / d; y = (-.5 + u) * 2 * step * d; z = .07 * sc * max(0, (u - .6) / .4); pit = -.15 * (1 - u) + 1.0 * max(0, (u - .55) / .45)
        else: u = (p - d) / (1 - d); y = step * d * (1 - 2 * ease(u)) + .06 * math.sin(math.pi * u); z = (.30 * math.sin(math.pi * u ** .75) + .07 * (1 - u)) * sc; pit = 1.0 + .5 * math.sin(math.pi * u) - 1.2 * u ** 1.5
        P["foot" + s] = (0, y, z, pit); x = 1 if s == "L" else -1; sw = math.cos(2 * math.pi * (ph + o)); sh = ch.j["shoulder"]; P["hand" + s] = np.array([x * (sh[0] + .03 - .06 * (sw < 0) * abs(sw)), -.12 + .20 * sw, sh[2] - .20 + .10 * max(0, -sw)]) * 1.0
    c = 2 * math.pi * ph; P["hips"] = (0, -.02, -.055 * sc + .035 * sc * math.sin(2 * c + .6)); P["hips_r"] = (lean * .5, 0, .16 * math.cos(c)); P["spine"] = (lean * .4, 0, -.12 * math.cos(c)); P["chest"] = (lean * .4, 0, -.18 * math.cos(c)); P["head"] = (-lean * .9, 0, .12 * math.cos(c)); P["curlL"] = P["curlR"] = .85; return P


class Cam:
    def __init__(s, coll, lens=35):
        s.d = bpy.data.cameras.new("Camera"); s.o = bpy.data.objects.new("Camera", s.d); coll.objects.link(s.o); bpy.context.scene.camera = s.o; s.d.sensor_width = 36; s.d.clip_start = .01; s.d.clip_end = 500; s.d.lens = lens; s.d.dof.use_dof = True

    def set(s, f, loc, tgt, lens=None, focus=None, fstop=2.8, roll=0., shake=0.):
        """focus: distance, or a world point. shake: handheld amplitude (m)."""
        t = f / FPS; n = lambda a, b: math.sin(t * a * 6.283 + b) * .6 + math.sin(t * a * 2.17 * 6.283 + b * 2) * .4; loc = Vector(loc); tgt = Vector(tgt); k = (tgt - loc).length; am = .0025 * min(k, 6) + shake
        loc += Vector((n(.31, 1), n(.27, 2), n(.35, 3))) * am * .6; tgt += Vector((n(.41, 4), n(.33, 5), n(.45, 6))) * am; q = (tgt - loc).to_track_quat("-Z", "Y"); q = q @ Matrix.Rotation(roll, 3, "Z").to_quaternion(); s.o.rotation_mode = "QUATERNION"
        if getattr(s, "q", None) and s.q.dot(q) < 0: q = -q
        s.q = q.copy(); s.o.location = loc; s.o.rotation_quaternion = q
        if lens: s.d.lens = lens
        fd = (Vector(focus) - loc).length if (focus is not None and np.ndim(focus)) else (focus or k); s.d.dof.focus_distance = max(.02, fd); s.d.dof.aperture_fstop = fstop
        s.o.keyframe_insert("location", frame=f); s.o.keyframe_insert("rotation_quaternion", frame=f); s.d.keyframe_insert("lens", frame=f); s.d.dof.keyframe_insert("focus_distance", frame=f)
