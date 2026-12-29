#!/usr/bin/env python3
"""Stage B1 - procedural cast builder (Blender as a Python module).

Each cast member is a parameter set applied to the CC0 MakeHuman base mesh, so
every shot uses exactly the same proportions. Generates: subdivided skin mesh
with facial morphs, eyes, lashes, teeth, tongue, strand-card hair and brows, and
cloth-simulated clothing, all skinned to one 53-bone game skeleton.

usage: build_character.py <aarav|doctor|nurse|mother|child|all> [--preview]
out:   ../assets/<name>.glb
"""
import bpy, bmesh, gzip, json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("MPFB_DATA", "/home/user/makehumancommunity/mpfb2/src/mpfb/data")
OUT = os.path.join(HERE, "..", "assets"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

RACE = {"caucasian": .55, "asian": .15, "african": .30}      # South-Asian blend
CAST = {
 "aarav": dict(gender=1, age=.48, muscle=.5, weight=.47, height=.56, prop=.8, hair="crop", top="tee_long", hair_len=1.0,
    detail={"head/head-oval":.15,"head/head-square":.12,"head/head-scale-vert-decr":.22,"forehead/forehead-scale-vert-decr":.25,"eyes/{s}-eye-scale-incr":.28,"eyes/{s}-eye-eyefold-concave":.35,
            "nose/nose-scale-horiz-decr":.12,"nose/nose-hump-incr":.16,"nose/nose-point-width-decr":.15,"chin/chin-height-decr":.38,"chin/chin-width-incr":.10,"chin/chin-bones-incr":.25,"chin/chin-prominent-incr":.12,
            "cheek/{s}-cheek-bones-incr":.30,"cheek/{s}-cheek-inner-decr":.15,"mouth/mouth-scale-horiz-decr":.22,"mouth/mouth-lowerlip-volume-incr":.22,"mouth/mouth-upperlip-volume-incr":.12,"mouth/mouth-philtrum-volume-incr":.45,
            "mouth/mouth-cupidsbow-incr":.40,"mouth/mouth-laugh-lines-in":.20,"eyes/{s}-eye-bag-incr":.18,"neck/neck-scale-vert-incr":.12,"neck/neck-scale-horiz-incr":.12,"torso/measure-shoulder-dist-decr":.30}),
 "doctor": dict(gender=1, age=.80, muscle=.5, weight=.62, height=.55, prop=.6, hair="side", top="coat", hair_len=.8,
    detail={"head/head-square":.35,"nose/nose-scale-depth-incr":.35,"nose/nose-hump-incr":.35,"eyes/{s}-eye-bag-incr":.5,"chin/chin-width-incr":.3,
            "eyes/{s}-eye-scale-incr":.1,"chin/chin-height-decr":.25,"mouth/mouth-philtrum-volume-incr":.4,"mouth/mouth-laugh-lines-in":.5,"mouth/mouth-cupidsbow-incr":.25,"torso/measure-shoulder-dist-decr":.25}),
 "nurse": dict(gender=0, age=.5, muscle=.45, weight=.45, height=.5, prop=.8, hair="bun", top="tee", hair_len=1.0,
    detail={"head/head-oval":.4,"eyes/{s}-eye-scale-incr":.3,"mouth/mouth-philtrum-volume-incr":.4,"mouth/mouth-cupidsbow-incr":.35}),
 "mother": dict(gender=0, age=.58, muscle=.45, weight=.52, height=.5, prop=.8, hair="bun", loose=True, top="tee_long", hair_len=1.0,
    detail={"head/head-round":.3,"eyes/{s}-eye-scale-incr":.35,"mouth/mouth-lowerlip-volume-incr":.2,"chin/chin-width-decr":.35,"chin/chin-height-decr":.15,"nose/nose-scale-horiz-decr":.25}),
 "child": dict(gender=1, age=.235, muscle=.45, weight=.50, height=.5, prop=.7, hair="crop", top="tee", hair_len=.85,
    detail={"head/head-round":.45,"cheek/{s}-cheek-volume-incr":.35,"eyes/{s}-eye-scale-incr":.45,"mouth/mouth-scale-horiz-decr":.2,"nose/nose-scale-vert-decr":.2}),
}
# morph name -> expression units
MORPHS = {
 "blinkL":["eye-left-closure"],"blinkR":["eye-right-closure"],"wideL":["eye-left-opened-up"],"wideR":["eye-right-opened-up"],
 "slit":["eye-left-slit","eye-right-slit"],
 "browDown":["eyebrows-left-down","eyebrows-right-down"],"browInner":["eyebrows-left-inner-up","eyebrows-right-inner-up"],
 "browOuter":["eyebrows-left-extern-up","eyebrows-right-extern-up"],"browUp":["eyebrows-left-up","eyebrows-right-up"],
 "open":["mouth-open"],"smile":["mouth-corner-puller"],"frown":["mouth-depression"],"grimace":["mouth-depression-retraction"],
 "lipUp":["mouth-elevation"],"evert":["mouth-eversion"],"part":["mouth-parling"],"partLate":["mouth-part-later"],
 "protrude":["mouth-protusion"],"purse":["mouth-pursing"],"retract":["mouth-retraction"],"press":["mouth-compression"],
 "snarl":["mouth-upward-retraction","nose-left-elevation","nose-right-elevation"],"flare":["nose-left-dilatation","nose-right-dilatation"],
 "platysma":["neck-platysma"],
}

# ------------------------------------------------------------------ mesh IO
def load_obj():
    v, vt, faces, uvs, grp, g = [], [], [], [], [], ""
    for ln in open(f"{DATA}/3dobjs/base.obj"):
        t = ln.split()
        if not t: continue
        if t[0] == "v": v.append([float(x) for x in t[1:4]])
        elif t[0] == "vt": vt.append([float(x) for x in t[1:3]])
        elif t[0] == "g": g = t[1]
        elif t[0] == "f":
            p = [c.split("/") for c in t[1:]]
            f = [int(c[0]) - 1 for c in p]; u = [int(c[1]) - 1 if len(c) > 1 and c[1] else 0 for c in p]
            if len(f) == 4 and f[3] == f[0]: f, u = f[:3], u[:3]
            faces.append(f); uvs.append(u); grp.append(g)
    return np.array(v), np.array(vt), faces, uvs, np.array(grp)

BASE, VT, FACES, FUV, FGRP = load_obj()
N = len(BASE)

_cache = {}
def target(path):
    if path in _cache: return _cache[path]
    fn = f"{DATA}/targets/{path}.target.gz"
    d = np.zeros((N, 3))
    if os.path.exists(fn):
        for ln in gzip.open(fn, "rt"):
            t = ln.split()
            if len(t) == 4 and t[0] != "#": d[int(t[0])] = [float(x) for x in t[1:]]
    elif "proportions" not in path and "height" not in path: print("missing target", path)
    _cache[path] = d
    return d

def macro_parts(val, names):          # piecewise linear blend between named stops
    n = len(names) - 1; x = min(max(val, 0), 1) * n; i = min(int(x), n - 1); f = x - i
    return {names[i]: 1 - f, names[i + 1]: f}

def build_shape(c):
    age = c["age"]
    ages = ({"baby": 1 - age / .1875, "child": age / .1875} if age < .1875 else
            {"child": 1 - (age - .1875) / .3125, "young": (age - .1875) / .3125} if age < .5 else
            {"young": 1 - (age - .5) / .5, "old": (age - .5) / .5})
    gen = {"male": c["gender"], "female": 1 - c["gender"]}
    mus = macro_parts(c["muscle"], ["minmuscle", "averagemuscle", "maxmuscle"])
    wei = macro_parts(c["weight"], ["minweight", "averageweight", "maxweight"])
    v = BASE.copy()
    for g, wg in gen.items():
        for a, wa in ages.items():
            if wg * wa < 1e-4: continue
            for r, wr in RACE.items(): v += wg * wa * wr * target(f"macrodetails/{r}-{g}-{a}")
            for m, wm in mus.items():
                for w, ww in wei.items():
                    k = wg * wa * wm * ww
                    if k < 1e-4: continue
                    v += k * target(f"macrodetails/universal-{g}-{a}-{m}-{w}")
                    h = c["height"]; hn = "maxheight" if h > .5 else "minheight"
                    if abs(h - .5) > .01: v += k * abs(h - .5) * 2 * target(f"macrodetails/height/{g}-{a}-{m}-{w}-{hn}")
                    p = c["prop"]; pn = "idealproportions" if p > .5 else "uncommonproportions"
                    v += k * abs(p - .5) * 2 * target(f"macrodetails/proportions/{g}-{a}-{m}-{w}-{pn}")
    for k, w in c["detail"].items():
        for s in (["l", "r"] if "{s}" in k else [""]): v += w * target(k.replace("{s}", s))
    return v

def expr(units):
    d = np.zeros((N, 3))
    for u in units:
        for r, w in RACE.items(): d += w * target(f"expression/units/{r}/{u}")
    return d

def grp_verts(name): return np.unique(np.concatenate([FACES[i] for i in np.where(FGRP == name)[0]]))
VG = json.load(open(f"{DATA}/mesh_metadata/basemesh_vertex_groups.json"))
def vg(name): return np.concatenate([np.arange(a, b + 1) for a, b in VG[name]])

# ------------------------------------------------------------------ helpers (y-up numpy <-> z-up Blender)
def y2z(a): a = np.asarray(a); return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1)
def z2y(a): a = np.asarray(a); return np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)

def new_mesh(name, verts, faces, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(y2z(verts).tolist(), [], [list(map(int, f)) for f in faces]); me.update()
    if uv is not None:
        l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o

def get_co(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)

def subdivided(verts, faces, uv, lv):
    o = new_mesh("tmp", verts, faces, uv); m = o.modifiers.new("s", "SUBSURF"); m.levels = lv; m.render_levels = lv
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o); return me

def bvh_of(verts, faces): return BVHTree.FromPolygons(y2z(verts).tolist(), [list(map(int, f)) for f in faces])

def set_attr(me, name, kind, data):
    a = me.attributes.new(name, kind, "POINT"); key = "color" if "COLOR" in kind else "value" if kind == "FLOAT" else "vector"
    a.data.foreach_set(key, np.asarray(data, np.float32).ravel())

def remap(faces, uvs, keep):
    idx = np.where(keep)[0]; fs = [FACES[i] for i in idx]; used = np.unique(np.concatenate(fs)); m = -np.ones(N, int); m[used] = np.arange(len(used))
    return used, [[m[x] for x in f] for f in fs], np.concatenate([VT[FUV[i]] for i in idx])

# ------------------------------------------------------------------ weights / skeleton
RIG = json.load(open(f"{DATA}/rigs/standard/rig.game_engine.json"))
WJ = json.load(open(f"{DATA}/rigs/standard/weights.game_engine.json"))["weights"]
BN = list(RIG)
W = np.zeros((N, len(BN)))
for j, b in enumerate(BN):
    for i, w in WJ.get(b, []): W[int(i), j] = w
W /= np.maximum(W.sum(1, keepdims=True), 1e-6)

def joint(v, e):
    if e["strategy"] == "CUBE": return v[vg(e["cube_name"])].mean(0)
    return v[e["vertex_indices"]].mean(0)

def make_rig(v, eyes):
    arm = bpy.data.armatures.new("rig"); o = bpy.data.objects.new("rig", arm); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT")
    for b in BN:
        eb = arm.edit_bones.new(b); eb.head = y2z(joint(v, RIG[b]["head"])).tolist(); eb.tail = y2z(joint(v, RIG[b]["tail"])).tolist()
        if (eb.tail - eb.head).length < .005: eb.tail = eb.head + Vector((0, 0, .05))
    for b in BN:
        p = RIG[b]["parent"]
        if p: arm.edit_bones[b].parent = arm.edit_bones[p]
    for s, c in eyes.items():
        eb = arm.edit_bones.new(f"eye_{s}"); eb.head = y2z(c).tolist(); eb.tail = (y2z(c) + np.array([0, -.03, 0])).tolist(); eb.parent = arm.edit_bones["head"]
    bpy.ops.object.mode_set(mode="OBJECT"); return o

def bind(o, rig, w, names=BN):
    top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1); tw /= np.maximum(tw.sum(1, keepdims=True), 1e-6)
    vgs = {}
    for i in range(len(w)):
        for j, x in zip(top[i], tw[i]):
            if x > .004:
                if j not in vgs: vgs[j] = o.vertex_groups.new(name=names[j])
                vgs[j].add([i], float(x), "REPLACE")
    m = o.modifiers.new("arm", "ARMATURE"); m.object = rig; o.parent = rig

def bind_one(o, rig, bone):
    g = o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    m = o.modifiers.new("arm", "ARMATURE"); m.object = rig; o.parent = rig

def nearest(verts_src, pts):
    k = KDTree(len(verts_src))
    for i, p in enumerate(verts_src): k.insert(p, i)
    k.balance(); return np.array([k.find(p)[1] for p in pts])

def add_morphs(o, base_y, deltas):
    o.shape_key_add(name="Basis", from_mix=False)
    for n, d in deltas.items():
        if np.abs(d).max() < 1e-5: continue
        k = o.shape_key_add(name=n, from_mix=False); k.data.foreach_set("co", y2z(base_y + d).astype(np.float32).ravel()); k.value = 0

def mat(name, col, rough=.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    m.use_backface_culling = False; return m

def jpg(name):
    im = bpy.data.images.load(f"{DATA}/textures/{name}.jpg", check_existing=True); a = np.empty(im.size[0] * im.size[1] * im.channels, np.float32)
    im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], -1)[..., 0]

# ------------------------------------------------------------------ cards (hair / brows)
def cards(paths, normals, widths, rnd):
    """paths: [n, seg+1, 3]; returns ribbons with uv (u across, v root->tip)."""
    n, s = paths.shape[:2]; tan = np.gradient(paths, axis=1); side = np.cross(tan, normals[:, None, :]); side /= np.linalg.norm(side, axis=2, keepdims=True) + 1e-9
    t = np.linspace(0, 1, s)[None, :, None]; w = widths[:, None, None] * (1 - .62 * t ** 2)
    L, R = paths - side * w / 2, paths + side * w / 2
    v = np.stack([L, R], 2).reshape(-1, 3); faces = []; uv = []; tl = np.linspace(0, 1, s)
    for i in range(n):
        for j in range(s - 1):
            a = (i * s + j) * 2; faces.append([a, a + 1, a + 3, a + 2]); uv += [[0, tl[j]], [1, tl[j]], [1, tl[j + 1]], [0, tl[j + 1]]]
    return v, faces, np.array(uv), np.repeat(rnd, s * 2)

def smoothstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def hair_frame(v):
    eL, eR = v[grp_verts("helper-l-eye")].mean(0), v[grp_verts("helper-r-eye")].mean(0)
    eye = (eL + eR) / 2; body = v[:13380]; head = body[W[:13380, BN.index("head")] > .9]
    top = head[:, 1].max(); back = head[:, 2].min(); ear = v[vg("joint-head")].mean(0)
    k = (top - eye[1]) / .115                     # scale factor against an adult head
    c = np.array([0, eye[1] + .01 * k, (eye[2] + back) / 2 + .005 * k])
    return dict(eL=eL, eR=eR, eye=eye, top=top, back=back, c=c, k=k)

def hairline(az, H, style):
    k = H["k"]; ey = H["eye"][1]
    pts = np.array([[0, .070], [22, .070], [38, .062], [52, .040], [62, .012], [74, -.012], [84, -.004], [92, .022], [112, .018], [124, -.028], [140, -.052], [180, -.066]])
    if style == "side": pts[:4, 1] += [.014, .017, .012, .006]
    if style == "bun": pts[4:7, 1] = [.018, .010, .012]
    return ey + k * np.interp(np.abs(az), pts[:, 0], pts[:, 1])

def make_hair(v, H, bv, style, Lm, loose=False):
    k = H["k"]; faces = [f for f, g in zip(FACES, FGRP) if g == "body"]
    f = np.array([x if len(x) == 4 else x + [x[-1]] for x in faces]); P = v[f]; C = P.mean(1)
    ok = (C[:, 1] > H["eye"][1] - .08 * k); P, C = P[ok], C[ok]
    ar = np.linalg.norm(np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]), axis=1) / 2
    def az_of(p): d = p - H["c"]; return np.degrees(np.arctan2(d[:, 0], d[:, 2]))
    n = {"crop": 9000, "side": 7500, "bun": 9000}[style]
    pick = rng.choice(len(P), n * 3, p=ar / ar.sum()); a, b = rng.random((2, n * 3, 1))
    p = (P[pick, 0] * (1 - a) + P[pick, 1] * a) * (1 - b) + (P[pick, 3] * (1 - a) + P[pick, 2] * a) * b
    az = az_of(p); hh = (p[:, 1] - hairline(az, H, style)) / k; p = p[rng.random(len(p)) < smoothstep(*((-.0055, .0085) if style != "bun" else (-.0075, .0140)), hh)]
    p = p[np.linalg.norm((p - H["c"]) * [1, .8, .8], axis=1) > .055 * k][:n]        # drop inner-ear hits
    nrm = np.array([z2y(np.array(bv.find_nearest(Vector(y2z(x).tolist()))[1])) for x in p])
    edge = smoothstep(-.004, .018, (p[:, 1] - hairline(az_of(p), H, style)) / k); nrm = np.where((nrm * (p - H["c"])).sum(1, keepdims=True) < 0, -nrm, nrm); n = len(p); az = az_of(p)
    hgt = np.clip((p[:, 1] - H["eye"][1]) / (H["top"] - H["eye"][1]), 0, 1); topw = smoothstep(.45, .85, hgt)
    crown = np.array([.012 * k, H["top"], H["c"][2] - .045 * k]); flow = p - crown
    if style == "crop":
        flow = flow * [1, .6, 1] + np.array([.018, 0, .05]) * k * topw[:, None]
        L = k * Lm * (.011 + .030 * topw + .012 * topw * smoothstep(60, 0, np.abs(az))); lift = .10 + .55 * topw
        lift += .30 * topw * smoothstep(50, 5, np.abs(az)); grav = .13 * np.ones(n)
    elif style == "side":
        flow = np.stack([np.sign(p[:, 0] + .03 * k) * .07 * k, -.02 * k * np.ones(n), -.035 * k * np.ones(n)], 1); wb = (topw * smoothstep(150, 95, np.abs(az)))[:, None]; dn = flow * [1, .6, 1] * 0 + (p - crown) * [.55, 1, .55]; flow = flow * wb + dn * (1 - wb); L = k * Lm * (.018 + .034 * topw); lift = .25 + .3 * topw; grav = .2 * np.ones(n)
    else:
        knot = np.array([0, H["eye"][1] + .02 * k, H["back"] - .012 * k]); flow = knot - p; L = np.minimum(np.linalg.norm(flow, axis=1) * 1.05, .13 * k); lift = .04 * np.ones(n); grav = .02 * np.ones(n)
    clump = np.round(p / (.011 * k)); hsh = np.sin(clump @ np.array([12.9898, 78.233, 37.719])) * 43758.5453; hs = hsh - np.floor(hsh)
    cl = np.stack([np.sin(hs * 40), np.cos(hs * 57), np.sin(hs * 91 + 1)], 1) * ((.10 + .24 * topw)[:, None] if style != "bun" else .03)
    tan = flow - (flow * nrm).sum(1, keepdims=True) * nrm; tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    d = tan + nrm * lift[:, None] + cl + rng.normal(0, .10 if style != "bun" else .015, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    L = L * (.72 + .5 * hs) * rng.uniform(.8, 1.12, n) if style != "bun" else L * rng.uniform(.8, 1.05, n)
    if style != "bun": L = L * (.50 + .50 * edge)
    S = 7; path = [p - nrm * .001 * k]; cur = p.copy(); mind = (.0012 + .0030 * topw) * k
    for s in range(S - 1):
        cur = cur + d * (L / (S - 1))[:, None]
        for i in range(n):
            q, nn, _, dist = bv.find_nearest(Vector(y2z(cur[i]).tolist())); q, nn = z2y(np.array(q)), z2y(np.array(nn)); sd = (cur[i] - q) @ nn
            m = mind[i] * (s + 1) / 3 if s < 3 else mind[i]
            if sd < m: cur[i] = q + nn * m
        path.append(cur.copy()); prev = path[-2]; d = cur - prev; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        tgt = tan if style != "bun" else (lambda f: f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-9))(knot - cur)
        d = d + tgt * (.10 if style != "bun" else .8); d[:, 1] -= grav * (s + 1) / 3; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    path = np.stack(path, 1); w = rng.uniform(.0028, .0052, n) * k * (.7 + .4 * topw) * (.34 + .66 * edge)
    V, F, U, R = cards(path, nrm, w, np.clip(.6 * hs + .4 * rng.random(n), 0, 1))
    if loose:                                                # long hair falling from behind the ears over the shoulders
        m = 5200; sd = rng.choice([-1, 1], m); a = np.radians(rng.uniform(74, 180, m)); lk = np.round(a * 9) / 9; T_ = np.linspace(0, 1, 15); ln = (.27 + .05 * rng.random(m)) * k; fr = np.clip((np.radians(128) - a) / .9, 0, 1); q = np.zeros((m, 15, 3)); y0 = H["eye"][1] + rng.uniform(-.012, .050, m) * k
        rx, rz = (.0700 + .010 * rng.random(m)) * k, (.082 + .010 * rng.random(m)) * k
        for j, tt in enumerate(T_):
            wv = np.sin(tt * 9 + lk * 23 + sd) * .0045 * k * tt; b = tt ** .8; spread = 1 + .10 * b
            q[:, j, 0] = sd * (np.sin(a) * rx * spread + (.012 * fr * b) * k) + wv; q[:, j, 1] = y0 - ln * tt; q[:, j, 2] = H["c"][2] + np.cos(a) * rz * (1 - .15 * b) + fr * b * .055 * k + wv * .7
            for i in range(m):
                h_, n_, _, _ = bv.find_nearest(Vector(y2z(q[i, j]).tolist())); h_, n_ = z2y(np.array(h_)), z2y(np.array(n_)); mn = (.0025 + (.020 if q[i, j, 1] < H["eye"][1] - .15 * k else .004) * min(1, tt * 3) + .006 * rng.random()) * k
                if (q[i, j] - h_) @ n_ < mn: q[i, j] = h_ + n_ * mn
        for _ in range(3): q[:, 1:-1] = q[:, 1:-1] * .5 + .25 * (q[:, 2:] + q[:, :-2])
        nn = np.stack([sd * np.sin(a), np.zeros(m), np.cos(a)], 1); v3, f3, u3, r3 = cards(q, nn, np.full(m, .0050 * k), rng.random(m)); F += [[x + len(V) for x in g] for g in f3]; V = np.concatenate([V, v3]); U = np.concatenate([U, u3]); R = np.concatenate([R, r3])
        return V, F, U, R
    if style == "bun":                                       # knot built from wound strands
        m = 420; th = rng.uniform(0, 2 * np.pi, m); ph = rng.uniform(-1.2, 1.2, m); r = .030 * k * rng.uniform(.9, 1.04, m); ctr = np.array([0, H["eye"][1] + .02 * k, H["back"] - .018 * k])
        t = th[:, None] + np.linspace(0, 1.5, S)[None]; e = ph[:, None] + .3 * np.sin(np.linspace(0, 1.5, S)[None] * 2 + th[:, None])
        q = np.stack([np.cos(e) * np.cos(t), np.cos(e) * np.sin(t), .75 * np.sin(e)], -1) * r[:, None, None]
        nn = q[:, 3] / np.linalg.norm(q[:, 3], axis=1, keepdims=True); v2, f2, u2, r2 = cards(q + ctr, nn, np.full(m, .009 * k), rng.random(m))
        F += [[x + len(V) for x in g] for g in f2]; V = np.concatenate([V, v2]); U = np.concatenate([U, u2]); R = np.concatenate([R, r2])
    return V, F, U, R

BROW_U, BROW_ARCH, BROW_TH = [0, .25, .62, 1], [.0, .0030, .0058, -.0010], [.0040, .0043, .0034, .0012]      # the skin shader paints the same curve under the hairs
def make_brows(v, H, bv, gender):
    """single fine hairs following a growth map: upright at the nose, sweeping outwards, the two rows leaning into each other"""
    P, Nn, D, LL = [], [], [], []; k = abs(H["eL"][0]) / .032
    for e in (H["eL"], H["eR"]):
        sx = np.sign(e[0]); m = 560 if gender else 400; u = np.clip(rng.beta(1.15, 1.05, m), 0, 1); g = 1 if gender else .66
        q = np.clip(rng.normal(0, .60, m), -1.25, 1.25); arch = np.interp(u, BROW_U, BROW_ARCH); th = np.interp(u, BROW_U, BROW_TH) * g
        ok = rng.random(m) < smoothstep(-.05, .22, u) * .75 + .25 * (u > .06); x = (.0128 + .0405 * u + rng.normal(0, .0004, m)) * k; y = e[1] + (.0180 + arch + q * th) * k
        for i in np.where(ok)[0]:
            h = bv.ray_cast(Vector(y2z([sx * x[i], y[i], e[2] + .08]).tolist()), Vector((0, 1, 0)))
            if h[0] is None: continue
            ang = np.interp(u[i], [0, .12, .35, .7, 1], [82, 62, 34, 12, -14]) - q[i] * np.interp(u[i], [0, .3, 1], [6, 26, 14]) + rng.normal(0, 7)
            P.append(z2y(np.array(h[0]))); Nn.append(z2y(np.array(h[1]))); D.append([sx * np.cos(np.radians(ang)), np.sin(np.radians(ang)), 0]); LL.append(np.interp(u[i], [0, .3, .8, 1], [.0062, .0088, .0078, .0052]) * rng.uniform(.75, 1.15) * (1 if gender else .85))
    P, Nn, D, LL = map(np.array, (P, Nn, D, LL)); Nn *= np.sign((Nn[:, 2:3])); D -= (D * Nn).sum(1, keepdims=True) * Nn; D /= np.linalg.norm(D, axis=1, keepdims=True)
    t = np.linspace(0, 1, 5)[None, :, None]; path = P[:, None] + D[:, None] * LL[:, None, None] * k * t + Nn[:, None] * (.0002 + .0008 * np.sin(t * 2.7)) * k; path[:, :, 1] -= (LL[:, None] * .10 * k * t[..., 0] ** 2)
    return cards(path, Nn, np.full(len(P), .00050) * k, rng.random(len(P)))

# ------------------------------------------------------------------ clothing
def laplace(v, faces, it, lam=.5, fixed=None):
    e = np.array([(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))]); e = np.unique(np.sort(e, 1), axis=0)
    deg = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(it):
        s = np.zeros_like(v); np.add.at(s, e[:, 0], v[e[:, 1]]); np.add.at(s, e[:, 1], v[e[:, 0]]); nv = v + lam * (s / deg - v)
        if fixed is not None: nv[fixed] = v[fixed]
        v = nv
    return v

def vnormals(v, faces):
    n = np.zeros_like(v)
    for f in faces:
        a = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]); a += np.cross(v[f[2]] - v[f[0]], v[f[-1]] - v[f[0]]) if len(f) == 4 else 0
        for i in f: n[i] += a
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

def boundary(faces):
    cnt = {}
    for f in faces:
        for i in range(len(f)):
            e = tuple(sorted((f[i], f[(i + 1) % len(f)]))); cnt[e] = cnt.get(e, 0) + 1
    adj = {}
    for (a, b), c in cnt.items():
        if c == 1: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    return adj

def smooth_rim(g, faces, it=60):
    """relax open edges along themselves so hems, cuffs and collars are clean curves"""
    adj = {a: b for a, b in boundary(faces).items() if len(b) == 2}; ids = np.array(list(adj)); nb = np.array([adj[i] for i in ids]); g = g.copy()
    for _ in range(it): g[ids] += .5 * (g[nb].mean(1) - g[ids])
    return g

def rims(faces):
    adj = boundary(faces); seen = set(); loops = []
    for a in adj:
        if a in seen: continue
        lp = [a]; seen.add(a); cur = a
        while True:
            nx = [b for b in adj[cur] if b not in seen]
            if not nx: break
            cur = nx[0]; seen.add(cur); lp.append(cur)
        loops.append(lp)
    return loops

def garment(name, v, keep, off, smooth, frames, pin_fn, body, rig, mt, thick=.0025, hem=None, sub=1, rib=0, relax=None):
    used, fs, uv = remap(FACES, FUV, keep); g = v[used].copy(); g = laplace(g, fs, smooth)
    if relax is not None: k = relax(g)[:, None]; g = g * (1 - k) + laplace(g, fs, 45) * k      # drape flat over the chest
    g = smooth_rim(g, fs); g = g + vnormals(g, fs) * (off(g)[:, None] if callable(off) else off)
    if hem is not None: g = hem(g)
    me = subdivided(g, fs, uv, sub); co = z2y(get_co(me)); near = nearest(v[used], co)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if frames:
        pg = o.vertex_groups.new(name="pin"); pw = pin_fn(co)
        for i in np.where(pw > .001)[0]: pg.add([int(i)], float(pw[i]), "REPLACE")
        m = o.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 5; s.mass = .25; s.tension_stiffness = 12; s.compression_stiffness = 8; s.shear_stiffness = 4; s.bending_stiffness = .25; s.air_damping = 2
        s.vertex_group_mass = "pin"; s.pin_stiffness = 1; m.collision_settings.distance_min = .003; m.collision_settings.collision_quality = 3; m.point_cache.frame_end = frames; s.shrink_min = -.07
        sc = bpy.context.scene
        for f in range(1, frames + 1): sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        o = bpy.data.objects.new(name, me2); bpy.context.scene.collection.objects.link(o); sc.frame_set(1); o.vertex_groups.clear()
    if frames:                                             # iron out ragged hems left by the solver
        fl0 = [list(p.vertices) for p in o.data.polygons]; q = z2y(get_co(o.data))
        for _ in range(5): q = laplace(smooth_rim(q, fl0, 25), fl0, 1)
        if relax is not None: k = relax(q)[:, None]; q1 = laplace(q, fl0, 160); q = q * (1 - k) + (q1 + vnormals(q1, fl0) * .004) * k      # and press the knit flat over the chest
        q = q + vnormals(q, fl0) * .0025; o.data.vertices.foreach_set("co", np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1).ravel().astype(np.float32)); o.data.update()
    w = W[used][near]; w[:, [BN.index("head"), BN.index("neck_01")]] *= .25; w /= w.sum(1, keepdims=True)
    # ribbed collar, cuffs and hem follow the garment's own open edges
    P = z2y(get_co(o.data)); ribs = []
    for lp in rims([list(p.vertices) for p in o.data.polygons]):
        if len(lp) > 12 and rib:
            q = P[lp]
            for _ in range(40): q = q * .5 + .25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))
            c0 = q.mean(0); o_ = q - c0; ax_ = np.linalg.svd(o_, full_matrices=False)[2][2]; o_ -= (o_ @ ax_)[:, None] * ax_; q = q + o_ / (np.linalg.norm(o_, axis=1, keepdims=True) + 1e-9) * (.0030 if q[:, 1].mean() > .8 * P[:, 1].max() else .0022); ribs.append((q, lp))
    # smooth weights so sleeves/shoulders deform without steps
    fl = [list(p.vertices) for p in o.data.polygons]; w = laplace(w, fl, 6)
    if relax is not None: k = smoothstep(.27, .17, np.abs(P[:, 0]))[:, None]; w = w * (1 - k) + laplace(w, fl, 70) * k      # wide falloff at the armpits: no pinched folds when the arms hang
    sm = o.modifiers.new("solid", "SOLIDIFY"); sm.thickness = thick; sm.offset = 1
    dg = bpy.context.evaluated_depsgraph_get(); me3 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); src = z2y(get_co(o.data)); bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, me3); bpy.context.scene.collection.objects.link(o); w = w[nearest(src, z2y(get_co(me3)))]
    for p in me3.polygons: p.use_smooth = True
    me3.materials.clear(); me3.materials.append(mt); bind(o, rig, w)
    for i, (q, lp) in enumerate(ribs):
        r = tube(f"{name}_rib{i}", q[::2], rib, mt, rig, "spine_03", True); r.vertex_groups.clear(); r.modifiers.clear(); bind(r, rig, w[nearest(z2y(get_co(me3)), z2y(get_co(r.data)))])
    return o

# ------------------------------------------------------------------ build
def build(name, preview=False):
    c = CAST[name]; bpy.ops.wm.read_factory_settings(use_empty=True); print("==", name)
    raw = build_shape(c) * .1; ground = raw[vg("joint-ground")].mean(0)[1] if False else raw[:13380, 1].min(); sh = np.array([0, ground, 0]); v = raw - sh
    H = hair_frame(v); print("height %.3f m" % v[:13380, 1].max(), "eye", H["eye"].round(3), "k %.2f" % H["k"])
    morph = {k: expr(u) * .1 * H["k"] for k, u in MORPHS.items()}
    jw = lambda b: W[:, BN.index(b)]
    isbody = FGRP == "body"; fcent = np.array([v[f].mean(0) for f in FACES]); fw = lambda b: np.array([jw(b)[f].mean() for f in FACES])
    rig = make_rig(v, {"l": H["eL"], "r": H["eR"]})
    body_faces = [f for f, g in zip(FACES, FGRP) if g == "body"]; bv = bvh_of(v, body_faces)
    # --- skin: head, neck, forearms, hands, feet (hidden torso is dropped)
    handw = sum(fw(b) for b in BN if b.startswith(("hand", "thumb", "index", "middle", "ring", "pinky", "lowerarm")))
    neckY = joint(v, RIG["neck_01"]["head"])[1]
    torso_keep = (fcent[:, 1] > neckY - .075 * H["k"]) & (np.abs(fcent[:, 0]) < .115 * H["k"])
    keep = isbody & ((fw("head") + fw("neck_01") > .15) | (handw > .55) | (fw("foot_l") + fw("foot_r") + fw("ball_l") + fw("ball_r") + (fw("calf_l") + fw("calf_r")) * (fcent[:, 1] < .22) > .4) | torso_keep)
    if c["top"] != "tee":                                  # long sleeves: no hidden skin near the elbow
        for q in "lr": a0, a1 = joint(v, RIG[f"lowerarm_{q}"]["head"]), joint(v, RIG[f"hand_{q}"]["head"]); keep &= ~((np.sign(fcent[:, 0]) == np.sign(a0[0])) & (fw(f"lowerarm_{q}") > .5) & (((fcent - a0) @ (a1 - a0)) / ((a1 - a0) @ (a1 - a0)) < .62))
    if c["top"] == "tee": keep |= isbody & (fw("upperarm_l") + fw("upperarm_r") > .5)
    used, fs, uv = remap(FACES, FUV, keep); me = subdivided(v[used], fs, uv, 1); co = z2y(get_co(me)); near = nearest(v[used], co)
    # vertex masks (sampled through UVs)
    vu = np.zeros((len(co), 2)); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); lu = np.empty(len(li) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", lu); vu[li] = lu.reshape(-1, 2)
    def samp(im): a = jpg(im); y = np.clip((vu[:, 1] * a.shape[0]).astype(int), 0, a.shape[0] - 1); x = np.clip((vu[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1); return a[y, x]
    lips, lids, ears, nails, mouth = (samp("mpfb_" + n) for n in ("lips", "eyelids", "ears", "fingernails", "inside-mouth"))
    d = co - H["c"]; az = np.degrees(np.arctan2(d[:, 0], d[:, 2])); isH = W[used][near][:, BN.index("head")] > .5
    scalp = smoothstep(-.004, .010, (co[:, 1] - hairline(az, H, c["hair"])) / H["k"]) * isH * (np.linalg.norm(d * [1, .8, .8], axis=1) > .055 * H["k"]) * (1 - ears)
    k = H["k"]; e = H["eye"]; X, Y, Z = np.abs(co[:, 0]) / k, (co[:, 1] - e[1]) / k, co[:, 2]
    beard = smoothstep(-.036, -.052, Y) * isH * smoothstep(85, 70, np.abs(az)) * (1 - np.clip(lips * 1.5, 0, 1)); beard = np.maximum(beard, smoothstep(-.012, -.03, Y) * smoothstep(58, 66, np.abs(az)) * smoothstep(84, 78, np.abs(az)) * isH)
    beard *= smoothstep(neckY - .01, neckY + .05, co[:, 1]) * c["gender"] * (c["age"] > .4)
    g2 = lambda x0, y0, sx, sy: np.exp(-((X - x0) / sx) ** 2 - ((Y - y0) / sy) ** 2) * isH * (Z > H["c"][2])
    red = np.clip(.8 * g2(.042, -.034, .018, .016) + .9 * g2(0, -.036, .013, .012) + .8 * ears + .9 * nails, 0, 1)
    dark = np.clip(g2(.032, -.014, .017, .009) * 1.0 + g2(.017, -.004, .008, .010) * .8 + lids * .6, 0, 1)
    set_attr(me, "_mask", "FLOAT_COLOR", np.stack([np.clip(lips, 0, 1), beard, red, dark], 1)); set_attr(me, "_mask2", "FLOAT_COLOR", np.stack([scalp, np.clip(mouth, 0, 1), nails, ears], 1))
    for p in me.polygons: p.use_smooth = True
    me.materials.clear(); me.materials.append(mat("skin", (.55, .34, .23)))
    skin = bpy.data.objects.new("skin", me); bpy.context.scene.collection.objects.link(skin); bind(skin, rig, laplace(W[used][near], [list(p.vertices) for p in me.polygons], 1))
    dm = {}
    for mn, dl in morph.items():
        m2 = subdivided(v[used] + dl[used], fs, uv, 1); dm[mn] = z2y(get_co(m2)) - co; bpy.data.meshes.remove(m2)
    add_morphs(skin, co, dm)
    # --- helper parts that follow the face morphs
    def part(nm, groups, mt, sub=1, bone="head", back=0):
        kp = np.isin(FGRP, groups); u, f, t = remap(FACES, FUV, kp); m0 = subdivided(v[u] - np.array([0, back * .35, back]) * H["k"], f, t, sub); c0 = z2y(get_co(m0))
        for p in m0.polygons: p.use_smooth = True
        o = bpy.data.objects.new(nm, m0); bpy.context.scene.collection.objects.link(o); m0.materials.clear(); m0.materials.append(mt); bind_one(o, rig, bone); dd = {}
        for mn, dl in morph.items():
            if np.abs(dl[u]).max() > 1e-5: m2 = subdivided(v[u] - np.array([0, back * .35, back]) * H["k"] + dl[u], f, t, sub); dd[mn] = z2y(get_co(m2)) - c0; bpy.data.meshes.remove(m2)
        add_morphs(o, c0, dd)
    part("lashes", [f"helper-{s}-eyelashes-{i}" for s in "lr" for i in (1, 2)], mat("lash", (.01, .008, .007)))
    part("teeth", ["helper-upper-teeth", "helper-lower-teeth"], mat("teeth", (.75, .70, .60), .25)); part("tongue", ["helper-tongue"], mat("tongue", (.45, .12, .11), .3), back=.0055)
    # inside of the mouth: a dark bowl behind the teeth, open towards the lips
    q = v[np.concatenate([grp_verts("helper-upper-teeth"), grp_verts("helper-lower-teeth")])]; lo, hi = q.min(0), q.max(0); kk = H["k"]; mc = (lo + hi) / 2; rx, ry = (hi[0] - lo[0]) / 2 - .0035 * kk, (hi[1] - lo[1]) / 2 + .006 * kk; zf, zb = hi[2] - .0105 * kk, lo[2] - .012 * kk; bvv, bf = [], []
    for i in range(9):
        t = i / 8; r = np.sqrt(max(0, 1 - t ** 2.6))
        for j in range(28): a = j / 28 * 2 * np.pi; bvv.append([mc[0] + rx * r * np.cos(a), mc[1] - .004 * kk + ry * r * np.sin(a), zf + (zb - zf) * t - .021 * kk * np.cos(a) ** 2 * (1 - t)])
        if i: bf += [[(i - 1) * 28 + j, (i - 1) * 28 + (j + 1) % 28, i * 28 + (j + 1) % 28, i * 28 + j] for j in range(28)]
    o = new_mesh("mouthbag", np.array(bvv), bf, np.zeros((len(bf) * 4, 2))); o.data.materials.append(mat("mouthbag", (.03, .006, .005), .9)); bind_one(o, rig, "head")
    for s, ctr in (("l", H["eL"]), ("r", H["eR"])):
        ev = v[grp_verts(f"helper-{s}-eye")]; r = np.linalg.norm(ev - ctr, axis=1).max() * .985
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r, location=(0, 0, 0)); o = bpy.context.object; o.name = f"eye_{s}"; q = get_co(o.data)
        o.data.vertices.foreach_set("co", (q + y2z(ctr)).astype(np.float32).ravel()); set_attr(o.data, "_local", "FLOAT_VECTOR", z2y(q) / r); o.data.materials.append(mat("eye", (.9, .9, .88), .05)); bpy.ops.object.shade_smooth(); bind_one(o, rig, f"eye_{s}")
    # --- hair + brows
    hv, hf, hu, hr = make_hair(v, H, bv, c["hair"], c["hair_len"], c.get("loose")); o = new_mesh("hair", hv, hf, hu); set_attr(o.data, "_rnd", "FLOAT", hr); o.data.materials.append(mat("hair", (.015, .011, .009))); bind_one(o, rig, "head")
    hv, hf, hu, hr = make_brows(v, H, bv, c["gender"]); o = new_mesh("brows", hv, hf, hu); set_attr(o.data, "_rnd", "FLOAT", hr); o.data.materials.append(mat("hair", (.015, .011, .009))); bind_one(o, rig, "head")
    nb = nearest(v[:13380], hv); add_morphs(o, hv, {mn: dl[nb] for mn, dl in morph.items() if mn.startswith(("brow", "blink", "wide", "snarl"))})
    # --- clothes
    crotch = v[vg("joint-pelvis")].mean(0)[1]; K = v[:13380, 1].max() / 1.75; arm = fw("lowerarm_l") + fw("lowerarm_r"); hand = handw - arm
    bpy.context.view_layer.update(); cvx = v.copy()
    if c["gender"] > .5: m_ = (smoothstep(neckY - .42 * K, neckY - .34 * K, v[:, 1]) * smoothstep(neckY - .05 * K, neckY - .10 * K, v[:, 1]) * smoothstep(.19 * K, .14 * K, np.abs(v[:, 0])) * smoothstep(-.01, .03, v[:, 2]))[:, None]; cvx = v * (1 - m_) + laplace(v, body_faces, 70) * m_
    col = new_mesh("collider", cvx, body_faces); cm = col.modifiers.new("c", "COLLISION"); col.collision.thickness_outer = .004; col.collision.cloth_friction = 12
    waist = crotch + .02 * K; long = c["top"] in ("tee_long", "coat")
    neck_cut = fw("neck_01") * .9 + fw("head")
    ringy = neckY + .030 * K - np.maximum(0, fcent[:, 2] + .03) * .34
    top = isbody & (fcent[:, 1] > waist - .06 * K) & (neck_cut < .42) & (fcent[:, 1] < ringy + .02 * K) & (fw("thigh_l") + fw("thigh_r") < .75)
    uparm = fw("upperarm_l") + fw("upperarm_r"); ax = np.abs(fcent[:, 0])
    for s in "lr":
        a0, a1 = (joint(v, RIG[f"lowerarm_{s}"]["head"]), joint(v, RIG[f"hand_{s}"]["head"])) if long else (joint(v, RIG[f"upperarm_{s}"]["head"]), joint(v, RIG[f"lowerarm_{s}"]["head"]))
        t = ((fcent - a0) @ (a1 - a0)) / ((a1 - a0) @ (a1 - a0)); mine = np.sign(fcent[:, 0]) == np.sign(a0[0])
        top &= ~(mine & (arm + hand + uparm > .3) & (t > (.93 if long else .62))) & ~(mine & (hand > .5))
    pinf = lambda co: smoothstep(neckY - .045 * K, neckY - .01 * K, co[:, 1]) * smoothstep(.13 * K, .09 * K, np.abs(co[:, 0]))
    def hem(g):
        t = smoothstep(waist + .16 * K, waist - .05 * K, g[:, 1]) * (np.abs(g[:, 0]) < .24 * K); g = g.copy(); g[:, [0, 2]] *= (1 + .10 * t)[:, None]; return g
    garment("top", v, top, .012 * K, 5, 26, pinf, col, rig, mat("cloth_top", (.05, .16, .20), .85), hem=hem, rib=.0056 * K, relax=(lambda g: smoothstep(neckY - .46 * K, neckY - .34 * K, g[:, 1]) * smoothstep(neckY - .05 * K, neckY - .11 * K, g[:, 1]) * smoothstep(.215 * K, .165 * K, np.abs(g[:, 0])) * smoothstep(-.01, .03, g[:, 2]) * (1 if c['gender'] > .5 else .7)))
    legs = isbody & (fcent[:, 1] < waist + .015 * K) & (fcent[:, 1] > .085 * K) & (handw < .1) & (uparm < .1)
    garment("pants", v, legs, .009 * K, 6, 20, lambda co: smoothstep(waist - .05 * K, waist - .01 * K, co[:, 1]), col, rig, mat("cloth_pants", (.09, .09, .10), .9), rib=.0035 * K)
    if c["top"] == "coat":
        cv = top & ~((fcent[:, 2] > .02) & (ax < .012 * K + np.clip((fcent[:, 1] - (neckY - .30 * K)) * .23, 0, .06 * K)))
        garment("coat", v, cv, lambda g: K * (.0185 + .0085 * smoothstep(neckY - .16 * K, neckY - .34 * K, g[:, 1])), 7, 0, None, col, rig, mat("cloth_coat", (.75, .77, .78), .8), thick=.004, hem=hem, rib=.005 * K)
        accessories(v, H, rig, neckY, K, bv)
    bpy.data.objects.remove(col)
    bpy.ops.object.select_all(action="SELECT"); fn = f"{OUT}/{name}.glb"
    if preview: render_preview(name, H)
    bpy.ops.export_scene.gltf(filepath=fn, export_format="GLB", export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_attributes=True, export_cameras=False, export_lights=False, export_vertex_color="NONE", export_all_vertex_colors=False)
    print("wrote", fn, round(os.path.getsize(fn) / 1e6, 1), "MB", {o.name: len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"})

def tube(nm, pts, r, mt, rig, bone, cyc=False):
    cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
    for a, b in zip(s.points, y2z(np.array(pts))): a.co = (*b, 1)
    s.use_cyclic_u = cyc; s.use_endpoint_u = not cyc; s.order_u = 3; o = bpy.data.objects.new(nm, cu); bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o)
    me.materials.clear(); me.materials.append(mt); [setattr(p, "use_smooth", True) for p in me.polygons]; bind_one(o, rig, bone); return o

def accessories(v, H, rig, neckY, K, bv):
    k = H["k"]; mt = mat("glasses", (.02, .02, .022), .25)
    for s in (-1, 1):
        t = np.linspace(0, 2 * np.pi, 20, endpoint=False); z = H["eye"][2] + .024 * k
        ring = [[s * .032 * k + .024 * k * np.sign(np.cos(a)) * abs(np.cos(a)) ** .7, H["eye"][1] - .003 * k + .017 * k * np.sign(np.sin(a)) * abs(np.sin(a)) ** .7, z - .012 * k * (abs(s * .032 + .024 * np.cos(a)) / .056) ** 2] for a in t]
        tube(f"glass{s}", ring, .0013 * k, mt, rig, "head", True)
        tube(f"temple{s}", [[s * .056 * k, H["eye"][1], z - .012 * k], [s * .072 * k, H["eye"][1] + .002, z - .03 * k], [s * .076 * k, H["eye"][1] - .002, H["c"][2] + .01 * k]], .0012 * k, mt, rig, "head")
    tube("bridge", [[-.009 * k, H["eye"][1] + .003 * k, H["eye"][2] + .024 * k], [0, H["eye"][1] + .006 * k, H["eye"][2] + .026 * k], [.009 * k, H["eye"][1] + .003 * k, H["eye"][2] + .024 * k]], .0012 * k, mt, rig, "head")
    st = mat("steth", (.02, .025, .035), .35); p = []
    for x, y in ((-.075, -.26), (-.082, -.17), (-.080, -.08), (-.066, -.01), (-.03, .022), (.03, .022), (.066, -.01), (.080, -.08), (.082, -.17), (.075, -.30)):
        front = y < 0; yy = neckY + y * K; h = bv.ray_cast(Vector(y2z([x * K, yy, .5]).tolist()), Vector((0, 1, 0))) if front else (None,)
        z = z2y(np.array(h[0]))[2] + .040 * K if h[0] is not None else H["c"][2] - .055 * K
        p.append([x * K, yy + (0 if front else .0), z])
    tube("steth", p, .0045 * K, st, rig, "spine_03")

def render_preview(name, H):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 12; s.cycles.use_denoising = True; s.render.resolution_x = 360; s.render.resolution_y = 480
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.25, .28, .33, 1); s.world = w
    l = bpy.data.lights.new("k", "AREA"); l.energy = 25; l.size = .6; lo = bpy.data.objects.new("k", l); s.collection.objects.link(lo)
    e = Vector(y2z(H["eye"]).tolist()); lo.location = e + Vector((.8, -1.0, .6)); lo.rotation_euler = (e - lo.location).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam
    for i, (off, tgt, lens) in enumerate([((0, -.62, .0), (0, 0, -.02), 50), ((.55, -.35, .02), (0, .04, -.02), 50), ((.9, -2.6, -.5), (0, 0, -.72), 42)]):
        cam.data.lens = lens; cam.location = e + Vector(off) * (H["k"] if i < 2 else 1); t = e + Vector(tgt); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = f"/opt/tlpc/work/prev_{name}_{i}.png"; bpy.ops.render.render(write_still=True)
    for o in (lo, cam): bpy.data.objects.remove(o)

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "all"
    for n in (CAST if a == "all" else a.split(",")): build(n, "--preview" in sys.argv)
