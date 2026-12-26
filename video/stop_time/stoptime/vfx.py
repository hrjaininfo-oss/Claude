"""Particles, energy rings, time-freeze shockwave, suspended water, birds. Deterministic functions of time."""
import math
import numpy as np
import bpy
from . import materials as M, foliage as F
from .meshkit import Builder, from_arrays


def glow_mat(name="Spark", color="#ff8414", power=17.):
    m, g, out = M.new(name); a = g.add("ShaderNodeAttribute", attribute_name="b"); a.attribute_type = "GEOMETRY"; e = g.add("ShaderNodeEmission", ins={0: M.rgb(color), 1: g.math("MULTIPLY", a.outputs["Fac"], power)}); g.l.new(e.outputs[0], out.inputs[0]); m.cycles.emission_sampling = "NONE"; return m


class Particles:
    """Point sprites rendered natively as spheres. fn(t) -> (pos Nx3, radius N, brightness N)."""
    def __init__(s, coll, n, fn, mat=None, name="Particles"):
        s.n, s.fn = n, fn; me = bpy.data.meshes.new(name); me.vertices.add(n); me.attributes.new("r", "FLOAT", "POINT"); me.attributes.new("b", "FLOAT", "POINT"); s.o = bpy.data.objects.new(name, me); coll.objects.link(s.o)
        ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); g = M.Graph(ng); i = g.add("NodeGroupInput"); o = g.add("NodeGroupOutput")
        a = g.add("GeometryNodeInputNamedAttribute", data_type="FLOAT"); a.inputs["Name"].default_value = "r"; p = g.add("GeometryNodeMeshToPoints", ins={"Mesh": i.outputs[0], "Radius": a.outputs[0]}); sm = g.add("GeometryNodeSetMaterial", ins={"Geometry": p.outputs[0]}); sm.inputs["Material"].default_value = mat or glow_mat(); ng.links.new(sm.outputs[0], o.inputs[0]); s.o.modifiers.new("Points", "NODES").node_group = ng

    def update(s, t):
        p, r, b = s.fn(t); me = s.o.data; me.vertices.foreach_set("co", np.asarray(p, np.float32).ravel()); me.attributes["r"].data.foreach_set("value", np.broadcast_to(np.asarray(r, np.float32), (s.n,)).copy()); me.attributes["b"].data.foreach_set("value", np.broadcast_to(np.asarray(b, np.float32), (s.n,)).copy()); me.update()


def swirl(center, n=900, R=.75, H=1.7, speed=1.2, seed=0, size=.0045, power=lambda t: 1., spread=1.):
    """Helical storm of golden sparks around a moving centre (callable t->xyz)."""
    q = np.random.default_rng(seed); a, h, rr, w, ph, sz = q.random(n) * 6.283, q.random(n), q.normal(1, .22, n), q.uniform(.6, 1.5, n), q.random(n) * 6.283, q.lognormal(0, .55, n)
    def fn(t):
        c = np.asarray(center(t) if callable(center) else center); pw = power(t); hh = (h + t * .10 * w) % 1; r = R * rr * (.45 + .55 * np.sin(hh * np.pi)) * (.6 + .4 * spread); an = a + t * speed * w * 1.6 + hh * 5
        p = np.stack([r * np.cos(an) + .04 * np.sin(t * 2.3 * w + ph), r * np.sin(an) + .04 * np.cos(t * 1.9 * w + ph), (hh) * H], 1) + c; tw = .45 + .55 * np.sin(t * 7 * w + ph) ** 2; return p, size * sz * np.sqrt(max(pw, 0)) * np.sin(np.clip(hh * np.pi, .05, 3.09)) ** .5, tw * pw
    return fn


def dust(lo, hi, n=700, seed=1, size=.0016, bright=.25, drift=.03):
    """Lazy floating dust motes."""
    q = np.random.default_rng(seed); lo, hi = np.array(lo, float), np.array(hi, float); p0 = q.random((n, 3)); ph = q.random((n, 3)) * 6.283; sz = q.lognormal(0, .5, n); v = q.normal(0, 1, (n, 3))
    def fn(t): return lo + ((p0 + v * drift * t / (hi - lo)) % 1) * (hi - lo) + .03 * np.sin(t * .7 + ph), size * sz, bright * (.4 + .6 * np.sin(t * 1.3 + ph[:, 0]) ** 2)
    return fn


def burst(center, t0, n=1400, speed=3., life=2.2, seed=2, size=.006, up=.4, drag=1.8, pw=1.5):
    """Explosion of sparks with drag; also used for dissolving the watch."""
    q = np.random.default_rng(seed); d = q.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); v = d * speed * q.uniform(.15, 1, n)[:, None] ** 1.3; lf = life * q.uniform(.5, 1, n); sz = q.lognormal(0, .5, n); ph = q.random(n) * 6.283
    def fn(t):
        a = max(0, t - t0); k = np.clip(1 - a / lf, 0, 1) * (t >= t0); c = np.asarray(center(t0) if callable(center) else center); p = c + v * (1 - math.exp(-drag * a)) / drag + np.array([0, 0, up]) * a * a * .3 + .05 * np.sin(a * 5 + ph)[:, None] * min(a, 1); return p, size * sz * np.sqrt(k), k * pw * (.6 + .4 * np.sin(t * 20 + ph))
    return fn


def trail(path, n=700, seed=3, life=.9, size=.005, spread=.16, on=lambda t: 1.):
    """Particles shed along a moving path."""
    q = np.random.default_rng(seed); ph = q.random(n); o = q.normal(0, spread, (n, 3)); sz = q.lognormal(0, .5, n)
    def fn(t):
        age = ((t / life + ph) % 1) * life; born = t - age; p = np.array([path(b) for b in born]) + o * (.4 + age[:, None] / life) + [0, 0, .12] * age[:, None]; k = 1 - age / life; return p, size * sz * np.sqrt(k) * on(t), k * on(t) * 1.2
    return fn


def rings(coll, n=3, radii=(.10, .15, .21), w=.0011, power=9.):
    """Emissive energy rings with rune ticks; animate rotation/scale."""
    out = []; m = M.emission("RingGlow", "#ff8a1c", power); m.cycles.emission_sampling = "NONE"
    for k in range(n):
        b = Builder(); R = radii[k]; t = np.linspace(0, 2 * np.pi, 161); wob = R + 0 * t; b.tube(np.stack([wob * np.cos(t), wob * np.sin(t), .006 * R * np.sin(t * 13)], 1), w * R / .15, m, 6)
        for j in range(24 if k % 2 else 12): a = j * 2 * math.pi / (24 if k % 2 else 12); b.box((R * 1.07 * math.cos(a), R * 1.07 * math.sin(a), 0), (R * (.10 if j % 3 == 0 else .05), w * .8, w * .8), m, 0, (0, 0, a))
        out.append(b.build(f"Ring{k}", coll))
    return out


def shockwave(coll):
    """Expanding time-freeze dome: displaced sphere (real vertex displacement) with rim-lit energy shader, plus ground ring."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.); o = bpy.context.object; o.name = "ShockDome"; [c.objects.unlink(o) for c in list(o.users_collection)]; coll.objects.link(o)
    for p in o.data.polygons: p.use_smooth = True
    tx = bpy.data.textures.new("ShockNoise", "CLOUDS"); tx.noise_scale = .35; md = o.modifiers.new("NoiseDisplace", "DISPLACE"); md.texture = tx; md.strength = .05; md.texture_coords = "GLOBAL"
    m, g, out = M.new("Shock"); lw = g.add("ShaderNodeLayerWeight", ins={0: .5}).outputs["Facing"]; ob = g.add("ShaderNodeTexCoord").outputs["Object"]; n = g.add("ShaderNodeTexNoise", ins={"Vector": ob, "Scale": 5., "Detail": 5., "Distortion": 1.5}).outputs[0]
    f = g.math("MULTIPLY", g.math("POWER", lw, 5.), g.math("MULTIPLY_ADD", n, 2.4, -.5, clamp=True)); v = g.add("ShaderNodeValue", name="Power"); v.outputs[0].default_value = 1; e = g.add("ShaderNodeEmission", ins={0: g.mix(g.math("POWER", lw, 3.), (.10, .35, 1., 1), (1., .62, .18, 1)), 1: g.math("MULTIPLY", f, g.math("MULTIPLY", v.outputs[0], 7.))}); t = g.add("ShaderNodeBsdfTransparent"); a = g.add("ShaderNodeAddShader", ins={0: e.outputs[0], 1: t.outputs[0]}); g.l.new(a.outputs[0], out.inputs[0]); m.cycles.emission_sampling = "NONE"; o.data.materials.append(m)
    o.visible_shadow = False; o.visible_diffuse = False
    b = Builder(); b.lathe([(.93, .0), (1., .004), (1.012, .0)], M.emission("ShockRing", "#ff9f30", 12.), seg=128, cap=False); r = b.build("ShockRing", coll); r.visible_shadow = False; return o, r, m.node_tree.nodes["Power"]


def water_mat():
    if "WaterDrop" in M._cache:
        try: M._cache["WaterDrop"].name; return M._cache["WaterDrop"]
        except ReferenceError: pass
    m, g, out = M.new("WaterDrop"); r = g.add("ShaderNodeBsdfRefraction", ins={"IOR": 1.33, "Roughness": 0.}); s = g.add("ShaderNodeBsdfGlossy", ins={1: .0}); x = g.add("ShaderNodeMixShader", ins={0: g.add("ShaderNodeFresnel", ins={0: 1.45}).outputs[0], 1: r.outputs[0], 2: s.outputs[0]}); t = g.add("ShaderNodeBsdfTransparent"); lp = g.add("ShaderNodeLightPath"); y = g.add("ShaderNodeMixShader", ins={0: lp.outputs["Is Shadow Ray"], 1: x.outputs[0], 2: t.outputs[0]}); g.l.new(y.outputs[0], out.inputs[0]); M._cache["WaterDrop"] = m; return m


def droplets(coll, origin, n=700, seed=5, speed=(2.6, 3.4), spread=.9, size=.016, g=9.8, kind="fountain"):
    """Ballistic water; freezes when its clock stops. Returns update(world_time)."""
    q = np.random.default_rng(seed); ph = q.random(n); a = q.random(n) * 6.283; v0 = q.uniform(*speed, n); out = spread * q.uniform(.5, 1.1, n); sz = np.clip(q.lognormal(0, .45, n), .3, 2.6); T_ = 2 * v0 / g + .25
    def fn(t): s = ((t / T_ + ph) % 1) * T_; r = out * s; return np.stack([r * np.cos(a), r * np.sin(a), v0 * s - .5 * g * s * s], 1) + origin, size * sz, np.ones(n)
    return Particles(coll, n, fn, water_mat(), "Droplets")


def hero_drops(coll, center, n=46, seed=8, box=(.8, .5, .6), size=.02):
    """Close-up suspended droplets: smooth wobbling meshes (noise-displaced spheres)."""
    q = np.random.default_rng(seed); obs = []; wm = water_mat(); from . import sdf as S
    for k in range(5): v, f = S.mesh(lambda p: S.ellipsoid(p, (0, 0, 0), (.86, .9, 1.05 + .07 * k)) + .09 * S.noise(p, 1.4, 1, 30 + k), (-1.4,) * 3, (1.4,) * 3, .09); obs.append(from_arrays(f"DropMesh{k}", v, f, [wm], None, coll, link=False))
    out = []
    for k in range(n): o = bpy.data.objects.new(f"Drop{k}", obs[k % 5].data); coll.objects.link(o); o.location = np.array(center) + (q.random(3) - .5) * 2 * box; o.scale = (size * float(np.clip(q.lognormal(0, .55), .25, 2.4)),) * 3; o.rotation_euler = q.random(3) * 6.28; out.append(o)
    return out


class Birds:
    """Flock with flapping wings (separate wing pivots)."""
    def __init__(s, coll, n, center, seed=4, spread=(5, 4, 1.6), scale=1., heading=0., speed=5.):
        q = np.random.default_rng(seed); bm = M.pbr("BirdBody", "#d9dbe2", .7); dk = M.pbr("BirdDark", "#5d6677", .7); from . import sdf as S; from mathutils import Vector
        vb, fb = S.mesh(lambda p: S.smin(S.smin(S.ellipsoid(p, (0, 0, 0), (.055, .13, .055)), S.sphere(p, (0, -.13, .035), .036), .04), S.ellipsoid(p, (0, .17, .0), (.045, .09, .010)), .03), (-.09, -.2, -.09), (.09, .29, .1), .011); b = Builder(); b.raw(vb, fb.tolist(), bm, smooth=True); b.lathe([(.011, 0), (.001, .035)], M.pbr("Beak", "#e59a35", .5), (0, -.16, .032), 8, (math.pi / 2, 0, 0)); body = b.build("Bird", link=False).data; w = Builder(); nu = 9; rows = []
        for k in range(nu): u = k / (nu - 1); rows += [(u * .30, -.055 + .02 * u + .05 * u * u, .012 * math.sin(u * 3.1)), (u * .30, .0 + .06 * u * u, .016 * math.sin(u * 3.1)), (u * .30 * (1 - .06 * (k % 2)), .085 - .02 * u + .03 * u * u, 0)]
        w.raw(rows, [[3 * k + c, 3 * k + 3 + c, 3 * k + 4 + c, 3 * k + 1 + c] for k in range(nu - 1) for c in (0, 1)], dk, smooth=True); wing = w.build("Wing", link=False).data; s.b = []
        for k in range(n):
            e = bpy.data.objects.new(f"Bird{k}", body); coll.objects.link(e); ws = [bpy.data.objects.new(f"BirdWing{k}{x}", wing) for x in "LR"]
            for o, x in zip(ws, (1, -1)): coll.objects.link(o); o.parent = e; o.location = (x * .03, -.02, .02); o.scale = (x, 1, 1)
            e.scale = (scale * q.uniform(.85, 1.15),) * 3; s.b.append((e, ws, np.array(center) + (q.random(3) - .5) * 2 * spread, q.random() * 6.28, q.uniform(8, 11), heading + q.normal(0, .22), speed * q.uniform(.85, 1.1), q.uniform(-.1, .35)))

    def set(s, t, f):
        for e, ws, p, ph, w, h, sp, cl in s.b:
            d = np.array([math.sin(h), -math.cos(h), 0]); e.location = p + d * sp * t + [0, 0, cl * t + .05 * math.sin(w * 2 * t + ph)]; e.rotation_euler = (-.15 - cl * .3, .12 * math.sin(t + ph), h); a = math.sin(w * 2 * t + ph) * .85 + .15; ws[0].rotation_euler = (0, -a, 0); ws[1].rotation_euler = (0, a, 0)
            for o in (e, *ws): o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)


def debris(coll, center, n=26, seed=9):
    """Leaves/pebbles/paper lifted by magic."""
    q = np.random.default_rng(seed); ms = [M.pbr("DebrisLeaf", "#d8612a", .7), M.pbr("DebrisLeaf2", "#7da23a", .7), M.pbr("Paper", "#f3ead2", .8)]; L = []
    for k in range(n): b = Builder(); s = q.uniform(.025, .06); b.raw([(-s, 0, 0), (0, -s * .5, s * .2), (s, 0, 0), (0, s * .5, s * .2)], [[0, 1, 2], [0, 2, 3]], ms[k % 3]); o = b.build(f"Debris{k}", coll); L.append((o, q.uniform(.5, 1.9), q.random() * 6.28, q.uniform(.1, 1.9), q.uniform(.3, 1.), q.random(3) * 6.28))
    def upd(t, f, lift=1.):
        for o, r, a, z, w, e in L: an = a + t * w * .9; o.location = (center[0] + r * math.cos(an), center[1] + r * math.sin(an), center[2] + z * lift + .05 * math.sin(t * 2 + a)); o.rotation_euler = e + t * w; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    return upd
