"""Scene-by-scene direction. Each shot function builds its set and returns update(t, g, f):
t = seconds inside the shot, g = global film time, f = global frame number."""
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix
from . import city, shop, watch as W, vfx, vehicles as VH, character as C, foliage as F, materials as M
from .anim import ease, K, lin, mouth, blink, walk, run, Cam
from .meshkit import Builder

PI = math.pi
DOOR = (6.5, 2.35)
CARS = ["#c5352f", "#2f6fb0", "#e9e6dc", "#e0a52a", "#3f8f7b"]


class Ctx:
    """Per-shot scene context with shared set-up helpers."""
    def __init__(s, q): s.sc = bpy.context.scene; s.c = s.sc.collection; s.q = q; s.parts = []; s.mb = False; s.look = {}; s.ch = {}
    def person(s, p): ch = C.build(p, s.c); s.ch[p["name"]] = ch; return ch
    def aarav(s): return s.person(C.AARAV)
    def fx(s, n, fn, mat=None, name="Particles"): p = vfx.Particles(s.c, n, fn, mat, name); s.parts.append(p); return p
    def pov(s, ch):
        """Point-of-view cheat: head/hair stay in reflections and shadows but not in front of the lens."""
        for o in s.c.objects:
            if o.name.startswith(ch.p["name"] + "_") and not any(k in o.name for k in ("Hand", "Top", "Rib", "Pants")): o.visible_camera = False
    def light(s, kind, loc, energy, color, size=.3, name="Key"):
        l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color; l.shadow_soft_size = size; o = bpy.data.objects.new(name, l); s.c.objects.link(o); o.location = loc
        if kind == "AREA": l.size = size
        return o


def ekey(o, f, v): o.data.energy = v; o.data.keyframe_insert("energy", frame=f)
def place(e, f, x, y, yaw, z=0.): e.location = (x, y, z); e.rotation_euler = (0, 0, yaw); e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_euler", frame=f)


def city_set(x, cars=(), crowd=(), birds=None, water=True, sun=5.2):
    """City + life. Everything that moves is a function of world time w, so 'stopping time' is literal."""
    d = city.build(x.c, x.q["foliage"]); x.sun = city.sky(x.sc, sun); x.hands = d["tower_hands"]; V = []; P = []
    for k, (kind, px, py, v) in enumerate(cars):
        e = VH.auto(f"Auto{k}", x.c) if kind == "auto" else VH.truck(f"Truck{k}", x.c) if kind == "truck" else VH.car(f"Car{k}", CARS[kind], x.c); V.append((e, px, py, v))
    for k, (who, px, py, yaw, v) in enumerate(crowd): ch = C.build(dict(C.CROWD[who], name=f"{C.CROWD[who]['name']}_{k}"), x.c); P.append((ch, px, py, yaw, v, k * .37))
    B = vfx.Birds(x.c, **birds) if birds else None
    if water: x.parts.append(None); x.water = vfx.droplets(x.c, np.array([*city.FOUNTAIN, 2.6]), int(700 * x.q["particles"]), size=.018); x.parts.pop(); x.water2 = vfx.droplets(x.c, np.array([*city.FOUNTAIN, 1.7]), int(600 * x.q["particles"]), seed=6, speed=(.4, 1.0), spread=1.25, size=.014)
    x.last = [None]
    def world(w, f, still=False):
        x.w = w; F.set_wind(w, f); m = (w / 60 * 40) % 60
        for h, a in zip(x.hands, ((10 + m / 60) / 12, m / 60)): h.rotation_euler = (0, a * 2 * PI, 0); h.keyframe_insert("rotation_euler", frame=f)
        if x.last[0] == w: return                                           # frozen: nothing to re-key
        x.last[0] = w
        for e, px, py, v in V: place(e, f, px, py + v * w, 0 if v <= 0 else PI)
        for ch, px, py, yaw, v, ph in P:
            q = walk(ch, v * w + ph, .62) if v else dict(spine=(.02 * math.sin(w * 2 + ph * 9), 0, 0), head=(0, 0, .2 * math.sin(w * .8 + ph * 7)), handR=ch.rest_hand("R") + [.02, -.18 - .03 * math.sin(w * 3 + ph), .22 + .05 * math.sin(w * 3.1)])
            ch.set(loc=(px + math.sin(yaw) * v * w, py - math.cos(yaw) * v * w, .15 if abs(px) > 4.1 else 0), yaw=yaw, look=None, lid=blink(w, ph), **q); ch.key(f)
        if B: B.set(w, f)
    x.vehicles = V; x.crowd = P; return world


def water_update(x):
    if hasattr(x, "water"): x.water.update(x.w); x.water2.update(x.w)


STREET = [(0, -2., -14, 5.), (1, 2., 24, -4.5), ("auto", -2.1, 3, 4.), (2, 2.1, 40, -4.5), (3, -2., 17, 4.5), ("auto", 1.9, 13, -4.)]
PEOPLE = [(0, 5.1, 10, 0, 1.), (1, -5.6, 5, PI, .9), (2, -5.4, 13, 0, 1.), (3, 5.9, -11, PI, .95), (4, 5.6, 17, 0, 1.05), (5, -5.2, -7, PI, 1.0)]
HOLD = lambda dx=0., dy=0., dz=0., u=.22: (np.array([-.05 + dx, -.27 + dy, 1.0 + dz]), (u, -1, .10), (0, .30, 1))      # palm-up display pose, watch readable by Aarav


def ch2w(loc, yaw, p): c, s = math.cos(yaw), math.sin(yaw); return np.array([loc[0] + c * p[0] - s * p[1], loc[1] + s * p[0] + c * p[1], loc[2] + p[2]])


# ================================================================= SCENE 1
def s01(x):
    world = city_set(x, STREET, PEOPLE, dict(n=9, center=(-6, 24, 11), heading=PI / 2, speed=3.2)); a = x.aarav(); cam = Cam(x.c, 27)
    def up(t, g, f):
        world(g, f); d = 1.05 * t; loc = (5.0, -5.6 + d, .15); a.set(loc=loc, yaw=PI, look=(6.6, 2, 2.2), lid=blink(g, 1), mouth={"Smile": .5}, **walk(a, d)); a.key(f)
        k = ease(t / 5.6); cam.set(f, lin(k, 0, 1, (-2.6, -15.5, 5.4), (2.4, -9.2, 1.75)), lin(k, 0, 1, (1.2, 9, 4.6), (4.7, 1, 2.0)), focus=(loc[0], loc[1], 1.2) if t > 1 else 14., fstop=5.6)
    return up


def s02(x):
    d = shop.build(x.c); x.interior = True; w = W.Watch(x.c); a = x.aarav(); cam = Cam(x.c, 24); x.fx(int(900 * x.q["particles"]), vfx.dust((-2.8, -2, .4), (1.2, 2.4, 2.8), int(900 * x.q["particles"]), bright=.09, size=.0032)); tx, ty = shop.TABLE; w.root.location = (tx, ty, .918); w.root.rotation_euler = (.30, 0, 0)
    def up(t, g, f):
        for p in d["pendulums"]: p.rotation_euler[1] = .16 * math.sin(g * 3.4); p.keyframe_insert("rotation_euler", frame=f)
        s = min(1.62, .72 * t); st = ease((t - 2.1) / .7); q = walk(a, s, .46); r = walk(a, 0, .001) if st >= 1 else q; r = {k: (np.array(q[k]) * (1 - st) if k not in ("handL", "handR") else np.array(q[k]) * (1 - st) + a.rest_hand(k[-1]) * st) for k in q}
        loc = (.70 - .62 * ease(t / 2.6), -1.75 + s, 0); r["head"] = (-.05 + .15 * st, 0, .5 * math.sin(t * 1.3) * (1 - st)); a.set(loc=loc, yaw=PI - .30 * (1 - ease(t / 2.4)), look=K(t, (0, (-2.5, 2.8, 2.2)), (1.3, (1.5, 2.8, 2.3)), (2.4, (tx, ty, .95))), lid=blink(g, 2), brow=.5 * ease(t), mouth={"Smile": .3, "OO": .15 * st}, **r); a.key(f)
        w.set(f, glow=.6 + .5 * st, light=.05 + .10 * st, sec=g / 60 * 6 % 1); cam.set(f, lin(ease(t / 4), 0, 1, (2.35, -2.55, 1.95), (1.75, -1.75, 1.55)), lin(ease(t / 4), 0, 1, (-.75, 1.4, 1.25), (-.35, 1.2, 1.12)), focus=(loc[0], loc[1], 1.2), fstop=4.)
    return up


def s03(x):
    shop.build(x.c); x.interior = True; w = W.Watch(x.c); tx, ty = shop.TABLE; w.root.location = (tx, ty, .918); w.root.rotation_euler = (.38, 0, .10); cam = Cam(x.c, 60); x.fx(260, vfx.swirl((tx, ty, .88), 260, .16, .34, .5, size=.0007, power=lambda t: .15 + .10 * max(0, t - 9.5)))
    def up(t, g, f):
        w.set(f, hours=10.15 + t * .004, glow=K(t, (0, .5), (1.3, .6), (2.4, 2.4)), light=K(t, (0, .03), (1.3, .04), (2.4, .22)), sec=math.floor(g * 2) / 60 % 1); k = ease(t / 3.2)
        cam.set(f, lin(k, 0, 1, (.20, .38, 1.10), (.04, .47, 1.10)), (tx, ty, .925), 58, focus=K(t, (0, .16), (.25, .16), (1.15, .355)), fstop=3.2)
    return up


def s04(x):
    d = shop.build(x.c); d["air"].hide_render = True; x.interior = True; a = x.aarav(); cam = Cam(x.c, 55); key = x.light("AREA", (.05, .62, .95), 0, (1., .62, .22), .25); key.rotation_euler = Vector((0, .5, -.34)).to_track_quat("Z", "Y").to_euler(); rim = x.light("AREA", (-1.2, -1.0, 2.1), 28, (.50, .66, 1.), .8, "Rim"); rim.rotation_euler = Vector((-1.1, -.9, .9)).to_track_quat("Z", "Y").to_euler(); x.fx(320, vfx.swirl((0, .62, .8), 320, .30, .9, .5, size=.0011, power=lambda t: .30))
    def up(t, g, f):
        k = ease(t / 3); a.set(loc=(0, .12, 0), yaw=PI, chest=(.10 + .06 * k, 0, 0), spine=(.08, 0, 0), head=(.10 - .04 * k, .05 * math.sin(t), .04), look=(.02 + .02 * math.sin(t * 3), .78, .95), lid=blink(t, .8), brow=K(t, (0, .1), (.5, .95), (3, .7)), mouth=mouth("aarav", g, {"Smile": K(t, (0, .1), (.8, .5), (3, .9)), "OO": K(t, (.0, .45), (.35, .0))})); a.key(f); ekey(key, f, 2.3 + 1.1 * k + .3 * math.sin(g * 5))
        cam.set(f, lin(k, 0, 1, (.34, 1.42, 1.16), (.20, 1.22, 1.17)), (0, .1, 1.21), 58, focus=(0.05, .27, 1.26), fstop=2.4)
    return up


# ================================================================= SCENE 2
def s05(x):
    shop.build(x.c); x.interior = True; a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 32); pw = lambda t: min(1.25, max(0, t - 15.5) * .55); x.fx(int(1500 * x.q["particles"]), vfx.swirl((0, -.55, .05), int(1500 * x.q["particles"]), .72, 1.75, 1.3, size=.0042, power=pw)); R = vfx.rings(x.c); rim = x.light("AREA", (1.4, -1.8, 2.2), 30, (.45, .62, 1.), .8, "Rim"); rim.rotation_euler = Vector((1.3, -1.2, .9)).to_track_quat("Z", "Y").to_euler(); fill = x.light("AREA", (-1.3, .9, 1.8), 14, (1., .80, .58), 1.0, "Fill"); fill.rotation_euler = Vector((-1.3, 1.45, .7)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        k = ease(t / 1.6); YW = PI + .62; loc = (0, -.55, 0); hp = lin(k, 0, 1, (-.05, -.36, .86), (-.05, -.27, 1.03)); a.set(loc=loc, yaw=YW, handR=(hp, (.2, -1, .12), (0, .3, 1)), handL=K(t, (1.2, tuple(a.rest_hand("L"))), (2.2, (.20, -.25, 1.02))), curlR=.28, curlL=.1, chest=(.05 - .10 * k, 0, 0), head=(.20 - .1 * ease((t - 2) / 1), 0, 0), look=ch2w(loc, YW, (hp[0], hp[1], hp[2] + .05)), brow=.5 + .4 * k, lid=blink(t, .3), mouth={"AA": .35 * k, "Smile": .5}); a.key(f)
        w.set(f, hours=10.15 + 3 * max(0, t - 1.4) ** 2, glow=1.5 + 3 * k, light=.25 + 1.3 * k + .3 * math.sin(g * 9), sec=g % 1); c = ch2w(loc, YW, hp + [0, 0, .06])
        for i, r in enumerate(R): z = ease((t - 1.2 - .25 * i) / .8); r.location = c; r.rotation_euler = (g * (1.1 + .4 * i), g * (.8 - .5 * i), g * 2); r.scale = (max(.001, z),) * 3; [r.keyframe_insert(q, frame=f) for q in ("location", "rotation_euler", "scale")]
        an = -.80 - .75 * ease(t / 3.8); cam.set(f, (1.95 * math.sin(an), -.55 + 1.95 * math.cos(an), .85), (0, -.55, 1.06), 33, focus=(0, -.40, 1.2), fstop=2.8)
    return up


def s06(x):
    shop.build(x.c); x.interior = True; a = x.aarav(); w = W.Watch(x.c); w.attach(a, d=.050, n=.030); x.pov(a); cam = Cam(x.c, 50); x.fx(700, vfx.swirl((.05, -.28, .82), 700, .22, .55, 1.6, size=.0010, power=lambda t: .5 + .35 * max(0, t - 18.6))); R = vfx.rings(x.c, 3, (.060, .080, .105), .0010); loc = (0, -.55, 0); hc = ch2w(loc, PI, (-.03, -.33, 1.035))
    def up(t, g, f):
        a.set(loc=loc, yaw=PI, handR=HOLD(u=0.), curlR=.0, head=(.35, 0, 0), spine=(-.12, 0, 0)); a.key(f); b = ease(t / 3.2)
        w.set(f, hours=2 + 6 * t + 9 * t ** 2.2, glow=1.0 + 2 * b + 14 * max(0, t - 2.9) ** 1.5, light=.10 + .25 * b + 9 * max(0, t - 2.8) ** 2, sec=(g * 3) % 1)
        for i, r in enumerate(R): z = ease((t - .3 - .3 * i) / .8) * (1 + 2.0 * ease((t - 2.75) / .65)); r.location = hc; r.rotation_euler = (.25 * math.sin(g * 2 + i * 2), .25 * math.cos(g * 1.7 + i), g * (1.5 - i)); r.scale = (max(.001, z),) * 3; [r.keyframe_insert(q, frame=f) for q in ("location", "rotation_euler", "scale")]
        cam.set(f, lin(b, 0, 1, (.10, -.46, 1.36), (.05, -.38, 1.28)), hc + [0, 0, 0], 48, roll=PI + .12 * math.sin(t) if False else .10 * math.sin(t * .8), focus=hc, fstop=3.2)
    return up


def s07(x):
    ws = lambda g: g if g < 24.0 else 24.0 + .25 * (1 - math.exp(-(g - 24.) * 4)); world = city_set(x, STREET[:2] + [("auto", -2.1, -9, 4.), (2, 2.1, 110, -4.5), (3, -2., -100, 4.5), ("auto", 1.9, 104, -4.)], [(0, 5.1, 32, 0, 1.), (1, -5.6, -18, PI, .9), (2, -5.4, 33, 0, 1.), (3, 5.9, -24, PI, .95), (5, -5.2, -20, PI, 1.0)], dict(n=9, center=(-65, 14, 9.5), heading=PI / 2, speed=3.)); dome, ring, pw = vfx.shockwave(x.c); cam = Cam(x.c, 26); x.fx(int(2600 * x.q["particles"]), vfx.burst((6.4, 2.35, 1.2), 22.35, int(2600 * x.q["particles"]), 15., 3.4, size=.022, drag=.9, pw=1.6)); fl = x.light("POINT", (5.6, 2.35, 1.5), 0, (1., .62, .22), .4); x.mb = False
    # keep vehicles inside the frame at the moment of freezing
    for i, (e, px, py, v) in enumerate(x.vehicles): x.vehicles[i] = (e, px, (-7, 19, 6.5, 12, -1.5, 27)[i] - v * 24., v)
    def up(t, g, f):
        world(ws(g), f); s = max(0, t - .35); r = .05 + 34 * (1 - math.exp(-s * .55)) if s > 0 else .001
        for o, z in ((dome, 0.), (ring, .16)): o.location = (6.6, 2.35, z); o.scale = (r,) * 3; o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
        pw.outputs[0].default_value = K(t, (0, 0), (.35, 1.6), (1.6, 1.), (3.4, 0)); pw.outputs[0].keyframe_insert("default_value", frame=f); ekey(fl, f, K(t, (0, 0), (.25, 300), (.45, 5200), (1.4, 500), (3, 0)))
        k = ease(t / 4.2); cam.set(f, lin(k, 0, 1, (-3.4, -14.5, 5.0), (-2.6, -12.5, 6.2)), lin(k, 0, 1, (2.6, 5, 2.4), (1.6, 9, 3.0)), focus=16., fstop=8., shake=.12 * max(0, 1 - abs(t - .7) / .8))
    return up


FROZEN_CARS = [(0, -2., -4.6, 0), (1, 2., 15, 0), ("auto", -2.1, 8.0, 0), (2, 2.1, 25, 0), (3, -2., 19, 0), ("auto", 1.9, 6.2, 0)]
FROZEN_PEOPLE = [(0, 5.0, 8.6, 0, 1.), (1, -5.4, 1.2, PI, .9), (2, -5.4, 10, 0, 1.), (3, 5.4, -4.6, PI, .95), (4, 4.6, 13.5, 0, 1.05), (5, -4.9, -4.0, PI, 1.0)]


def frozen(x, cars=FROZEN_CARS, crowd=FROZEN_PEOPLE, birds=None, **k):
    """City already stopped: vehicle/person speed only defines pose and heading."""
    world = city_set(x, cars, crowd, birds, **k)
    for i, (e, px, py, v) in enumerate(x.vehicles): x.vehicles[i] = (e, px, py, 1e-9 if px < 0 else -1e-9)
    x.crowd[:] = [(ch, px, py, yaw, v, ph + .3) for ch, px, py, yaw, v, ph in x.crowd]; return world


def petals(x, center, box, n=70, seed=3, clear=None):
    """Flower petals hanging in mid-air; clear=(a, b, r) keeps the sight line a-b free of them."""
    def blocked(p):
        if clear is None: return False
        a, b = map(np.array, clear[:2]); d = b - a; return np.linalg.norm(p - a - d * np.clip((p - a) @ d / (d @ d), 0, 1)) < clear[2]
    q = np.random.default_rng(seed); ms = [M.pbr("Marigold", "#ff8a00", .8), M.pbr("PetalR", "#e8265a", .7), M.pbr("Marigold2", "#ffc400", .8)]
    for k in range(3):
        b = Builder()
        for _ in range(n // 3): c = np.array(center) + (q.random(3) - .5) * 2 * box; R = np.array(Matrix.Rotation(q.random() * 6.28, 3, Vector(q.normal(size=3)).normalized())); s = q.uniform(.014, .030); blocked(c) or b.raw((np.array([(-s, 0, 0), (0, -s * .7, s * .35), (s, 0, .2 * s), (0, s * .7, s * .35)]) @ R.T) + c, [[0, 1, 2], [0, 2, 3]], ms[k])
        b.build(f"Petals{k}", x.c)


def s08(x):
    world = frozen(x, crowd=[(1, 5.1, 6.4, 0, .9), (0, 5.3, -1.6, PI, 1.), (2, -5.4, 3, 0, 1.)]); petals(x, (4.9, 2.4, 1.5), (.9, 1.3, .7), clear=((3.65, 1.75, 1.45), (DOOR[0] - .4, DOOR[1], 1.40), .34)); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 38); x.fx(240, vfx.dust((4., 1, .5), (6.6, 4, 2.4), 240, size=.004, bright=.5, drift=.01)); fill = x.light("AREA", (3.6, 3.4, 1.9), 22, (1., .82, .6), 1.2); fill.rotation_euler = Vector((-1.9, .9, .6)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(24.25, f); s = min(.75, .55 * t); st = ease((t - .9) / .7); q = walk(a, s, .42); r = {k: (np.array(q[k]) * (1 - st) if k not in ("handL", "handR") else np.array(q[k]) * (1 - st) + (a.rest_hand(k[-1]) + [0, -.02, .02]) * st) for k in q}; yw = K(t, (0, 0), (.8, 0), (1.5, .55), (2.4, -.55), (3.4, .1)); r["head"] = (-.05, 0, yw); r["handR"] = HOLD(-.08, .04, -.10); loc = (DOOR[0] - s, DOOR[1], .15)
        a.set(loc=loc, yaw=-PI / 2, look=ch2w(loc, -PI / 2, (math.sin(yw * 1.5) * 3, -3, 1.5)), brow=K(t, (0, .2), (.7, 1.)), lid=blink(t, .6), curlR=.35, mouth=mouth("aarav", g, {"AA": .25, "OO": .15}), **r); a.key(f); w.set(f, glow=1.6, light=.25); cam.set(f, lin(ease(t / 3.8), 0, 1, (3.35, 1.55, 1.42), (3.95, 1.95, 1.40)), (loc[0], loc[1], 1.30), 42, focus=(loc[0] - .12, loc[1], 1.4), fstop=2.2)
    return up


# ================================================================= SCENE 3
def s09(x):
    world = frozen(x, FROZEN_CARS, FROZEN_PEOPLE + [(1, 1.2, .4, PI / 2, .9), (4, -.6, -.5, -PI / 2, 1.)], dict(n=7, center=(1.0, 6, 3.4), heading=PI / 2 + .5, spread=(3, 3.4, .8), speed=.01, scale=1.15)); petals(x, (.5, 0, 1.8), (2.4, 4, 1.), 160); cam = Cam(x.c, 26); x.fx(500, vfx.dust((-4, -9, .3), (5, 10, 4.5), 500, size=.010, bright=.45, drift=.01))
    def up(t, g, f): world(24.25, f); k = t / 5; k = k * .6 + ease(k) * .4; cam.set(f, K(k, (0, (-3.1, -9.6, 1.0)), (.5, (-.35, -4.2, 1.35)), (1, (.35, 1.8, 2.55))), K(k, (0, (.6, 2, 1.7)), (.5, (.9, 5, 1.9)), (1, (.2, 14, 3.6))), 25, roll=.05 * math.sin(k * 5), focus=5.5, fstop=4.)
    return up


def s10(x):
    world = frozen(x, FROZEN_CARS[:3], [(1, -8.7, 3.2, -PI / 2, .9), (5, -9.1, .9, -PI / 2, 1.)], water=True); c = np.array([-10.25, 1.55, 1.72]); D = vfx.hero_drops(x.c, c, 64, box=(.42, .62, .34), size=.017); D2 = vfx.hero_drops(x.c, c + [-1.0, .2, .1], 70, 11, (.6, 1., .6), .02); cam = Cam(x.c, 70); x.fx(160, vfx.dust(c - .5, c + .5, 160, size=.0014, bright=1.2, drift=.004))
    def up(t, g, f): world(24.25, f); k = ease(t / 5.4); an = lin(k, 0, 1, 2.62, 3.12); r = 1.15 - .12 * k; p = c + [r * math.cos(an), r * math.sin(an), .06 + .10 * k]; cam.set(f, p, c + [.1, .05, .02], 62, focus=K(t, (0, .80), (1.6, 1.02), (5, .98)), fstop=2.)
    return up


def s11(x):
    world = frozen(x, FROZEN_CARS[1:], FROZEN_PEOPLE[2:], dict(n=16, center=(-.3, 10.5, 5.4), heading=PI / 2 + .3, spread=(4.2, 4.5, 1.7), speed=.01, scale=1.5)); petals(x, (0, 5.5, 2.6), (2.6, 2.6, 1.2), 120); cam = Cam(x.c, 22)
    def up(t, g, f): world(24.25, f); k = ease(t / 5.4); cam.set(f, lin(k, 0, 1, (-1.9, 2.0, .55), (1.3, 3.6, .75)), lin(k, 0, 1, (.9, 14, 6.4), (-.6, 15, 6.8)), 21, roll=lin(k, 0, 1, -.10, .08), focus=8., fstop=5.6)
    return up


# ================================================================= SCENE 4
def s12(x):
    world = frozen(x, [(1, 2.1, 9.5, 0), ("auto", -2.2, 5.0, 0), (3, -2., 16, 0), ("auto", 2.2, 1.6, 0)], [(0, 1.15, 3.9, 0, 1.), (1, -1.15, .8, PI, .9), (4, -1.05, 6.6, PI, 1.), (3, 1.25, -.3, PI, .95), (2, 5.1, 5, 0, 1.)]); petals(x, (0, 1.6, 1.6), (1.5, 4, .7), 90); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 32); x.fx(int(420 * x.q["particles"]), vfx.trail(lambda t: (0, 5.0 - .92 * (t - 45), .9), int(420 * x.q["particles"]), life=1.6, size=.004, spread=.28)); fl = x.light("AREA", (0, 0, 0), 24, (1., .84, .62), 1.1); fl.rotation_euler = Vector((-1.5, -1.7, .8)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(24.25, f); s = .92 * t; y = 5.0 - s; q = walk(a, s, .46); yw = K(t, (0, .0), (1.0, .65), (2.0, .55), (3.0, -.65), (4.2, -.45), (5.3, 0)); q["head"] = (-.08, 0, yw); q["chest"] = (0, 0, q["chest"][2] + yw * .25); q["handR"] = HOLD(-.09, .02, -.06); loc = (0, y, 0)
        a.set(loc=loc, yaw=0, look=ch2w(loc, 0, (math.sin(yw * 1.4) * 3, -3, 1.6)), brow=.6, lid=blink(g, .5), curlR=.35, mouth=mouth("aarav", g, {"Smile": .8}), **q); a.key(f); w.set(f, glow=1.6, light=.25, sec=0); fl.location = (-1.5, y - 1.7, 1.9); fl.keyframe_insert("location", frame=f); cam.set(f, (lin(ease(t / 5.5), 0, 1, .75, -.45), y - 2.55, 1.12), (0, y, 1.08), 31, focus=(0, y - .12, 1.3), fstop=2.8)
    return up


def s13(x):
    world = frozen(x, FROZEN_CARS[:3], [(1, -7.4, 5.4, 0, .9)]); c = np.array([-10.0, 1.95, 1.38]); D = vfx.hero_drops(x.c, c + [-.35, 0, .05], 60, 12, (.40, .60, .30), .015); h = D[0]; h.location = c; h.scale = (.030,) * 3; a = x.aarav(); cam = Cam(x.c, 46); m, g_, o_ = M.new("DropGlow"); n_ = g_.add("ShaderNodeEmission", ins={0: (1., .6, .2, 1), 1: 0.}); wa = vfx.water_mat(); x.fx(420, vfx.burst(tuple(c), 52.55, 420, .55, 2.2, size=.0020, up=.15, drag=1.6)); lt = x.light("POINT", tuple(c + [.05, -.12, 0]), 0, (1., .66, .25), .05); R = vfx.rings(x.c, 2, (.07, .11), .0009); fill = x.light("AREA", (-10.3, .4, 2.0), 9, (1., .85, .66), .9); fill.rotation_euler = Vector((0, -1.5, .7)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(24.25, f); tp = 2.05; k = ease((t - .5) / (tp - .5)); loc = (-9.42, 2.0, .15); hp = lin(k, 0, 1, (-.17, -.20, .95), (-.055, -.425, 1.205)); a.set(loc=loc, yaw=-PI / 2, chest=(.07 * k, 0, .10 * k), handR=(hp, (.10, -1, .22), (.2, -.1, -1)), curlR=.12, head=(.06, .10 * math.sin(t * 1.2), 0), look=tuple(c), brow=.8, lid=blink(t, .4), mouth={"Smile": K(t, (0, .4), (tp, .5), (tp + .5, 1.)), "AA": K(t, (tp, .0), (tp + .3, .4), (tp + 1.4, .1))}); a.key(f)
        s = max(0, t - tp); q = math.exp(-s * 2.2) * math.sin(s * 22) * .35 * (s > 0); h.scale = (.030 * (1 + q), .030 * (1 - q * .5), .030 * (1 - q * .5)); h.location = c + [-.05 * (1 - math.exp(-s * 2)), 0, .01 * math.sin(s * 3)]; h.keyframe_insert("scale", frame=f); h.keyframe_insert("location", frame=f); ekey(lt, f, .9 * math.exp(-s * 1.6) * (s > 0))
        for i, r in enumerate(R): z = 1 - math.exp(-max(0, s - .15 * i) * 2.4); r.location = h.location; r.rotation_euler = (PI / 2 + .15, .3 * i + t, .15); r.scale = (max(.001, z * 1.9 * (s < 1.7)),) * 3; [r.keyframe_insert(v, frame=f) for v in ("location", "rotation_euler", "scale")]
        cam.set(f, lin(ease(t / 4.5), 0, 1, (-9.95, .55, 1.28), (-10.12, .78, 1.33)), lin(ease(t / 4.5), 0, 1, (-9.72, 2, 1.32), (-9.78, 2, 1.36)), 40, focus=(-9.6, 1.86, 1.4), fstop=2.8)
    return up


def s14(x):
    world = frozen(x, [(1, 2.4, 14, 0), ("auto", -2.4, 10, 0), (0, -2.3, 17, 0), (3, 2.4, 22, 0)], FROZEN_PEOPLE[:3], dict(n=12, center=(0, 13, 6.2), heading=1.9, spread=(5, 4, 1.5), speed=.01, scale=1.4)); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 22); n = int(1900 * x.q["particles"]); x.fx(n, vfx.swirl((0, 5, 0), n, 1.05, 2.3, 1.1, size=.0055, power=lambda t: min(1.1, max(0, t - 55.) * .6))); R = vfx.rings(x.c, 3, (.9, 1.15, 1.45), .0020, 3.5); db = vfx.debris(x.c, (0, 5, 0), 34); fl = x.light("AREA", (-1.6, 3.1, 1.8), 30, (1., .84, .62), 1.2); fl.rotation_euler = Vector((-1.6, -1.9, .7)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(24.25, f); k = ease((t - .5) / 1.3); up_ = np.array([-.24, -.10, 1.42]); a.set(loc=(0, 5, 0), yaw=.30 * math.sin(t * .9), handR=(lin(k, 0, 1, (-.10, -.28, 1.0), up_), (-.1 * k + .1, -.2 - .5 * (1 - k), .15 + .85 * k), (0, -1 * k + .3 * (1 - k), 1 - k + .05)), handL=lin(k, 0, 1, tuple(a.rest_hand("L")), (.40, -.06, 1.24)), curlR=.35, curlL=.05, chest=(-.12 * k, 0, 0), head=(-.10 * k, .05 * math.sin(t * 2), 0), footL=(.05, -.05, 0, 0, .2), footR=(-.05, .06, 0, 0, -.2), hips=(0, 0, -.012 + .008 * math.sin(t * 3)), look=(0, 1, 2.0), brow=.7, brow_tilt=-.25, lid=blink(t, .9), mouth=mouth("aarav", g, {"Smile": 1., "AA": .35 * k})); a.key(f); w.set(f, glow=3, light=1.6 + .5 * math.sin(g * 7)); db(g, f, ease(t / 3))
        for i, r in enumerate(R): z = ease((t - .8 - .3 * i) / 1.2); r.location = (0, 5, .35 + .55 * i + .10 * math.sin(g * 2 + i)); r.rotation_euler = (.12 * math.sin(g + i), .12 * math.cos(g * 1.2 + i), g * (1 - .7 * i)); r.scale = (max(.001, z),) * 3; [r.keyframe_insert(v, frame=f) for v in ("location", "rotation_euler", "scale")]
        cam.set(f, lin(ease(t / 5), 0, 1, (.95, 1.75, .34), (-.55, 2.35, .42)), (0, 5, lin(ease(t / 5), 0, 1, 1.12, 1.18)), 24, focus=(0, 4.85, 1.2), fstop=4.)
    return up


# ================================================================= SCENE 5
def ball(x):
    b = Builder(); m1, m2 = M.pbr("BallR", "#e3202c", .3, coat=.6), M.pbr("BallW", "#f7f3ea", .3, coat=.6); n = 24
    for k in range(6):
        a = np.linspace(k * PI / 3, (k + 1) * PI / 3, 6); p = np.linspace(.001, PI - .001, n); v = [(.13 * math.sin(q) * math.cos(u), .13 * math.sin(q) * math.sin(u), .13 * math.cos(q)) for u in a for q in p]; b.raw(v, [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(5) for j in range(n - 1)], (m1, m2)[k % 2], smooth=True)
    return b.build("Ball", x.c)


def s15(x):
    world = city_set(x, [(0, -2.2, -60, 1.0)], [(5, -9.5, 5.5, 0, 0), (2, -14, 1, PI / 2, .5)], dict(n=6, center=(-12, 6, 5), heading=1.2, speed=4)); s = x.person(C.GIRL); m = x.person(C.MOTHER); d = x.person(C.FATHER); b = ball(x); cam = Cam(x.c, 30); x.mb = True; fl = x.light("AREA", (0, 0, 0), 38, (1., .84, .62), 1.3); fl.rotation_euler = Vector((1.6, -2.2, 1.1)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        w = 24.25 + max(0, t - .25); world(w, f); q = 2.05 * max(0, t - .25); gx = -8.6 + q; r = run(s, q, .52, .22); r["handL"] = np.array(r["handL"]) + [0, -.10, .06]; r["handR"] = np.array(r["handR"]) + [0, -.10, .06]; bx = gx + 1.15 + .15 * t; bz = .13 + .15 * (bx < -4.1) + .34 * abs(math.sin(bx * 2.2)); s.set(loc=(gx, .55, .15), yaw=PI / 2, look=(bx, .5, bz), brow=.6, mouth={"Smile": 1., "AA": .5}, **r); s.key(f)
        b.location = (bx, .45, bz); b.rotation_euler = (0, bx * 4, .4); b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
        for ch, px, py, yw, o in ((m, -8.9, -1.75, .9, 0), (d, -8.0, -1.95, -.9, 1.3)): ch.set(loc=(px, py, .15), yaw=yw, handR=ch.rest_hand("R") + [.05, -.22, .28 + .04 * math.sin(w * 3 + o)], head=(0, 0, .06 * math.sin(w * 2 + o)), lid=blink(w, o), mouth={"Smile": .4, "AA": .3 * abs(math.sin(w * 7 + o)) * (math.sin(w * 1.5 + o) > 0)}); ch.key(f)
        fl.location = (gx + 1.6, -1.7, 1.9); fl.keyframe_insert("location", frame=f); cam.set(f, lin(ease(t / 3.5), 0, 1, (-3.9, -1.0, .62), (-1.4, -1.5, .78)), (gx + .55, .5, .72), 32, focus=(gx, .5, .8), fstop=3.2)
    return up


def s16(x):
    world = city_set(x, [(1, 2.2, 40, -1.)], [(0, 5.6, 6.5, 0, .9)]); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 48); key = x.light("AREA", (3.0, -1.2, 1.9), 17, (1., .80, .56), 1.1); key.rotation_euler = Vector((-1.5, .4, .55)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(g - 35.5, f); k = ease((t - .55) / .5); loc = (4.75, -1.6, .15); a.set(loc=loc, yaw=-PI / 2 - .25, handR=HOLD(-.02 - .10 * k, 0, -.04 - .10 * k), handL=K(t, (1.3, tuple(a.rest_hand("L"))), (1.9, (.20, -.36, 1.10))), curlL=.05, curlR=.35, chest=(.03 + .12 * ease((t - 1.3) / .5), 0, 0), head=(.28 * (1 - k), 0, .22 * k), look=ch2w(loc, -PI / 2 - .25, (-.05, -.3, 1.05)) if t < .5 else (-3.2, .6, .9), brow=K(t, (.5, .1), (.9, 1.)), brow_tilt=K(t, (.6, 0), (1.1, .9)), lid=blink(t, .9) if t < .6 else 0, mouth=mouth("aarav", g, {"Smile": .7 * (1 - k), "Fear": .75 * k})); a.key(f); w.set(f, glow=.6 + .5 * math.sin(g * 25), light=.12)
        cam.set(f, lin(ease(t / 3.4), 0, 1, (3.05, -1.35, 1.40), (3.62, -1.40, 1.42)), (loc[0], loc[1], 1.37), 50, focus=(loc[0] - .13, loc[1], 1.42), fstop=2.4, shake=.006 * k)
    return up


TRUCK_Y = lambda g: 40 - 9.5 * (g - 67.) if g < 74.05 else 40 - 9.5 * 7.05                      # truck timeline shared by s17-s20
def fix_truck(x): x.vehicles[0] = (x.vehicles[0][0], 2.0, 0, -1.)


def s17(x):
    world = city_set(x, [("truck", 2., 0, -1.), (3, -2.1, 24, 1e-9)], [(4, 5.6, 9, 0, .9)]); s = x.person(C.GIRL); b = ball(x); cam = Cam(x.c, 50); x.mb = True; b.location = (2.1, .10, .14); T = x.vehicles.pop(0)[0]
    def up(t, g, f):
        world(g - 38, f); place(T, f, 2., 32 - 7.2 * t, 0); T.rotation_euler = (.006 * math.sin(g * 21), .008 * math.sin(g * 17), 0); T.keyframe_insert("rotation_euler", frame=f); k = ease((t - .2) / 1.2); s.set(loc=(1.45, .10, 0), yaw=PI / 2, hips=(0, -.02, -.20 * k), hips_r=(.35 * k, 0, 0), spine=(.35 * k, 0, 0), chest=(.25 * k, 0, 0), head=(-.35 * k, 0, 0), footL=(0, -.10 * k, 0, 0), footR=(0, .12 * k, .03 * k, .5 * k), handL=lin(k, 0, 1, (.16, -.20, .62), (.13, -.50, .24)), handR=lin(k, 0, 1, (-.16, -.20, .62), (-.13, -.50, .24)), curlL=.2, curlR=.2, mouth={"Smile": .8}, look=(2.1, .1, .15)); s.key(f)
        cam.set(f, lin(ease(t / 3), 0, 1, (.55, -3.3, .42), (.85, -2.9, .46)), lin(ease(t / 3), 0, 1, (1.9, 8, 1.25), (1.9, 8, 1.30)), 44, focus=K(t, (0, 3.6), (1.0, 3.6), (1.9, 16.)), fstop=2., shake=.012 + .02 * ease(t / 3))
    return up


def s18(x):
    world = city_set(x, [(3, -2.1, -20, 1e-9)], [], water=True); s = x.person(C.GIRL); b = ball(x); cam = Cam(x.c, 60); hl = x.light("AREA", (2.2, 3.6, 1.1), 0, (1., .90, .70), .5); hl.rotation_euler = (PI / 2, 0, 0); hl.rotation_euler = Vector((0, 3, .3)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(g - 38, f); k = ease((t - .25) / .45); loc = (1.75, .15, 0); hy = K(t, (.2, .0), (.7, 1.05)); s.set(loc=loc, yaw=PI / 2 + .35 * k, hips=(0, 0, -.03), chest=(0, 0, .30 * k), head=(-.06 * k, 0, .55 * k), handL=(.095, -.21, .56), handR=(-.095, -.21, .56), curlL=.3, curlR=.3, look=(2.4, .1, .4) if t < .3 else (2.0, 9, 1.2), brow=K(t, (.3, .2), (.7, 1.)), brow_tilt=.9 * k, mouth={"Smile": .5 * (1 - k), "Fear": .9 * k, "OO": .3 * k}); s.key(f); b.location = ch2w(loc, PI / 2 + .35 * k, (0, -.235, .60)); b.keyframe_insert("location", frame=f); ekey(hl, f, 10 + 170 * ease(t / 2) ** 2)
        cam.set(f, lin(ease(t / 2), 0, 1, (2.65, 1.75, 1.02), (2.42, 1.35, 1.0)), (loc[0], loc[1], .90), 52, focus=(loc[0] + .06, loc[1] + .12, .95), fstop=2.4, shake=.01)
    return up


def s19(x):
    world = city_set(x, [(3, -2.1, 14, 1e-9), ("auto", 2., 40, -1e-9)], [(0, 5.6, 6.5, 0, .9)]); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 34); dome, ring, pw = vfx.shockwave(x.c); x.mb = True; n = int(1500 * x.q["particles"]); x.fx(n, vfx.burst((3.45, -1.35, 1.38), 74.0, n, 5., 2., size=.0055, drag=1.4, pw=.8)); key = x.light("POINT", (3.2, -1.3, 1.5), 0, (1., .62, .22), .15); fill = x.light("AREA", (1.9, -2.6, 2.2), 45, (1., .80, .56), 1.3); fill.rotation_euler = Vector((-1.8, -1.2, .7)).to_track_quat("Z", "Y").to_euler()
    ws = lambda g: (g - 38) if g < 74.0 else 36 + .15 * (1 - math.exp(-(g - 74) * 5))
    def up(t, g, f):
        world(ws(g), f); s = min(.95, 1.7 * t); q = run(a, s, .62, .20); st = ease((t - .5) / .3); hd = ease((t - 1.35) / .35); loc = (4.85 - s, -1.45, .15 if s < .75 else .15 - .15 * ease((s - .75) / .2)); r = {k: (np.array(q[k], float) * (1 - st) if k[:4] != "hand" else np.array(q[k], float) * (1 - st) + (a.rest_hand(k[-1]) + [0, -.1, .1]) * st) for k in q if k[:4] != "curl"}
        r["footL"] = np.array(r["footL"]) + np.array([.03, -.16, 0, 0]) * st; r["footR"] = np.array(r["footR"]) + np.array([-.03, .14, .02, .25]) * st; r["hips"] = np.array(r["hips"]) + np.array([0, 0, -.045]) * st; r["chest"] = np.array(r["chest"]) + np.array([.10, 0, .15]) * st; r["handR"] = (lin(hd, 0, 1, tuple(r["handR"]), (-.05, -.38, 1.20)), (.05, -.25 * hd - .5 * (1 - hd), .9 * hd + .3), (0, -1, .1)); r["handL"] = lin(hd, 0, 1, tuple(r["handL"]), (.32, -.18, 1.05)); r["head"] = (-.05, 0, -.45)
        a.set(loc=loc, yaw=-PI / 2, curlR=.45, curlL=.05, look=(1.9, .3, 1.2), brow=.35, brow_tilt=.55, mouth=mouth("aarav", g, {"Fear": .8}), **r); a.key(f); w.set(f, glow=1 + 9 * hd, light=.2 + 2 * hd, hours=10.15); s2 = max(0, g - 74.); rr = max(.001, 22 * (1 - math.exp(-s2 * .9)))
        for o in (dome, ring): o.location = (3.45, -1.35, 1.3 if o == dome else .05); o.scale = (rr,) * 3; o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
        pw.outputs[0].default_value = K(g, (74, 1.8), (75, .5)); pw.outputs[0].keyframe_insert("default_value", frame=f); ekey(key, f, K(g, (73.9, 0), (74.05, 45), (75, 12))); cam.set(f, lin(ease(t / 3), 0, 1, (1.95, -2.35, .95), (2.25, -2.05, 1.0)), (loc[0], loc[1], 1.18), 30, focus=(loc[0] - .1, loc[1], 1.3), fstop=3.2, shake=.03 * math.exp(-abs(g - 74.1) * 4))
    return up


# ================================================================= SCENE 6
def crisis(x, truck_y=2.55, extra=(), crowd=((4, 5.7, 9, 0, .9), (1, -5.4, 5.6, PI, .9))):
    world = frozen(x, [("truck", 2., truck_y, 0), (3, -2.1, 12, 0)] + list(extra), list(crowd)); s = x.person(C.GIRL); b = ball(x); return world, s, b


def scared(s, b, f, t=0., loc=(1.75, .15, 0), yaw=PI / 2 + .7):
    s.set(loc=loc, yaw=yaw, hips=(0, 0, -.04), hips_r=(-.06, 0, 0), chest=(-.05, 0, .25), head=(-.10, 0, .40), handL=(.14, -.24, .72), handR=(-.12, -.24, .74), curlL=.1, curlR=.1, footL=(.03, .06, 0, 0), footR=(-.02, -.10, .03, -.2), look=(2., 4, 1.2), brow=1., brow_tilt=.9, mouth={"Fear": 1., "AA": .3}); s.key(f); b.location = (1.5, -.35, .46); b.keyframe_insert("location", frame=f)


def s20(x):
    world, s, b = crisis(x); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 28); petals(x, (2.4, .3, 1.2), (1.5, 1.2, .7), 60); x.fx(500, vfx.dust((-.5, -3, .1), (4.6, 3.4, 2.4), 500, size=.0055, bright=.9, drift=.008))
    def up(t, g, f):
        world(24.25, f); scared(s, b, f); d = .55 * t; st = ease((t - 2.6) / .8); loc = (3.30, -1.25, 0); a.set(loc=loc, yaw=-PI / 2 - .75, handR=HOLD(-.1, .02, -.08), curlR=.35, chest=(.05 + .03 * math.sin(t * 4), 0, 0), hips=(0, 0, -.012 + .006 * math.sin(t * 4)), head=(.05 + .22 * st, 0, .10 * (1 - st)), footL=(0, -.14, 0, 0), footR=(0, .10, 0, .2), look=(1.8, .2, .9) if t < 2.8 else ch2w(loc, -PI / 2 - .75, (-.1, -.3, 1.0)), brow=.8, brow_tilt=.9, mouth={"Fear": .5}); a.key(f); w.set(f, glow=1.2 + .8 * math.sin(g * 14), light=.3 + .15 * math.sin(g * 14), warning=.0)
        an = lin(ease(t / 4.6), 0, 1, -2.05, -1.25); cam.set(f, (1.9 + 4.7 * math.cos(an), .4 + 4.7 * math.sin(an), lin(ease(t / 4.6), 0, 1, .55, 1.25)), (2.2, .55, 1.08), 27, focus=4.4, fstop=4.)
    return up


def s21(x):
    world, s, b = crisis(x); a = x.aarav(); w = W.Watch(x.c); w.attach(a, d=.050, n=.030); x.pov(a); cam = Cam(x.c, 60); loc = (3.95, -2.2, 0); yw = -PI / 2 - .75; scared(s, b, 1); x.fx(300, vfx.swirl(ch2w(loc, yw, (-.03, -.33, .9)), 300, .20, .4, .5, size=.0008, power=lambda t: .5)); R = vfx.rings(x.c, 2, (.058, .072), .0008)
    def up(t, g, f):
        world(24.25, f); tr = .0015 * math.sin(g * 40) * ease(t); a.set(loc=loc, yaw=yw, handR=HOLD(tr, 0, tr, 0.), curlR=.0, head=(.35, 0, 0), spine=(-.1, 0, 0), look=(0, 0, 0)); a.key(f); wn = ease((t - .9) / .7) * (1 + .22 * math.sin(g * 6)) * (1 if t > 1.7 else (.35 + .65 * (math.sin(t * 38) > 0))); hc = ch2w(loc, yw, (-.032, -.335, 1.032))
        w.set(f, hours=12 - .9 * max(0, 1 - ease(t / 1.4)), glow=K(t, (0, 1.2), (1.2, .15)), light=.10 + .10 * wn, warning=wn, sec=0.); w.light.data.color = (1., .60 - .42 * ease((t - .8) / .7), .20 - .14 * ease((t - .8) / .7)); w.light.data.keyframe_insert("color", frame=f)
        for h in w.hands: h.hide_render = t > 1.5; h.keyframe_insert("hide_render", frame=f)
        for i, r in enumerate(R): r.location = hc; r.rotation_euler = (.12 * math.sin(g + i), .12 * math.cos(g + i), g * (.7 - 1.3 * i)); r.scale = (max(.001, ease((t - 1.2) / .6)),) * 3; [r.keyframe_insert(v, frame=f) for v in ("location", "rotation_euler", "scale")]
        k = ease(t / 6); p = lin(k, 0, 1, (.01, -.15, 1.33), (-.015, -.235, 1.235)); cam.set(f, ch2w(loc, yw, p), hc, 50, focus=hc, fstop=4.)
    return up


def s22(x):
    world, s, b = crisis(x); a = x.aarav(); cam = Cam(x.c, 58); loc = (3.95, -2.2, 0); yw = -PI / 2 - .75; scared(s, b, 1); red = x.light("AREA", tuple(ch2w(loc, yw, (-.02, -.36, .98))), 0, (1., .30, .12), .12); red.rotation_euler = (PI - .5, 0, yw); key = x.light("AREA", tuple(ch2w(loc, yw, (.9, -1.1, 1.8))), 16, (1., .82, .6), .8); key.rotation_euler = (ch2w((0, 0, 0), yw, (.9, -1.1, .5)) and None) if False else Vector(ch2w((0, 0, 0), yw, (.9, -1.1, .5))).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(24.25, f); k1 = ease((t - 2.7) / .35) * (1 - ease((t - 3.4) / .25)); dt = ease((t - 3.45) / .4); a.set(loc=loc, yaw=yw, handR=HOLD(0, .02, -.06), curlR=.4, chest=(.02 + .015 * math.sin(t * 3), 0, 0), head=(.26 * (1 - ease((t - .4) / .8)) + .06 * k1 - .05 * dt, .03, .12 * ease((t - .4) / .8)), look=ch2w(loc, yw, (-.03, -.3, 1.03)) if t < .5 else (1.8, .2, .95), lid=min(1., k1 + blink(t, .15) * (t < 2)), brow=.55 * (1 - dt) - .35 * dt, brow_tilt=.95 * (1 - dt) - .75 * dt, squint=.45 * dt, mouth=mouth("aarav", g, {"Frown": .7 * (1 - dt) + .1, "Fear": .2 * (1 - dt)})); a.key(f); ekey(red, f, 2.0 + .7 * math.sin(g * 6))
        k = ease(t / 4.6); cam.set(f, ch2w(loc, yw, lin(k, 0, 1, (.30, -1.35, 1.26), (.12, -.98, 1.27))), ch2w(loc, yw, (0, -.05, 1.25)), 56, focus=ch2w(loc, yw, (.04, -.15, 1.28)), fstop=2.4)
    return up


# ================================================================= SCENE 7
def s23(x):
    world, s, b = crisis(x, crowd=((4, 5.7, 9, 0, .9), (1, -5.6, -3.4, PI, .9), (0, -5.3, -1., 0, 1.))); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 34); p0, p1 = np.array([4.9, -5.6]), np.array([2.15, -.55]); D = np.linalg.norm(p1 - p0); u = (p1 - p0) / D; yw = math.atan2(u[0], -u[1]); pos = lambda t: p0 + u * D * min(1, max(0, t) / 5.); n = int(1500 * x.q["particles"]); x.fx(n, vfx.trail(lambda g: (*pos(g - 90.), .95), n, life=1.5, size=.0058, spread=.18)); petals(x, (3.4, -3, 1.2), (1.6, 2., .8), 130); x.mb = True; db = vfx.debris(x.c, (3.5, -2.6, .2), 24)
    def up(t, g, f):
        world(24.25 + .010 * t, f); scared(s, b, f); p = pos(t); q = run(a, D * t / 5., .86, .30); loc = (*p, 0); q["handR"] = np.array(q["handR"]) + [0, -.06, 0]; a.set(loc=loc, yaw=yw, look=(1.8, .2, .9), brow=-.2, brow_tilt=-.6, mouth={"EE": .55, "AA": .25 + .15 * math.sin(t * 3)}, **q); a.key(f); w.set(f, glow=3, light=1.1, warning=.6); db(g * .4, f)
        c = np.array([*(p + np.array([-u[1], u[0]]) * 2.35 + u * lin(ease(t / 5), 0, 1, 1.3, .2)), lin(ease(t / 5), 0, 1, .62, .85)]); cam.set(f, c, (*(p + u * .25), .98), 32, focus=(*p, 1.1), fstop=2.8)
    return up


def s24(x):
    world, s, b = crisis(x, 2.35); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 24); n = int(2200 * x.q["particles"]); x.fx(n, vfx.swirl((2.05, -.15, 0), n, 1.25, 2.6, 1.5, size=.0065, power=lambda t: min(1.4, max(0, t - 95.6) * .55))); R = vfx.rings(x.c, 4 - 1, (.75, 1.05, 1.4), .0021, 3.5); db = vfx.debris(x.c, (2., -.2, 0), 36); dome, ring, pw = vfx.shockwave(x.c); lt = x.light("POINT", (2.3, -.6, 2.), 0, (1., .62, .22), .2)
    def up(t, g, f):
        world(24.25, f); scared(s, b, f, loc=(1.72, .12, 0)); k = ease((t - .7) / .9); loc = (2.32, -.42, 0); yw = PI + .20; a.set(loc=loc, yaw=yw, handR=(lin(k, 0, 1, (-.20, -.25, .95), (-.18, -.20, 1.45)), (0, -.35, 1.), (0, -1, -.2)), handL=lin(ease(t / .8), 0, 1, (.22, -.2, .9), (.42, -.24, .86)), curlR=.45, curlL=.4, chest=(-.10 * k, 0, -.10), head=(-.18 * k, 0, 0), footL=(.05, -.16, 0, 0), footR=(-.05, .16, .02, .3), hips=(0, 0, -.05), look=(2., 4, 2.2), brow=-.25, brow_tilt=-.8, squint=.2, mouth={"EE": .75 * k, "AA": .35 * k}); a.key(f); w.set(f, glow=3 + 8 * k, light=1.5 + 3 * k + .8 * math.sin(g * 11)); db(g * 1.4, f, ease(t / 2.5) * 1.3)
        for i, r in enumerate(R): z = ease((t - 1.0 - .3 * i) / 1.); r.location = (2.05, -.15, .3 + .55 * i); r.rotation_euler = (.25 * math.sin(g * 1.4 + i), .25 * math.cos(g * 1.2 + i), g * (1.6 - 1.1 * i)); r.scale = (max(.001, z * (1 + .6 * ease((t - 3.6) / .8))),) * 3; [r.keyframe_insert(v, frame=f) for v in ("location", "rotation_euler", "scale")]
        s2 = max(0, t - 1.9); rr = max(.001, 13 * (1 - math.exp(-s2 * .8)));
        for o in (dome, ring): o.location = (2.1, -.2, .06); o.scale = (rr,) * 3; o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
        pw.outputs[0].default_value = K(t, (1.8, 0), (2.1, 1.4), (4.4, .2)); pw.outputs[0].keyframe_insert("default_value", frame=f); ekey(lt, f, 25 * k + 25 * max(0, math.sin((t - 1.8) * 2)) * (t > 1.8)); an = lin(ease(t / 4.5), 0, 1, -.62, .02); cam.set(f, (2.05 + 3.5 * math.cos(an), -.1 + 3.5 * math.sin(an), lin(ease(t / 4.5), 0, 1, .38, .55)), (2.05, .55, 1.22), 24, focus=3.4, fstop=4., shake=.012 * k)
    return up


def s25(x):
    world, s, b = crisis(x, 2.35, crowd=((4, 5.9, 9, 0, .9), (1, -5.4, 5.6, PI, .9))); a = x.aarav(); w = W.Watch(x.c); w.attach(a); cam = Cam(x.c, 30); T = x.vehicles.pop(0)[0]; n = int(1700 * x.q["particles"]); pos = lambda t: 2.2 + 3.0 * K(t, (.5, 0), (3.6, 1.)); x.fx(n, vfx.trail(lambda g: (pos(g - 99.5), -.55, .9), n, life=1.3, size=.006, spread=.25)); n2 = int(1800 * x.q["particles"]); bt = 103.35; x.fx(n2, vfx.burst(lambda g: (pos(3.85) - .1, -.75, 1.2), bt, n2, 3.2, 2.4, size=.008, drag=1.5, pw=1.8), name="Burst"); lt = x.light("POINT", (4.9, -1.1, 1.4), 0, (1., .7, .3), .25)
    def up(t, g, f):
        world(24.25, f); px = pos(t); dx = px - 2.2; mv = 1 if .5 < t < 3.7 else 0; k = ease((t - 3.4) / .6); zz = .15 * ease((px - 3.75) / .35); yw = PI / 2; q = walk(a, dx, .55, lift=.12) if t > .5 else walk(a, 0, .55); r = walk(s, dx * 1.0, .36); st = max(k, 1 - ease((t - .3) / .5)); q["footL"] = np.array(q["footL"]) * (1 - st); q["footR"] = np.array(q["footR"]) * (1 - st); r["footL"] = np.array(r["footL"]) * (1 - st); r["footR"] = np.array(r["footR"]) * (1 - st); lean = .30 * (1 - k); q["spine"] = (lean, 0, 0); q["chest"] = (lean * .5, 0, .15); q["handL"] = np.array([.30, -.02, .90]) + np.array([0, .06 * math.sin(dx * 5), 0]); q["handR"] = np.array([-.10, -.32, 1.10]); q["head"] = (-.2 * (1 - k), 0, .25)
        a.set(loc=(px, -.62, zz), yaw=yw, look=(px + 1, -.2, 1.0) if t < 3.4 else (px + .3, -.2, .9), curlL=.6, curlR=.5, brow=-.1 + .6 * k, brow_tilt=-.7 * (1 - k) + .4 * k, mouth={"EE": .6 * (1 - k), "AA": .15}, lid=blink(t, .1), **q); a.key(f); r["handR"] = np.array([-.16, .02, .74]); r["spine"] = (.18 * (1 - k), 0, 0); s.set(loc=(px - .05, -.16, zz), yaw=yw, look=(px + 1, -.4, 1.1), brow=1. - .3 * k, brow_tilt=.8, mouth={"Fear": .8 * (1 - k * .6)}, lid=blink(t, .7), **r); s.key(f)
        b.location = (1.4, -.55, .30); place(T, f, 2., 2.35 - .22 * t - .9 * max(0, t - 4.4) ** 2, 0); al = 1 - ease((g - bt) / .25); w.root.scale = (max(.001, al),) * 3; w.root.keyframe_insert("scale", frame=f); w.set(f, glow=4 + 10 * ease((t - 3) / .8), light=(1.2 + 3 * ease((t - 3) / .8)) * al, warning=.4); ekey(lt, f, K(g, (bt - .1, 0), (bt + .1, 260), (bt + 1.4, 20)))
        cam.set(f, lin(ease(t / 5.2), 0, 1, (5.3, -3.7, .80), (6.45, -2.75, 1.12)), (px + .1 - .3 * (1 - ease(t / 4)), -.3, 1.0), 28, focus=(px, -.55, 1.1), fstop=3.5)
    return up


# ================================================================= SCENE 8
def pair(a, s, f, g, loc=(5.25, -.62, .15), smile=0., **kw):
    """Aarav with an arm around his sister, facing the street (-X)."""
    yw = -PI / 2 + kw.get("turn", 0.); br = .012 * math.sin(g * 2.6); a.set(loc=loc, yaw=yw, handR=(np.array([-.30, -.06, .80]), (-.5, -.5, -.6), (.6, -.3, 0)), curlR=.4, handL=kw.get("handL"), chest=(.02 + br, 0, -.10), head=(.10 + kw.get("nod", 0), 0, kw.get("hy", -.35)), look=kw.get("look", (loc[0] - 1.1, loc[1] + .55, .95)), lid=blink(g, .3), brow=.45, brow_tilt=.45 * (1 - smile), mouth=mouth("aarav", g, {"Smile": smile, "AA": .12 * (1 - smile)})); a.key(f)
    l2 = ch2w(loc, yw, (-.31, -.02, 0)); s.set(loc=tuple(l2), yaw=yw + .25, handL=(.20, -.11, .72), curlL=.2, curlR=.3, chest=(br, 0, .1), head=(-.24 * smile, .12, .40), look=ch2w(loc, yw, (.10, -.75, 1.42)), lid=blink(g, .8), brow=.5, brow_tilt=.6 * (1 - smile), mouth=mouth("sister", g, {"Smile": smile, "Fear": .5 * (1 - smile)})); s.key(f)


def s26(x):
    world = city_set(x, [(1, -2., -34, 9.), ("auto", -2.1, -20, 7.), (0, 2.1, 60, -8)], [(4, 5.7, 11, 0, .9), (1, -5.4, 5.6, PI, .9), (5, -5.6, 1.5, PI, .9)], dict(n=14, center=(-4, 4, 3.4), heading=PI / 2 + .6, spread=(2.5, 3, 1.2), speed=5.)); T = VH.truck("Truck", x.c); a = x.aarav(); s = x.person(C.GIRL); cam = Cam(x.c, 26); x.mb = True; b = ball(x); n = 700; x.fx(n, vfx.burst((5.1, -.9, 1.2), 104.6, n, 2.2, 3., size=.006, drag=1.5))
    def up(t, g, f):
        world(max(0, t - .1) * 1. + .2, f); place(T, f, 2., 1.6 - 10.5 * max(0, t - .1) ** 1.05, 0); b.location = (1.2 - 1.2 * t, -.8 - 1.0 * t, .13); b.rotation_euler = (0, -t * 6, 0); b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f); pair(a, s, f, g, smile=.0 + .5 * ease((t - 2) / 1.), look=(1., -3, 1.2) if t < 1.6 else (4.1, -.05, 1.0), hy=-.35 + .5 * (1 - ease((t - 1.4) / .5)))
        cam.set(f, lin(ease(t / 3.5), 0, 1, (-1.5, -4.0, .8), (-.6, -3.4, 1.15)), lin(ease(t / 3.5), 0, 1, (3.4, 1.0, 1.5), (4.6, -.2, 1.25)), 28, focus=6.5, fstop=4., shake=.05 * math.exp(-t * 1.5))
    return up


def s27(x):
    world = city_set(x, [(1, -2., -30, 5.), (3, -2., -46, 5.)], [(0, 5.9, 12, 0, .8)], water=True); a = x.aarav(); s = x.person(C.GIRL); m = x.person(C.MOTHER); d = x.person(C.FATHER); cam = Cam(x.c, 40); key = x.light("AREA", (2.7, -2.0, 2.2), 45, (1., .82, .58), 1.4); key.rotation_euler = Vector((-2.4, -1.2, .8)).to_track_quat("Z", "Y").to_euler()
    def up(t, g, f):
        world(t + 3, f); pair(a, s, f, g, smile=.35 + .6 * ease(t / 1.2))
        for ch, x0, y0, x1, y1, o in ((m, 6.35, 2.2, 5.80, .20, 0), (d, 6.5, -2.9, 5.68, -1.02, .4)):
            T = 1.5 + o * .3; k = ease(t / T); dd = math.hypot(x1 - x0, y1 - y0); yw0 = math.atan2(x1 - x0, -(y1 - y0)); mv = 1 - ease((t - T + .5) / .5); q = walk(ch, dd * k, .6); q = {n: (np.array(v) * mv if n[:4] != "hand" else np.array(v) * mv + ch.rest_hand(n[-1]) * (1 - mv)) for n, v in q.items()}; h = 1 - mv; sg = 1 if ch is m else -1
            q["spine"] = (.10 * h, 0, 0); q["head"] = (.28 * h, 0, .0)
            if ch is m: q["handR"] = np.array(q["handR"]) * (1 - h) + h * np.array([-.26, -.34, .82])
            else:                                                           # father's hand comes to rest on Aarav's shoulder
                yf = math.atan2(5.0 - x1, y1 + .45); R = lambda v: ch2w((0, 0, 0), -yf, v); mix = lambda a_, b_: tuple(np.array(a_) * (1 - h) + h * np.array(b_)); lift = np.array([0, 0, .16]) * math.sin(math.pi * h)
                q["handL"] = (tuple(np.array(q["handL"]) * (1 - h) + h * R((5.33 - x1, -.83 - y1, 1.235 - .15)) + lift), mix((.1, -.15, -1), R((-.75, .55, -.30))), mix((-1, 0, 0), R((-.2, .2, -1)))); q["curlL"] = .35 - .15 * h
            ch.set(loc=(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, .15), yaw=yw0 * (1 - h) + math.atan2(5.0 - x1, y1 + .45) * h, look=(5.1, -.45, 1.15), lid=blink(g, .5 + o), brow=.5, brow_tilt=.4 * (1 - h), mouth={"Smile": .4 + .6 * h}, **q); ch.key(f)
        cam.set(f, lin(ease(t / 3.5), 0, 1, (2.9, -1.05, 1.18), (3.15, -.75, 1.22)), (5.3, -.42, 1.17), 38, focus=(5.1, -.5, 1.2), fstop=2.8)
    return up


def s28(x):
    world = city_set(x, [(1, -2., -20, 3.)], [(0, -5.6, 4, 0, .8)], water=True); a = x.aarav(); cam = Cam(x.c, 55); loc = (5.0, -.6, .15); yw = -PI / 2; palm = ch2w(loc, yw, (-.03, -.335, 1.02)); n = 900; x.fx(n, vfx.swirl(tuple(palm - [0, 0, .02]), n, .10, .75, .7, size=.0011, power=lambda t: max(0, 1.1 - .30 * max(0, t - 112.5)))); key = x.light("AREA", (2.9, -1.9, 2.0), 26, (1., .82, .58), 1.2); key.rotation_euler = Vector((-2, -1.2, .7)).to_track_quat("Z", "Y").to_euler()
    lt = x.light("POINT", tuple(palm + [0, 0, .08]), 0, (1., .65, .25), .04)
    def up(t, g, f):
        world(t + 5, f); k = ease((t - 1.9) / 1.); a.set(loc=loc, yaw=yw, handR=HOLD(), curlR=.10, head=(.36 - .44 * k, 0, 0), look=lin(k, 0, 1, tuple(palm), (0, 2.5, 5.0)), lid=.12 + blink(t, .7) * .88, brow=.45 + .15 * k, brow_tilt=.35, mouth={"Smile": .15 + .65 * k}, chest=(-.04 * k + .01 * math.sin(t * 2.4), 0, 0)); a.key(f); ekey(lt, f, .55 * max(0, 1 - t / 3.2))
        cam.set(f, ch2w(loc, yw, lin(ease((t - .6) / 3.2), 0, 1, (.36, -1.20, 1.32), (.36, -1.26, 1.24))), lin(ease((t - .9) / 1.6), 0, 1, tuple(palm + [0, 0, .05]), tuple(ch2w(loc, yw, (0, -.08, 1.24)))), 50, focus=lin(ease((t - 1.1) / 1.2), 0, 1, tuple(palm), tuple(ch2w(loc, yw, (0, -.15, 1.27)))), fstop=2.2)
    return up


def s29(x):
    world = city_set(x, [(1, -2., -2, 3.), ("auto", 2., 40, -3.), (2, 2.1, 26, -3.), (3, -2., 14, 3.)], [(0, 5.7, 16, 0, .8), (2, -5.6, 9, PI, .9), (3, -5.3, 14, 0, .8)], dict(n=16, center=(-14, 30, 11), heading=PI / 2, spread=(6, 5, 2), speed=3.4), sun=5.2); F_ = [(x.person(C.FATHER), 6.35, 0), (x.person(C.GIRL), 5.72, .3), (x.aarav(), 5.18, .1), (x.person(C.MOTHER), 4.56, .5)]; cam = Cam(x.c, 30); n = 700; x.fx(n, vfx.dust((3, -3, .5), (7.6, 9, 5), n, size=.009, bright=.8, drift=.10))
    def up(t, g, f):
        world(t + 4, f); d = .78 * t; y = -1.2 + d
        for ch, px, ph in F_:
            q = walk(ch, d + ph, .40 if ch.p["name"] == "Sister" else .50, .7); kid = ch.p["name"] in ("Sister", "Aarav"); q["head"] = (-.06, 0, .25 * math.sin(t * 1.2 + ph * 9)); ch.set(loc=(px, y, .15), yaw=PI, mouth={"Smile": .8}, **q); ch.key(f)
        k = ease(t / 4.6); cam.set(f, lin(k, 0, 1, (4.9, -4.4, 1.5), (.6, -7.6, 5.0)), lin(k, 0, 1, (5.2, 3, 1.35), (2.9, 7, 2.5)), lin(k, 0, 1, 34, 26), focus=lin(k, 0, 1, 4.6, 14.), fstop=4.)
    return up


ALL = {k: v for k, v in globals().items() if k[0] == "s" and k[1:].isdigit()}
