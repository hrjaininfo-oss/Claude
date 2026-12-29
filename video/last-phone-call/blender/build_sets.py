#!/usr/bin/env python3
"""Stage B2 - procedural environments and props, with Cycles-baked bounce light.

usage: build_sets.py <bedroom|hospital|exterior|props> [--bake N]
Coordinates are metres, y-up (same as three.js / glTF). Static geometry is merged into one mesh
per set with a second UV channel; each light group is baked to its own HDR lightmap so shots can
fade moonlight, lamp and corridor bounce independently.
"""
import bpy, bmesh, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets"); TEX = f"{OUT}/tex"
rng = np.random.default_rng(11)
y2z = lambda a: np.stack([np.asarray(a)[..., 0], -np.asarray(a)[..., 2], np.asarray(a)[..., 1]], -1)
STATIC, DYN = [], []

# ---- noise used for real displacement -------------------------------------
_G = np.random.default_rng(5).random((64, 64, 64))
def vnoise(p):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _G[(i[..., 0] + a) % 64, (i[..., 1] + b) % 64, (i[..., 2] + c) % 64] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r * 2 - 1
def fbm(p, o=4): return sum(vnoise(p * 2 ** k + 17.3 * k) * .5 ** k for k in range(o))

TINT = dict(plaster=(.5, .53, .53), ceiling=(.45, .46, .46), floor=(.2, .11, .06), wood=(.15, .075, .04), door=(.35, .37, .37), rug=(.18, .045, .045), concrete=(.28, .28, .29),
            fabric_sheet=(.36, .40, .46), fabric_duvet=(.09, .14, .20), fabric_curtain=(.10, .13, .19), metal=(.55, .55, .57), blackmetal=(.03, .03, .035), plastic=(.04, .04, .045), white=(.7, .72, .73), paper=(.55, .5, .4),
            tile=(.58, .64, .64), hwall=(.62, .70, .68), hgreen=(.20, .38, .36), bookA=(.25, .05, .04), bookB=(.04, .12, .2), bookC=(.3, .24, .1), bookD=(.06, .16, .1), brick=(.2, .1, .07), glass=(.1, .1, .1), mirror=(.8, .8, .8), leaf=(.05, .1, .03), bark=(.1, .07, .05), soil=(.05, .05, .03), emis=(1, 1, 1), chrome=(.7, .7, .72), rubber=(.02, .02, .02), photo=(.5, .45, .4), iv=(.8, .85, .9))
def M(n):
    m = bpy.data.materials.get(n)
    if not m: m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*TINT.get(n, (.5, .5, .5)), 1); b.inputs["Roughness"].default_value = .7
    return m

def mesh(name, v, f, mt, static=True, uvs=1.0, smooth=False, uv=None, pivot=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, float); pv = np.zeros(3) if pivot is None else np.array(pivot, float); me.from_pydata(y2z(v - pv).tolist(), [], [list(map(int, x)) for x in f]); me.update()
    me.materials.append(M(mt)); o = bpy.data.objects.new(name, me); o.location = y2z(pv).tolist(); bpy.context.scene.collection.objects.link(o); finish(o, uvs, smooth, uv); (STATIC if static else DYN).append(o); return o

def finish(o, uvs=1.0, smooth=False, uv=None):
    me = o.data; l = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi)
    if uv is not None: q = np.asarray(uv, float)[vi]
    else:
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) + np.array(o.location); q = np.zeros((n, 2))
        for p in me.polygons:
            a = np.abs(p.normal); ax = int(np.argmax(a)); r = list(p.loop_indices); c = co[vi[r]]; q[r] = c[:, [[1, 2], [0, 2], [0, 1]][ax]] / uvs
    l.data.foreach_set("uv", q.astype(np.float32).ravel())
    if smooth: [setattr(p, "use_smooth", True) for p in me.polygons]

def box(name, size, c, mt, bevel=.006, static=True, uvs=1.0, seg=2, rot=None, pivot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); s = y2z(size); bmesh.ops.scale(bm, vec=(abs(s[0]), abs(s[1]), abs(s[2])), verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .45), segments=seg, affect="EDGES", profile=.6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1)
    if rot is not None:
        a = np.radians(rot); cx, sx, cy, sy, cz, sz = np.cos(a[0]), np.sin(a[0]), np.cos(a[1]), np.sin(a[1]), np.cos(a[2]), np.sin(a[2])
        R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]); v = v @ R.T
    f = [list(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); o = mesh(name, v + np.array(c), f, mt, static, uvs, pivot=pivot); return o

def lathe(name, prof, c, mt, n=28, static=True, smooth=True, pivot=None):
    v, f = [], []; m = len(prof)
    for i in range(n):
        a = 2 * np.pi * i / n; v += [[r * np.cos(a), y, r * np.sin(a)] for r, y in prof]
    for i in range(n):
        for j in range(m - 1): a, b = i * m + j, ((i + 1) % n) * m + j; f.append([a, a + 1, b + 1, b])
    return mesh(name, np.array(v) + np.array(c), f, mt, static, .5, smooth, pivot=pivot)

def tube(name, pts, r, mt, static=True, n=8):
    p = np.array(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; v, f = [], []; ref = np.array([0, 1, 0.01]) if abs(t[0][1]) < .9 else np.array([1, 0, 0.01]); r = np.broadcast_to(r, len(p)); u = np.cross(t[0], ref)
    for i in range(len(p)):
        u = u - (u @ t[i]) * t[i]; u /= np.linalg.norm(u); w = np.cross(t[i], u); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v += list(p[i] + r[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    for i in range(len(p) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append([a, b, b + n, a + n])
    f += [list(range(n))[::-1], [(len(p) - 1) * n + j for j in range(n)]]; return mesh(name, v, f, mt, static, .5, True)

def grid(name, o, u, v, mt, res=.06, holes=(), disp=.004, uvs=2.4, static=True, freq=1.7):
    """displaced wall/floor panel from origin o along vectors u,v with rectangular holes ((u0,u1,v0,v1) in metres)"""
    o, u, v = map(lambda a: np.array(a, float), (o, u, v)); lu, lv = np.linalg.norm(u), np.linalg.norm(v); eu, ev = u / lu, v / lv; n = np.cross(eu, ev)
    def cuts(L, hs): c = set(np.linspace(0, L, max(2, int(L / res) + 1)).round(5)); c = {x for x in c if all(abs(x - h) > res * .4 for h in hs)} | set(hs); return np.array(sorted(c))
    cu, cv = cuts(lu, [0, lu] + [x for h in holes for x in h[:2]]), cuts(lv, [0, lv] + [x for h in holes for x in h[2:]]); A, B = np.meshgrid(cu, cv, indexing="ij"); P = o + A[..., None] * eu + B[..., None] * ev
    e = np.minimum.reduce([A, lu - A, B, lv - B] + [np.maximum.reduce([h[0] - A, A - h[1], h[2] - B, B - h[3]]) for h in holes]); k = np.clip(e / .12, 0, 1); d = fbm(P * freq) * disp + fbm(P * 9) * disp * .18
    P = P + (d * k)[..., None] * n; m = len(cv); f = []
    for i in range(len(cu) - 1):
        for j in range(m - 1):
            a, b = (cu[i] + cu[i + 1]) / 2, (cv[j] + cv[j + 1]) / 2
            if any(h[0] < a < h[1] and h[2] < b < h[3] for h in holes): continue
            f.append([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1])
    used = np.unique(np.array(f)); r = -np.ones(P.size // 3, int); r[used] = np.arange(len(used)); uv = np.stack([A, B], -1).reshape(-1, 2)[used] / uvs + rng.random(2)
    return mesh(name, P.reshape(-1, 3)[used], [[r[x] for x in q] for q in f], mt, static, uv=uv, smooth=True)

def cloth(name, co, nx, ny, mt, colliders, frames=40, pin=None, thick=.02, stiff=.6, static=True, uvs=.6):
    f = [[i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1] for i in range(nx - 1) for j in range(ny - 1)]; o = mesh(name, co, f, mt, static, uvs, True, uv=np.stack(np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij"), -1).reshape(-1, 2) * .03 / uvs)
    for c in colliders: c.modifiers.new("col", "COLLISION"); c.collision.thickness_outer = .012; c.collision.cloth_friction = 30
    m = o.modifiers.new("c", "CLOTH"); s = m.settings; s.quality = 5; s.mass = .4; s.bending_stiffness = stiff; s.tension_stiffness = 20; s.compression_stiffness = 10; s.air_damping = 1.5; m.collision_settings.distance_min = .008; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .008; m.point_cache.frame_end = frames
    if pin is not None: g = o.vertex_groups.new(name="p"); g.add([int(i) for i in pin], 1, "REPLACE"); s.vertex_group_mass = "p"
    for k in range(1, frames + 1): bpy.context.scene.frame_set(k)
    if thick: t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = thick; t.offset = 1; b = o.modifiers.new("s", "SUBSURF"); b.levels = b.render_levels = 1
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; [setattr(p, "use_smooth", True) for p in me.polygons]
    for c in colliders: c.modifiers.clear()
    bpy.context.scene.frame_set(1); return o

def pillow(name, c, sz, mt, rot=(0, 0, 0), static=True):
    n = 22; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij"); h = (np.clip((1 - np.abs(u) ** 2.6) * (1 - np.abs(v) ** 2.6), 0, 1)) ** .42; pinch = 1 - .07 * (1 - np.abs(u) ** 2) * np.abs(v) ** 3
    V = []; F = []
    for s in (1, -1): x = u * sz[0] / 2 * (1 - .06 * (1 - v ** 2) * np.abs(u) ** 3); z = v * sz[2] / 2 * pinch; y = s * h * sz[1] / 2 * (1 - .35 * np.exp(-(u ** 2 + v ** 2) * 3) * (s > 0)) + .012 * vnoise(np.stack([u * 3, v * 3, u * 0 + s], -1)) * h; V.append(np.stack([x, y, z], -1).reshape(-1, 3))
    for s in (0, 1):
        for i in range(n - 1):
            for j in range(n - 1): a = s * n * n + i * n + j; q = [a, a + 1, a + n + 1, a + n]; F.append(q if s == 0 else q[::-1])
    a = np.radians(rot); Rx = np.array([[1, 0, 0], [0, np.cos(a[0]), -np.sin(a[0])], [0, np.sin(a[0]), np.cos(a[0])]]); Ry = np.array([[np.cos(a[1]), 0, np.sin(a[1])], [0, 1, 0], [-np.sin(a[1]), 0, np.cos(a[1])]])
    return mesh(name, np.concatenate(V) @ Rx.T @ Ry.T + np.array(c), F, mt, static, .5, True)

def curtain(name, x0, x1, z, y0, y1, folds, amp, static=False):
    nx, ny = folds * 14, 40; V = []
    for i in range(nx):
        for j in range(ny):
            u, w = i / (nx - 1), j / (ny - 1); g = .55 + .45 * (1 - w); ph = u * folds * 2 * np.pi; gather = 1 - .10 * np.sin(w * np.pi) * 0
            V.append([x0 + (x1 - x0) * u * gather + .012 * np.sin(ph * 2 + w * 3), y0 + (y1 - y0) * w, z + amp * g * np.sin(ph + .5 * np.sin(w * 4 + u * 9)) + .010 * vnoise(np.array([u * 14., w * 5, 1.]))])
    f = [[i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1] for i in range(nx - 1) for j in range(ny - 1)]
    return mesh(name, V, f, "fabric_curtain", static, uv=np.stack(np.meshgrid(np.linspace(0, folds * .3, nx), np.linspace(0, 3, ny), indexing="ij"), -1).reshape(-1, 2), smooth=True)

# ================================================================== BEDROOM
def bedroom():
    X, Z, Hh = 2.1, 2.4, 2.8; DX0, DX1, DH = .45, 1.33, 2.06; WX0, WX1, WY0, WY1 = -.95, .75, .80, 2.25
    grid("floor", (-X, 0, Z), (2 * X, 0, 0), (0, 0, -2 * Z), "floor", .12, disp=.002, uvs=1.5)
    grid("ceil", (-X, Hh, -Z), (2 * X, 0, 0), (0, 0, 2 * Z), "ceiling", .10, disp=.008)
    grid("wallN", (X, 0, -Z), (-2 * X, 0, 0), (0, Hh, 0), "plaster", .05, [(X - DX1, X - DX0, 0, DH)], .010) if False else grid("wallN", (-X, 0, -Z), (2 * X, 0, 0), (0, Hh, 0), "plaster", .05, [(DX0 + X, DX1 + X, 0, DH)], .010)
    grid("wallS", (X, 0, Z), (-2 * X, 0, 0), (0, Hh, 0), "plaster", .06, [(X - WX1, X - WX0, WY0, WY1)], .010)
    grid("wallW", (-X, 0, Z), (0, 0, -2 * Z), (0, Hh, 0), "plaster", .06, disp=.012); grid("wallE", (X, 0, -Z), (0, 0, 2 * Z), (0, Hh, 0), "plaster", .06, disp=.012)
    # skirting, cornice
    for c, s in [((0, .055, Z - .01), (2 * X, .11, .02)), ((-X + .01, .055, 0), (.02, .11, 2 * Z)), ((X - .01, .055, 0), (.02, .11, 2 * Z)), (((-X + DX0 - .07) / 2, .055, -Z + .01), (X + DX0 - .07, .11, .02)), (((X + DX1 + .07) / 2, .055, -Z + .01), (X - DX1 - .07, .11, .02))]: box("skirt", s, c, "wood", .005)
    # door frame + leaf (hinge on x = DX1)
    for x in (DX0 - .035, DX1 + .035): box("jamb", (.07, DH + .07, .20), (x, (DH + .07) / 2, -Z - .06), "wood", .008)
    box("head", (DX1 - DX0 + .14, .07, .20), ((DX0 + DX1) / 2, DH + .035, -Z - .06), "wood", .008)
    hp = (DX1 - .004, 0, -Z - .02); w = DX1 - DX0 - .008; cx = (DX0 + DX1) / 2; parts = [box("d", (w, DH - .036, .034), (cx, DH / 2 + .016, -Z - .02), "door", .004, False, 1.4)]
    for y0, y1 in ((.16, .92), (1.04, 1.92)):
        for a, b in ((-.5, -.04), (.04, .5)):
            x0, x1 = cx + a * (w - .16) + (0 if a > 0 else 0), cx + b * (w - .16)
            for sg in (1, -1):
                z = -Z - .02 + sg * .019; parts += [box("p", (x1 - x0 - .06, y1 - y0 - .06, .012), ((x0 + x1) / 2, (y0 + y1) / 2, z), "door", .005, False, 1.4)]
                for yy in (y0, y1): parts.append(box("m", (x1 - x0, .022, .014), ((x0 + x1) / 2, yy, z), "door", .004, False, 1.4))
                for xx in (x0, x1): parts.append(box("m", (.022, y1 - y0, .014), (xx, (y0 + y1) / 2, z), "door", .004, False, 1.4))
    leaf = join(parts, "door_leaf", hp)
    for sg in (1, -1):
        k = [lathe("rose", [(0, 0), (.026, 0), (.026, .006), (.012, .010), (.010, .035), (.022, .042), (.029, .055), (.027, .068), (.014, .076), (0, .077)], (0, 0, 0), "chrome", 24, False)]
        o = k[0]; v = np.array([q.co for q in o.data.vertices]); v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1); v = np.stack([v[:, 0], v[:, 2], v[:, 1] * sg], -1) + np.array([DX0 + .07, 1.0, -Z - .02 + sg * .017]); f = [list(p.vertices)[::sg] for p in o.data.polygons]; DYN.remove(o); bpy.data.objects.remove(o); mesh(f"knob{'I' if sg > 0 else 'O'}", v, f, "chrome", False, smooth=True, pivot=(DX0 + .07, 1.0, -Z - .02))
    # window frame, mullions, sill, glass, rail, curtains
    cz = Z + .05; cx = (WX0 + WX1) / 2; ww, wh = WX1 - WX0, WY1 - WY0; cy = (WY0 + WY1) / 2
    for x in (WX0 + .02, WX1 - .02, cx): box("wf", (.045, wh, .07), (x, cy, cz), "white", .006)
    for y in (WY0 + .02, WY1 - .02, WY0 + wh * .68): box("wf", (ww, .045, .07), (cx, y, cz), "white", .006)
    box("sill", (ww + .16, .035, .20), (cx, WY0 - .015, Z - .02), "wood", .008)
    for s, z in (((ww + .02, .02, .14), Z + .07),): box("rev", s, (cx, WY1 + .01, z), "plaster", 0); box("rev", s, (cx, WY0 - .01, z), "plaster", 0)
    for x in (WX0 - .01, WX1 + .01): box("rev", (.02, wh, .14), (x, cy, Z + .07), "plaster", 0)
    mesh("window_glass", [(WX1, WY0, cz), (WX0, WY0, cz), (WX0, WY1, cz), (WX1, WY1, cz)], [[0, 1, 2, 3]], "glass", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    tube("rail", [(WX0 - .3, 2.42, Z - .10), (WX1 + .3, 2.42, Z - .10)], .012, "blackmetal"); [lathe("fin", [(0, -.02), (.022, 0), (0, .02)], (x, 2.42, Z - .10), "blackmetal", 12) for x in (WX0 - .31, WX1 + .31)]
    curtain("curtain_L", WX0 - .26, WX0 + .20, Z - .10, .06, 2.41, 6, .042); curtain("curtain_R", WX1 - .16, WX1 + .28, Z - .10, .06, 2.41, 6, .042)
    # bed along the west wall
    bx, bz, bw, bl = -1.42, .78, 1.12, 2.02
    for x in (bx - bw / 2 + .04, bx + bw / 2 - .04):
        for z in (bz - bl / 2 + .04, bz + bl / 2 - .04): box("leg", (.07, .28, .07), (x, .14, z), "wood")
    box("rail", (bw, .14, bl), (bx, .30, bz), "wood", .012); box("headb", (bw + .06, .92, .06), (bx, .62, bz + bl / 2 + .02), "wood", .015); box("hb2", (bw - .16, .46, .03), (bx, .74, bz + bl / 2 - .02), "wood", .012); box("footb", (bw + .02, .30, .05), (bx, .38, bz - bl / 2 - .01), "wood", .012)
    mt = box("mattress", (bw - .04, .20, bl - .06), (bx, .46, bz), "fabric_sheet", .05, uvs=.6, seg=4)
    pillow("pillow1", (bx - .10, .64, bz + bl / 2 - .28), (.68, .20, .44), "fabric_sheet", (-22, 6, 0)); pillow("pillow2", (bx + .20, .60, bz + bl / 2 - .52), (.62, .17, .40), "fabric_duvet", (-6, -24, 0))
    nx, ny = 58, 62; gx, gz = np.meshgrid(np.linspace(-.74, .60, nx), np.linspace(-1.06, .34, ny), indexing="ij"); p = np.stack([bx + gx, .66 + .05 * np.sin(gx * 9 + gz * 5) + .04 * vnoise(np.stack([gx * 4, gz * 4, gx * 0], -1)), bz + gz * (1 - .10 * np.sin(gx * 5))], -1)
    fl = box("fl", (4, .1, 4), (0, -.05, 0), "floor", 0); wl = box("wl", (.1, 3, 5), (-X - .05, 1, 0), "floor", 0); rl = box("rl", (bw + .02, .3, bl), (bx, .30, bz), "wood", 0); cloth("duvet", p.reshape(-1, 3), nx, ny, "fabric_duvet", [mt, fl, wl, rl], 42, thick=.022, stiff=1.2)
    for o in (fl, wl, rl): STATIC.remove(o); bpy.data.objects.remove(o)
    # nightstand between bed foot and door side + lamp + digital clock
    nx0, nz0 = -1.72, -.62; box("ns", (.46, .48, .40), (nx0, .30, nz0), "wood", .012); box("nsTop", (.50, .03, .44), (nx0, .555, nz0), "wood", .01)
    for y in (.40, .20): box("dr", (.02, .17, .34), (nx0 + .235, y, nz0), "wood", .006); lathe("kn", [(0, -.012), (.012, 0), (0, .012)], (nx0 + .255, y, nz0), "chrome", 10)
    box("clock_body", (.10, .075, .20), (nx0 + .10, .608, nz0 + .06), "plastic", .012); mesh("clock_screen", [(nx0 + .1515, .578, nz0 + .15), (nx0 + .1515, .578, nz0 - .03), (nx0 + .1515, .638, nz0 - .03), (nx0 + .1515, .638, nz0 + .15)], [[0, 1, 2, 3]], "emis", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    lathe("glass", [(0, .001), (.030, .001), (.034, .11), (.032, .11), (.029, .006), (0, .006)], (nx0 - .08, .571, nz0 - .12), "iv")
    # desk, chair, laptop, books, shelf, lamp on the east wall
    dx, dz = 1.76, 1.02; box("desk", (.64, .035, 1.30), (dx, .74, dz), "wood", .008); [box("dl", (.05, .72, .05), (x, .36, z), "blackmetal", .004) for x in (dx - .27, dx + .27) for z in (dz - .6, dz + .6)]; box("ddr", (.50, .13, .42), (dx + .02, .655, dz + .38), "wood", .006); box("db", (.02, .30, 1.2), (dx + .29, .55, dz), "wood", .004)
    lathe("lampB", [(0, 0), (.075, 0), (.078, .012), (.02, .022), (.012, .03), (0, .03)], (dx + .12, .757, dz + .50), "blackmetal"); tube("lampA", [(dx + .12, .78, dz + .50), (dx + .17, 1.02, dz + .47), (dx + .05, 1.20, dz + .38), (dx - .04, 1.19, dz + .33)], .008, "blackmetal")
    sh = lathe("lamp_shade", [(.018, .07), (.03, .068), (.05, .04), (.085, -.02), (.083, -.02), (.046, .036), (.016, .06)], (dx - .05, 1.16, dz + .32), "blackmetal"); lathe("lamp_bulb", [(0, .03), (.018, .02), (.024, 0), (.016, -.018), (0, -.024)], (dx - .05, 1.165, dz + .32), "emis", 16, False)
    box("lapB", (.24, .014, .34), (dx - .06, .765, dz - .18), "blackmetal", .004); box("lapS", (.012, .22, .34), (dx + .09, .872, dz - .18), "blackmetal", .004, rot=(0, 0, -14)); 
    for i, (m, a, t) in enumerate((("bookA", 8, .035), ("bookB", -12, .028), ("bookC", 4, .022))): box("bk", (.17, t, .24), (dx + .10, .757 + [.018, .051, .078][i], dz + .22 - .02 * i), m, .003, rot=(0, a, 0))
    box("shelf", (.22, .025, 1.10), (X - .11, 1.62, dz), "wood", .005); [box("br", (.16, .12, .02), (X - .08, 1.55, z), "blackmetal", .003) for z in (dz - .42, dz + .42)]; z = dz - .50
    while z < dz + .22: t = rng.uniform(.018, .042); h = rng.uniform(.17, .25); box("bk", (.15, h, t), (X - .10, 1.633 + h / 2, z + t / 2), rng.choice(["bookA", "bookB", "bookC", "bookD"]), .003, rot=(rng.uniform(-1, 2), 0, 0)); z += t + .002
    lathe("pot", [(0, 0), (.045, 0), (.06, .09), (.054, .09), (.04, .02), (0, .02)], (X - .10, 1.633, dz + .40), "bookC"); [tube("pl", [(X - .10, 1.70, dz + .40), (X - .10 + .05 * np.cos(a), 1.82, dz + .40 + .05 * np.sin(a)), (X - .10 + .12 * np.cos(a), 1.80 + .05 * np.sin(a * 3), dz + .40 + .12 * np.sin(a))], [.004, .012, .001], "leaf", n=5) for a in np.linspace(0, 6, 9)]
    chx, chz = 1.22, .92; box("seat", (.42, .04, .42), (chx, .46, chz), "wood", .015, rot=(0, 24, 0)); r = np.radians(24); rt = lambda x, z: (chx + x * np.cos(r) + z * np.sin(r), chz - x * np.sin(r) + z * np.cos(r))
    for a, b in ((-.18, -.18), (.18, -.18), (-.18, .18), (.18, .18)): x, z = rt(a, b); tube("cl", [(x, 0, z), (x, .45 if a > 0 else .96, z)], .017, "wood")
    for y in (.68, .80, .92): x, z = rt(-.18, 0); box("cb", (.022, .07, .36), (x, y, z), "wood", .008, rot=(0, 24, 0))
    # mirror on east wall
    my, mz = 1.22, -1.15
    for s, c in (((.035, 1.52, .06), (X - .02, my, mz - .36)), ((.035, 1.52, .06), (X - .02, my, mz + .36)), ((.035, .06, .78), (X - .02, my + .76, mz)), ((.035, .06, .78), (X - .02, my - .76, mz))): box("mf", s, c, "wood", .010)
    mesh("mirror_glass", [(X - .025, my - .74, mz - .34), (X - .025, my - .74, mz + .34), (X - .025, my + .74, mz + .34), (X - .025, my + .74, mz - .34)], [[0, 1, 2, 3]], "mirror", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # wall clock beside the door
    ccx, ccy = -.28, 1.95; k = 28; [tube("wc", [(ccx + .155 * np.cos(a), ccy + .155 * np.sin(a), -Z + .035) for a in np.linspace(0, 2 * np.pi, 33)], .014, "wood")]; mesh("wallclock_face", [(ccx - .15, ccy - .15, -Z + .022), (ccx + .15, ccy - .15, -Z + .022), (ccx + .15, ccy + .15, -Z + .022), (ccx - .15, ccy + .15, -Z + .022)], [[0, 1, 2, 3]], "paper", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for n, l, w in (("hand_h", .075, .010), ("hand_m", .115, .007), ("hand_s", .125, .003)): box(n, (w, l * 1.2, .003), (ccx, ccy + l * .42, -Z + dict(hand_h=.030, hand_m=.035, hand_s=.040)[n]), "blackmetal" if n != "hand_s" else "bookA", 0, False, pivot=(ccx, ccy, -Z + .03))
    # rug, posters, fan, clutter
    grid("rug", (-.62, .012, 1.05), (1.5, 0, 0), (0, 0, -2.1), "rug", .06, disp=.006, uvs=2.1)
    for m, c, s in (("bookB", (-X + .012, 1.62, .55), (.012, .62, .44)), ("bookA", (-X + .012, 1.55, 1.15), (.012, .42, .30)), ("paper", (-1.15, 1.55, -Z + .012), (.36, .50, .012))): box("poster", s, c, m, .002); 
    box("switch", (.08, .12, .012), (.27, 1.22, -Z + .008), "white", .004); box("cable", (.008, 1.5, .008), (.27, 2.04, -Z + .008), "white", 0)
    fb = [lathe("hub", [(0, .05), (.07, .045), (.09, 0), (.07, -.045), (0, -.055)], (0, Hh - .36, .1), "blackmetal", 24, False)]; tube("rod", [(0, Hh, .1), (0, Hh - .33, .1)], .012, "blackmetal"); 
    for i in range(3): a = i * 120; r = np.radians(a); fb.append(box("bl", (.52, .008, .12), (.36 * np.cos(r), Hh - .37, .1 - .36 * np.sin(r)), "wood", .003, False, rot=(6, a, 0)))
    join(fb, "fan", (0, Hh - .36, .1))
    pillow("shirtpile", (.95, .05, 1.55), (.42, .12, .36), "fabric_duvet", (0, 30, 0)); [box("shoe", (.09, .07, .25), (x, .036, -.52), "rubber", .03, rot=(0, a, 0)) for x, a in ((-.72, 8), (-.86, -14))]
    # corridor outside the door
    cz0, cz1 = -Z - .16, -6.6
    grid("cfl", (-.35, 0, cz0), (2.4, 0, 0), (0, 0, cz1 - cz0), "concrete", .12, disp=.004, uvs=1.8); grid("cW", (-.35, 0, cz0), (0, 0, cz1 - cz0), (0, 2.6, 0), "plaster", .08, disp=.012); grid("cE", (2.05, 0, cz1), (0, 0, cz0 - cz1), (0, 2.6, 0), "plaster", .08, disp=.012); grid("cEnd", (-.35, 0, cz1), (2.4, 0, 0), (0, 2.6, 0), "plaster", .08, disp=.012); grid("cC", (-.35, 2.6, cz1), (2.4, 0, 0), (0, 0, cz0 - cz1), "ceiling", .12, disp=.01)
    grid("cN", (2.05, 0, cz0), (-2.4, 0, 0), (0, 2.6, 0), "plaster", .08, [(2.05 - DX1 - .07, 2.05 - DX0 + .07, 0, DH + .07)], .01); box("edoor", (.86, 2.04, .05), (.85, 1.02, cz1 + .03), "door", .01); tube("cord", [(.85, 2.6, -4.3), (.85, 2.22, -4.3)], .004, "blackmetal"); lathe("corr_bulb", [(0, .05), (.014, .045), (.030, .01), (.026, -.02), (0, -.036)], (.85, 2.17, -4.3), "emis", 16, False); lathe("sock", [(0, .09), (.018, .09), (.018, .045), (0, .045)], (.85, 2.17, -4.3), "blackmetal", 12)
    lights = {"moon": [("A", (cx, cy + .15, Z + .22), (ww, wh), (0, 0, -1), (.42, .62, 1), 26)], "lamp": [("P", (dx - .05, 1.10, dz + .32), .03, None, (1, .62, .30), 7)], "corr": [("P", (.85, 2.10, -4.3), .04, None, (1, .55, .24), 22)]}
    return lights, dict(corr=lambda: bpy.data.objects["door_leaf"].rotation_euler.__setitem__(2, math.radians(-82)))

def join(parts, name, pivot):
    for p in parts: DYN.remove(p) if p in DYN else None
    bpy.ops.object.select_all(action="DESELECT"); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = parts[0]; o.name = name
    bpy.context.scene.cursor.location = y2z(pivot).tolist(); bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); DYN.append(o); return o

# ================================================================== HOSPITAL
def hospital():
    X, Z, H = 2.3, 2.6, 2.75
    grid("hf", (-X, 0, Z), (2 * X, 0, 0), (0, 0, -2 * Z), "tile", .15, disp=0, uvs=2.0); grid("hc", (-X, H, -Z), (2 * X, 0, 0), (0, 0, 2 * Z), "white", .2, disp=.002)
    grid("hN", (-X, 0, -Z), (2 * X, 0, 0), (0, H, 0), "hwall", .12, [(2.45, 3.45, 0, 2.1)], disp=.002); grid("hS", (X, 0, Z), (-2 * X, 0, 0), (0, H, 0), "hwall", .12, disp=.002); grid("hW", (-X, 0, Z), (0, 0, -2 * Z), (0, H, 0), "hwall", .12, [(1.6, 3.6, .95, 2.25)], disp=.002); grid("hE", (X, 0, -Z), (0, 0, 2 * Z), (0, H, 0), "hwall", .12, disp=.002)
    for c, s in (((0, .95, Z - .012), (2 * X, .10, .024)), ((X - .012, .95, 0), (.024, .10, 2 * Z)), ((-.1, .95, -Z + .012), (0.5, .10, .024))): box("band", s, c, "hgreen", .008)
    box("hdoor", (.98, 2.08, .045), (.65, 1.04, -Z - .02), "hgreen", .008); box("hdw", (.22, .5, .05), (.80, 1.5, -Z - .018), "iv", .004); [box("hj", (.06, 2.16, .12), (x, 1.08, -Z), "metal", .006) for x in (.12, 1.18)]; box("hj", (1.12, .06, .12), (.65, 2.13, -Z), "metal", .006); tube("hh", [(.28, 1.2, -Z + .02), (.28, 1.2, -Z + .06), (.28, .95, -Z + .06), (.28, .95, -Z + .02)], .010, "chrome")
    # window with blinds (west)
    for z in (-1.0, 0, 1.0): box("hw", (.06, 1.3, .05), (-X - .02, 1.6, z), "metal", .005)
    for y in (.96, 2.24): box("hw", (.06, .05, 2.0), (-X - .02, y, 0), "metal", .005)
    for i in range(24): box("slat", (.045, .003, 1.96), (-X + .05, 1.0 + i * .052, 0), "white", 0, rot=(0, 0, 32))
    mesh("sky_panel", [(-X - .25, .6, 1.4), (-X - .25, .6, -1.4), (-X - .25, 2.6, -1.4), (-X - .25, 2.6, 1.4)], [[0, 1, 2, 3]], "emis", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # ceiling light panels
    for i, z in enumerate((-1.1, .75)): box("lpf", (1.26, .03, .66), (.0, H - .012, z), "metal", .004); mesh(f"panel{i}", [(-.6, H - .029, z - .3), (.6, H - .029, z - .3), (.6, H - .029, z + .3), (-.6, H - .029, z + .3)], [[0, 1, 2, 3]], "emis", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # bed: head at south wall (z+), patient lies along z
    bx, by = 0, .62; box("frame", (.92, .07, 2.05), (bx, by - .13, 1.32), "metal", .015); box("base", (.60, .18, 1.5), (bx, .32, 1.32), "blackmetal", .03); [(tube("leg", [(x, .10, z), (x, by - .15, z)], .018, "metal"), box("cast", (.035, .10, .09), (x, .05, z), "rubber", .02)) for x in (-.36, .36) for z in (.48, 2.18)]
    tilt = np.radians(24); mt1 = box("mat1", (.86, .13, 1.22), (bx, by - .01, .93), "white", .04, seg=4); L = .80; mt2 = box("mat2", (.86, .13, L), (bx, by - .01 + np.sin(tilt) * L / 2, 1.53 + np.cos(tilt) * L / 2), "white", .04, seg=4, rot=(-24, 0, 0))
    pillow("hpillow", (bx, by + .285, 2.06), (.62, .17, .38), "white", (-34, 0, 0)); box("hboard", (.94, .55, .04), (bx, .92, 2.42), "hgreen", .03); box("fboard", (.92, .42, .04), (bx, .74, .30), "hgreen", .03)
    for sx in (-1, 1):
        for y in (.80, .90, 1.0): tube("bedrail", [(sx * .48, y, .75), (sx * .48, y, 1.62)], .011, "chrome")
        for z in (.75, 1.18, 1.62): tube("bedrail", [(sx * .48, .55, z), (sx * .48, 1.0, z)], .011, "chrome")
    # body-shaped support for the blanket simulation (legs + torso + feet)
    sup = [tube("s", [(sx * .10, by + .13, .42), (sx * .10, by + .13, .90), (sx * .10, by + .14, 1.40)], [.050, .060, .085], "white", n=12) for sx in (-1, 1)] + [tube("s", [(sx * .07, by + .10, 1.36), (sx * .08, by + .15, 1.60), (sx * .08, by + .27, 1.90), (sx * .04, by + .34, 2.10)], [.12, .12, .13, .08], "white", n=14) for sx in (-1, 1)] + [tube("s", [(sx * .10, by + .10, .43), (sx * .12, by + .25, .42)], [.045, .035], "white", n=10) for sx in (-1, 1)]
    nx, ny = 56, 66; gx, gz = np.meshgrid(np.linspace(-.60, .60, nx), np.linspace(.36, 1.80, ny), indexing="ij"); p = np.stack([gx, by + .36 + np.maximum(0, gz - 1.4) * .5 + .012 * vnoise(np.stack([gx * 5, gz * 5, gx * 0], -1)), gz], -1); cloth("hblanket", p.reshape(-1, 3), nx, ny, "fabric_sheet", [mt1, mt2] + sup, 40, thick=.012, stiff=.5)
    for o in sup: STATIC.remove(o); bpy.data.objects.remove(o)
    # monitor on stand (patient's left), IV pole (right), cabinet, chair, curtain track
    mx, mz = 1.02, 1.95; tube("ms", [(mx, .05, mz), (mx, 1.25, mz)], .018, "chrome"); lathe("mb", [(0, .06), (.05, .06), (.20, .03), (.22, 0), (0, 0)], (mx, 0, mz), "blackmetal"); r = -38
    box("monitor", (.40, .32, .10), (mx, 1.42, mz), "white", .02, rot=(0, 180 + r, 0)); a = np.radians(180 + r); R = lambda x, y, z: (mx + x * np.cos(a) + z * np.sin(a), 1.42 + y, mz - x * np.sin(a) + z * np.cos(a)); mesh("monitor_screen", [R(-.175, -.12, .0515), R(.175, -.12, .0515), R(.175, .135, .0515), R(-.175, .135, .0515)], [[0, 1, 2, 3]], "emis", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    box("pump", (.20, .26, .14), (mx, .98, mz - .02), "hgreen", .02, rot=(0, 180 + r, 0)); tube("mcab", [(mx - .1, 1.3, mz), (.72, .98, 1.9), (.55, .90, 1.72), (.36, .86, 1.62)], .005, "rubber"); tube("mcab2", [(mx - .08, 1.28, mz), (.70, .90, 1.75), (.50, .84, 1.5), (.33, .82, 1.42)], .004, "bookA")
    ix, iz = -.82, 1.80; tube("ivp", [(ix, .04, iz), (ix, 2.05, iz)], .012, "chrome"); tube("ivh", [(ix - .12, 1.98, iz), (ix - .10, 2.05, iz), (ix + .10, 2.05, iz), (ix + .12, 1.98, iz)], .006, "chrome"); [tube("ivl", [(ix, .06, iz), (ix + .26 * np.cos(q), .04, iz + .26 * np.sin(q))], .012, "metal") for q in np.linspace(0, 2 * np.pi, 5, endpoint=False)]
    pillow("ivbag", (ix + .11, 1.83, iz), (.13, .05, .22), "iv", (90, 0, 0), False); lathe("drip", [(0, .035), (.012, .03), (.012, -.03), (0, -.035)], (ix + .11, 1.66, iz), "iv", 12, False); tube("ivt", [(ix + .11, 1.62, iz), (ix + .10, 1.2, iz - .03), (-.66, .92, 1.62), (-.48, .93, 1.5), (-.30, .83, 1.40)], .003, "iv")
    box("cab", (.45, .75, .45), (-1.10, .375, 2.32), "white", .012); box("cabt", (.48, .02, .48), (-1.10, .765, 2.32), "metal", .005); lathe("jug", [(0, 0), (.045, 0), (.05, .18), (.046, .18), (.04, .01), (0, .01)], (-1.05, .776, 2.28), "iv"); box("chairS", (.46, .05, .46), (1.65, .45, .2), "hgreen", .02); box("chairB", (.04, .42, .46), (1.88, .74, .2), "hgreen", .02); [tube("chl", [(x, 0, z), (x, .45, z)], .012, "chrome") for x in (1.45, 1.86) for z in (0, .4)]
    tube("trk", [(-1.6, 2.5, -.15), (1.6, 2.5, -.15)], .012, "metal"); curtain("hcurtain", 1.15, 2.05, -.15, .35, 2.49, 10, .035, True); STATIC[-1].data.materials[0] = M("hgreen")
    lights = {"ceil": [("A", (0, H - .05, z), (1.2, .6), (0, -1, 0), (.86, .97, 1), 34) for z in (-1.1, .75)], "dawn": [("A", (-X - .12, 1.6, 0), (2, 1.3), (1, 0, 0), (.55, .72, 1), 22)]}
    return lights, {}

# ================================================================== EXTERIOR
def tree(name, seed, h=5.5, leaves=900):
    r = np.random.default_rng(seed); segs = []; tips = []
    def grow(p, d, L, rad, lv):
        pts = [p]; rs = [rad]; q, e = p.copy(), d.copy()
        for i in range(4): e = e + r.normal(0, .16 + .05 * lv, 3) + np.array([0, .05 if lv else .1, 0]); e /= np.linalg.norm(e); q = q + e * L / 4; pts.append(q.copy()); rs.append(rad * (1 - .11 * (i + 1)))
        segs.append((pts, rs, max(4, 9 - 2 * lv)))
        if lv >= 3: tips.extend(pts[2:]); return
        for _ in range([5, 4, 3][lv]): k = r.uniform(.45, 1); i = min(int(k * 4), 3); b = pts[i] + (pts[i + 1] - pts[i]) * (k * 4 - i); s = r.normal(0, 1, 3); s -= (s @ e) * e; s /= np.linalg.norm(s); nd = e * .55 + s * .85 + np.array([0, .12, 0]); grow(b, nd / np.linalg.norm(nd), L * r.uniform(.52, .74), rs[i] * .55, lv + 1)
    grow(np.zeros(3), np.array([0, 1., 0]), h * .42, h * .028, 0); parts = [tube("b", a, np.array(b), "bark", False, n) for a, b, n in segs]; trunk = join(parts, name + "_trunk", (0, 0, 0)); T = np.array(tips); V, F, U = [], [], []
    for i in range(leaves): c = T[r.integers(len(T))] + r.normal(0, .16, 3); a, b = r.normal(0, 1, (2, 3)); a /= np.linalg.norm(a); b -= (b @ a) * a; b /= np.linalg.norm(b); s = r.uniform(.10, .20); n = len(V); V += [c - a * s - b * s, c + a * s - b * s, c + a * s + b * s, c - a * s + b * s]; F.append([n, n + 1, n + 2, n + 3]); U += [(0, 0), (1, 0), (1, 1), (0, 1)]
    mesh(name + "_leaves", V, F, "leaf", False, uv=U)

def exterior():
    # two-storey house facade facing +z; Aarav's window is upper right
    W, Hh = 9.0, 7.2; wins = [(-3.0, 1.0, 1.3, 1.5), (3.0, 1.0, 1.3, 1.5), (-3.0, 4.15, 1.5, 1.5), (0, 4.15, 1.2, 1.5), (3.0, 4.15, 1.6, 1.5)]; holes = [(x + W / 2 - w / 2, x + W / 2 + w / 2, y, y + h) for x, y, w, h in wins] + [(W / 2 - .55, W / 2 + .55, 0, 2.2)]
    grid("fac", (-W / 2, 0, 0), (W, 0, 0), (0, Hh, 0), "plaster", .16, holes, .02, 3.0); grid("facL", (-W / 2, 0, -7), (0, 0, 7), (0, Hh, 0), "plaster", .3, disp=.02); grid("facR", (W / 2, 0, 0), (0, 0, -7), (0, Hh, 0), "plaster", .3, disp=.02)
    box("band", (W + .1, .22, .12), (0, 3.4, .04), "concrete", .02); box("par", (W + .3, .5, .3), (0, Hh + .2, 0), "concrete", .03); box("roof", (W, .1, 7), (0, Hh, -3.5), "concrete", 0); box("edoor", (1.1, 2.2, .06), (0, 1.1, -.12), "wood", .01); box("step", (2.0, .16, 1.0), (0, .08, .5), "concrete", .02); box("canopy", (2.0, .12, 1.1), (0, 2.5, .55), "concrete", .02)
    for i, (x, y, w, h) in enumerate(wins):
        box("ws", (w + .3, .09, .30), (x, y - .04, .08), "concrete", .015); box("wh", (w + .3, .08, .40), (x, y + h + .05, .14), "concrete", .015)
        for xx in (x - w / 2 + .03, x, x + w / 2 - .03): box("wf", (.06, h, .06), (xx, y + h / 2, -.05), "white", .008)
        for yy in (y + .03, y + h * .68, y + h - .03): box("wf", (w, .06, .06), (x, yy, -.05), "white", .008)
        mesh(f"xwin{i}", [(x - w / 2, y, -.08), (x + w / 2, y, -.08), (x + w / 2, y + h, -.08), (x - w / 2, y + h, -.08)], [[0, 1, 2, 3]], "emis", False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        if y > 3: [tube("gr", [(xx, y, .03), (xx, y + h, .03)], .008, "blackmetal") for xx in np.linspace(x - w / 2 + .1, x + w / 2 - .1, 6)]
    tube("pipe", [(4.2, 0, .12), (4.2, Hh, .12)], .05, "metal"); tube("pipe", [(-4.2, 0, .12), (-4.2, Hh, .12)], .05, "metal"); lathe("tank", [(0, 1.3), (.3, 1.3), (.55, 1.15), (.6, 0), (0, 0)], (-2.6, Hh + .1, -2), "blackmetal")
    grid("ground", (-16, 0, 16), (32, 0, 0), (0, 0, -24), "soil", .25, disp=.05, uvs=3.0, freq=.6); grid("path", (-.8, .03, 14), (1.6, 0, 0), (0, 0, -13.2), "concrete", .15, disp=.015, uvs=2.0)
    for sx in (-1, 1):
        grid("bw", (sx * 9 if sx < 0 else 1.5, 0, 9), (7.5, 0, 0), (0, 1.5, 0), "brick", .2, disp=.01, uvs=1.6); box("bwc", (7.6, .1, .3), (sx * 5.25, 1.54, 9), "concrete", .02); box("gp", (.45, 2.1, .45), (sx * 1.5, 1.05, 9), "brick", .02, uvs=1.6); box("gpc", (.55, .1, .55), (sx * 1.5, 2.13, 9), "concrete", .02)
    tube("pole", [(-5.6, 0, 7), (-5.6, 5.2, 7), (-5.4, 5.6, 7), (-4.7, 5.75, 7)], .06, "blackmetal", n=12); lathe("street_lamp", [(0, .08), (.10, .06), (.20, -.04), (.16, -.06), (0, -.07)], (-4.6, 5.70, 7), "emis", 18, False)
    tree("treeA", 4); tree("treeB", 9, 4.6, 800)
    V, F, U = [], [], []; r = np.random.default_rng(1)
    for i in range(520): d = r.normal(0, 1, 3); d[1] = abs(d[1]); d /= np.linalg.norm(d); c = d * [.62, .55, .62] * r.uniform(.75, 1.05); a, b = r.normal(0, 1, (2, 3)); a /= np.linalg.norm(a); b -= (b @ a) * a; b /= np.linalg.norm(b); s = r.uniform(.05, .10); n = len(V); V += [c - a * s - b * s, c + a * s - b * s, c + a * s + b * s, c - a * s + b * s]; F.append([n, n + 1, n + 2, n + 3]); U += [(0, 0), (1, 0), (1, 1), (0, 1)]
    mesh("bush", V, F, "leaf", False, uv=U); V, F, U = [], [], []
    for i in range(14): a = r.uniform(0, 6.28); rr = r.uniform(0, .10); h = r.uniform(.14, .34); b = np.array([rr * np.cos(a), 0, rr * np.sin(a)]); w = np.array([np.cos(a + 1.5), 0, np.sin(a + 1.5)]) * .006; l = np.array([np.cos(a), 0, np.sin(a)]) * h * .5; n = len(V); V += [b - w, b + w, b + w * .8 + l * .25 + [0, h * .55, 0], b - w * .8 + l * .25 + [0, h * .55, 0], b + l + [0, h, 0]]; F += [[n, n + 1, n + 2, n + 3], [n + 3, n + 2, n + 4]]; U += [(0, 0), (1, 0), (1, .55), (0, .55), (.5, 1)]
    mesh("grass", V, F, "leaf", False, uv=U)
    return {"street": [("P", (-4.6, 5.5, 7), .15, None, (1, .62, .28), 500)]}, {}

# ================================================================== PROPS
def props():
    w, h, t = .0735, .156, .0082; box("phone_body", (w, h, t), (0, 0, 0), "blackmetal", .0038, False, seg=4)
    def rr(name, W, Hh, z, r, mt, sg=1): a = np.linspace(0, np.pi / 2, 6); c = [(W / 2 - r, Hh / 2 - r, 0), (-W / 2 + r, Hh / 2 - r, 90), (-W / 2 + r, -Hh / 2 + r, 180), (W / 2 - r, -Hh / 2 + r, 270)]; v = np.array([[cx + r * np.cos(q + np.radians(o)), cy + r * np.sin(q + np.radians(o)), z] for cx, cy, o in c for q in a]); mesh(name, v, [list(range(len(v)))[::sg]], mt, False, uv=np.stack([v[:, 0] / W + .5, v[:, 1] / Hh + .5], -1))
    rr("phone_screen", w - .006, h - .007, t / 2 + .0002, .008, "emis"); box("phone_cam", (.024, .038, .002), (-.017, .052, -t / 2 - .0008), "plastic", .004, False); [lathe(f"phone_lens{i}", [(0, .0012), (.0055, .001), (.0065, -.001), (0, -.001)], (0, 0, 0), "chrome", 16, False, pivot=(0, 0, 0)) for i in range(0)]
    rr("photo_front", .10, .14, .0004, .002, "photo"); rr("photo_back", .10, .14, -.0004, .002, "paper", -1)
    return {}, {}

# ================================================================== bake + export
def add_light(kind, pos, size, d, col, e):
    l = bpy.data.lights.new("L", "AREA" if kind == "A" else "POINT"); l.energy = e; l.color = col
    if kind == "A": l.shape = "RECTANGLE"; l.size, l.size_y = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new("L", l); o.location = y2z(pos).tolist(); bpy.context.scene.collection.objects.link(o)
    if d: from mathutils import Vector; o.rotation_euler = Vector(y2z(d).tolist()).to_track_quat("-Z", "Y").to_euler()
    return o

def bake(st, lights, prep, name, spp, res=1024):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = spp; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 4; s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    import cv2
    im = bpy.data.images.new("lm", res, res, float_buffer=True)
    for m in st.data.materials: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n
    for o in DYN: 
        if any(k in o.name for k in ("glass", "screen", "panel", "bulb", "sky", "xwin", "grass", "bush", "tree", "lamp")): o.hide_render = True
    st.data.uv_layers.active = st.data.uv_layers["LM"]; bpy.ops.object.select_all(action="DESELECT"); st.select_set(True); bpy.context.view_layer.objects.active = st
    for g, ls in lights.items():
        t = time.time(); os_ = [add_light(*l) for l in ls]; saved = {o.name: tuple(o.rotation_euler) for o in DYN}; prep.get(g, lambda: None)()
        soft = g in ("moon", "dawn", "ceil"); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"INDIRECT", "DIRECT"} if soft else {"INDIRECT"}, margin=6, use_clear=True)
        a = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(res, res, 4)[..., :3].copy(); a = np.minimum(a, np.percentile(a, 99.8)); a = cv2.bilateralFilter(cv2.medianBlur(a, 3), 7, .25 * a.mean() + .02, 2.5)
        mx = max(float(np.percentile(a, 99.7)), 1e-4); e = np.sqrt(np.clip(a / mx, 0, 1)); e = (e * 255 + rng.random(e.shape) * .999).astype(np.uint8)
        from PIL import Image; Image.fromarray(np.flipud(e)).save(f"{OUT}/{name}_lm_{g}.webp", quality=94); print("LM", name, g, "scale %.4f" % mx, "mean %.4f" % a.mean(), round(time.time() - t, 1), "s", flush=True); LM[g] = mx
        [bpy.data.objects.remove(o) for o in os_]
        for o in DYN: o.rotation_euler = saved[o.name]
LM = {}

if __name__ == "__main__":
    name = sys.argv[1]; spp = int(sys.argv[sys.argv.index("--bake") + 1]) if "--bake" in sys.argv else 0
    bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time(); lights, prep = globals()[name](); print("built", name, len(STATIC), "static", len(DYN), "dynamic", round(time.time() - t0, 1), "s")
    if STATIC:
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in STATIC]; bpy.context.view_layer.objects.active = STATIC[0]; bpy.ops.object.join(); st = STATIC[0]; st.name = "static"; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        st.data.uv_layers.new(name="LM"); st.data.uv_layers.active = st.data.uv_layers["LM"]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT"); print("unwrapped", len(st.data.polygons), round(time.time() - t0, 1), "s", flush=True)
        if spp: bake(st, lights, prep, name, spp)
        for m in st.data.materials:
            for n in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]: m.node_tree.nodes.remove(n)
        st.data.uv_layers.active = st.data.uv_layers["UVMap"]; st.data.uv_layers["UVMap"].active_render = True
        if LM:
            import json; p = f"{OUT}/lightmaps.json"; d = json.load(open(p)) if os.path.exists(p) else {}; d[name] = {k: round(float(v), 5) for k, v in LM.items()}; json.dump(d, open(p, "w"), indent=1)
    for o in bpy.data.objects: o.hide_render = False
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", export_yup=True, export_extras=True, export_animations=False, export_attributes=False)
    if "--blend" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/{name}.blend")
    print("wrote", name, round(os.path.getsize(f"{OUT}/{name}.glb") / 1e6, 1), "MB", round(time.time() - t0, 1), "s")
