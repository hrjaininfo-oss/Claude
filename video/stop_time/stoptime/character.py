"""Stylised characters: sculpted SDF meshes, skinned armature (IK/FK), facial rig, lip-sync shape keys.

Convention: character faces -Y, +X is the character's left, metres, feet at z=0.
"""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler, Quaternion
from . import sdf as S, materials as M
from .meshkit import from_arrays, Builder

BASE = dict(hip=.70, chest=.93, sh=1.01, shw=.135, head_z=1.235, hr=.165, upper=.20, fore=.19, girth=1., hipw=.085,
            skin="#c68555", hair="#120d0b", hairstyle="boy", outfit="hoodie", top="#ffb30a", bottom="#2f4f7f", shoe="#f1efe9",
            iris="#5b2f13", brow=1., res=1., face=True, hand=1., eye=.275, nose=1., long=1.04, jaw=0., fine=1.)
AARAV = dict(BASE, name="Aarav", head_z=1.262, brow=1.35)
GIRL = dict(BASE, name="Sister", hip=.50, chest=.67, sh=.735, shw=.105, head_z=.95, hr=.160, upper=.145, fore=.14, girth=.80, hipw=.062,
            skin="#d0915f", hairstyle="pigtails", outfit="frock", top="#d8315b", bottom="#ffd9a0", shoe="#c4313f", brow=.7, hand=.85)
A = dict(BASE, hip=.86, chest=1.16, sh=1.33, shw=.175, head_z=1.545, hr=.134, eye=.225, nose=1.18, long=1.16, jaw=.05, upper=.27, fore=.25, girth=1.18, hipw=.10, res=1.7, hand=1.25)
MOTHER = dict(A, name="Mother", res=1.1, hip=.80, chest=1.07, sh=1.23, shw=.148, head_z=1.445, hr=.130, girth=1.0, jaw=0., nose=1.05, eye=.24, skin="#c98c5e", hairstyle="bun", outfit="saree",
              top="#8e1f3f", bottom="#d9822b", shoe="#70401f", brow=.85, bindi=True)
FATHER = dict(A, name="Father", res=1.1, skin="#b0754a", hairstyle="short", outfit="shirt", top="#dfe6ee", bottom="#3a3f4d", shoe="#2a1c14", girth=1.22, brow=1.35, moustache=True)
CROWD = [
    dict(A, name="Man1", skin="#b97a4c", hairstyle="short", outfit="shirt", top="#e9e4d8", bottom="#4b4038", shoe="#33241a"),
    dict(A, name="Woman1", hip=.80, chest=1.07, sh=1.23, shw=.15, head_z=1.435, girth=1.0, skin="#c98c5e", hairstyle="bun", outfit="saree", top="#1c7c7d", bottom="#e2543c", shoe="#70401f"),
    dict(A, name="Man2", skin="#a96b40", hairstyle="short", outfit="kurta", top="#e08e2b", bottom="#f3ead7", shoe="#6b4326", girth=1.3),
    dict(A, name="Woman2", hip=.80, chest=1.07, sh=1.23, shw=.15, head_z=1.435, girth=.98, skin="#bd7f52", hairstyle="bun", outfit="saree", top="#7a2f7c", bottom="#e8a92c", shoe="#70401f"),
    dict(A, name="Man3", skin="#c28757", hairstyle="short", outfit="shirt", top="#3b6ea5", bottom="#2b2e38", shoe="#1d1a19"),
    dict(BASE, name="Kid", hairstyle="boy", outfit="shirt", top="#3aa15d", bottom="#6d4a2f", shoe="#e8e3d8", res=1.7),
]


def J(p):
    """Joint positions (left side) from proportions."""
    c, s = math.cos(math.radians(55)), math.sin(math.radians(55))
    sh = np.array([p["shw"], 0, p["sh"]]); el = sh + np.array([c, 0, -s]) * p["upper"] + [0, .012, 0]
    wr = el + np.array([c, -.06, -s]) * p["fore"]; h = p["hip"]
    return dict(shoulder=sh, elbow=el, wrist=wr, d=np.array([c, 0, -s]), hip=np.array([p["hipw"], 0, h]),
                knee=np.array([p["hipw"] * 1.02, -.014, h * .54]), ankle=np.array([p["hipw"] * 1.04, .008, .09]))


# ------------------------------------------------------------------ head
W, H0, ZC = .30, .13, -.50                                                   # mouth half-width, rest opening, centre


def _skull(p):
    d = S.ellipsoid(p, (0, .08, .12), (1., 1.02, .98))
    d = S.smin(d, S.ellipsoid(p, (0, -.14, -.36), (.78, .80, .66)), .35)
    for s in (-1, 1): d = S.smin(d, S.sphere(p, (s * .44, -.52, -.32), .34), .25)
    return S.smin(d, S.sphere(p, (0, -.62, -.78), .20), .22)


def _head(p, P):
    d = _skull(p); ns, R = P["nose"], P["eye"]; cy = R - .965
    if P["jaw"]: d = S.smin(d, S.capsule(p, (-.24, -.52, -.80), (.24, -.52, -.80), .20 + P["jaw"]), .25); d = S.smin(d, S.capsule(p, (-.45, -.80, .36), (.45, -.80, .36), .08), .15)
    d = S.smin(d, S.capsule(p, (0, -.90, .08), (0, -.97, -.12), .045 * ns, .065 * ns), .12)
    d = S.smin(d, S.sphere(p, (0, -1.01, -.175), .092 * ns), .07)
    for s in (-1, 1):
        d = S.smin(d, S.sphere(p, (s * .078, -.955, -.20), .055 * ns), .05)
        e = S.ellipsoid(S.rot(p, (s * .97, .06, -.12), 2, s * .45), (s * .99, .08, -.12), (.085, .185, .25))
        e = S.sub(e, S.ellipsoid(p, (s * 1.10, -.01, -.10), (.08, .10, .15)), .05); d = S.smin(d, e, .06)
        d = S.sub(d, S.sphere(p, (s * .355, cy - .035, .03), R), .05)
    d = S.smin(d, S.capsule(p, (0, .10, -.6), (0, .12, -1.35), .33, .36), .15)
    d = S.smin(d, S.ellipsoid(p, (0, -.86, ZC), (W * 1.15, .09, H0 * 1.5)), .12)       # lip mound
    return S.sub(d, S.ellipsoid(p, (0, -.95, ZC), (W, .42, H0)), .025)


def mouth_warp(v, up=0., lo=0., wide=0., smile=0., pucker=0.):
    """Analytic lip deformation; basis mesh is sculpted open so lips are real geometry."""
    q = v.copy(); x, y, z = v.T; m = np.clip((-.35 - y) / .25, 0, 1) * np.exp(-np.maximum(np.abs(z - ZC) - .30, 0) * 9)
    h = H0 * np.sqrt(np.clip(1 - (x / W) ** 2, 0, 1)); dz = z - ZC; a = np.abs(dz); prof = np.sqrt(np.clip(1 - (x / W) ** 2, 0, 1))
    tgt = np.where(dz > 0, up, lo) * prof
    inside = a < h + 1e-6
    ndz = np.where(inside, dz * tgt / np.maximum(h, 1e-5), dz + np.sign(dz) * (tgt - h) * np.exp(-np.maximum(a - h, 0) / .17))
    q[:, 2] = z + (ndz - dz) * m
    r = np.exp(-(np.maximum(np.abs(x) - W * .8, 0) / .22) ** 2) * np.exp(-(a / .30) ** 2) * m
    q[:, 0] = x * (1 + (wide * .30 - pucker * .40) * r)
    q[:, 2] += smile * .085 * np.clip((np.abs(x) / W), 0, 1.25) ** 2 * r
    ck = np.exp(-(((np.abs(x) - .46) / .24) ** 2 + ((z + .28) / .20) ** 2)) * np.clip((-.2 - y) / .3, 0, 1)
    q[:, 2] += smile * .045 * ck; q[:, 1] -= max(smile, 0) * .035 * ck
    q[:, 1] -= pucker * .07 * r
    return q


CLOSED = dict(up=.006, lo=.006)
KEYS = {"AA": dict(up=.05, lo=.20, wide=-.05), "EE": dict(up=.04, lo=.07, wide=.35), "OO": dict(up=.06, lo=.10, pucker=1.),
        "Smile": dict(CLOSED, smile=1., wide=.35), "Frown": dict(CLOSED, smile=-.8, wide=-.1), "Fear": dict(up=.05, lo=.10, smile=-.6, wide=.35)}


def _lock(b, mat, start, dirs, length, r, lift, flat=.5, n=9, hug=None):
    """One tapered hair clump following the scalp."""
    p = np.array(start, float); pts = [p.copy()]; d = np.array(dirs, float); d /= np.linalg.norm(d)
    for i in range(n - 1):
        nrm = p - np.array([0, .08, .05]); nrm /= np.linalg.norm(nrm)
        t = d - nrm * (d @ nrm); t /= np.linalg.norm(t) + 1e-6
        k = i / (n - 1); p = p + (t + nrm * (lift * (1.4 - 2.2 * k))) * length / (n - 1); pts.append(p.copy())
    k = np.linspace(0, 1, n); rad = r * np.clip(np.sin(np.pi * np.clip(k * .72 + .22, 0, 1)), .02, 1) * (1 - k ** 5 * .97)
    b.tube(pts, np.maximum(rad, .006), mat, seg=8, flat=flat)


def hair(p, mat):
    b = Builder(); rng = np.random.default_rng(4); st = p["hairstyle"]; hr = {"boy": 1, "pigtails": .55, "short": .55, "bun": .4}[st]
    def capf(q):
        d = S.ellipsoid(q, (0, .10, .15), (1.055, 1.07, 1.03 if st == "boy" else 1.01))
        y = q[..., 1]; z = q[..., 2]; ax = np.abs(q[..., 0])
        line = np.where(y < -.15, .60 - .22 * np.clip(ax - .55, 0, 1), np.interp(y, [-.15, .05, .30, 1.], [.42, .20, -.42, -.62])) - .02 * np.sin(ax * 26)
        return S.smax(S.smax(d, -S.ellipsoid(q, (0, .08, .12), (.94, .96, .9)), .02), (line - z) * .7, .06)
    v, f = S.mesh(capf, (-1.2, -1.15, -.8), (1.2, 1.3, 1.35), .035 * p["res"])
    b.raw(v, f.tolist(), mat, uv=[[(0, 0)] * 3] * len(f), smooth=True)
    crown = np.array([.10, .30, 1.13])
    if st in ("boy", "short"):
        N = 460 if st == "boy" else 300
        for i in range(N):
            z = 1 - (i + .5) / N * 1.25; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z))
            u = np.array([r * math.cos(a), r * math.sin(a), z]); s = u * [1.03, 1.05, 1.01] + [0, .10, .15]
            lim = .60 if s[1] < -.15 else np.interp(s[1], [-.15, .05, .30, 1.], [.42, .25, -.30, -.5])
            if s[2] < lim: continue
            d = s - crown; d[2] = min(d[2], 0) * .8; front = np.clip(-s[1], 0, 1)
            if st == "boy": d = d + front * np.array([.75, -.15, .25]) + rng.normal(0, .14, 3)
            else: d = d + rng.normal(0, .1, 3)
            L = (.80 + .45 * rng.random()) * (1 if st == "boy" else .45) * (1 - .55 * front) * (1 - .62 * np.clip(.75 - s[2], 0, 1))
            _lock(b, mat, s * [1, 1, 1] - (0, 0, .02), d, L, (.048 + .030 * rng.random()) * (1 if st == "boy" else .9), (.22 + .3 * rng.random()) * hr * (1 + .5 * front), .62, 11)
        if st == "boy":                                                     # hero fringe swept to one side + crown tuft
            for x, L, r in ((-.60, .36, .10), (-.46, .40, .11), (-.30, .44, .12), (-.14, .46, .125), (.02, .44, .12), (.18, .40, .115), (.34, .34, .11), (.50, .28, .10)):
                _lock(b, mat, (x * .85, -.55, .93), (.85 + x * .4, -.75, .05), L, r, .95, .62)
            for k in range(6): _lock(b, mat, (-.10 + .06 * k, .25 - .05 * k, 1.10), (.5 - .2 * k, .4 - .3 * k, .6), .34, .075, .9, .6)
    else:
        for s in (-1, 1):                                                   # centre parting, combed back over the scalp
            e = np.array([s * .98, .18, .06]) if st == "pigtails" else np.array([s * .30, .95, .05]); e /= np.linalg.norm(e)
            for k in range(34):
                a = -1.02 + 1.75 * k / 33; q0 = np.array([s * .02, math.sin(a), math.cos(a)]); q1 = e + rng.normal(0, .07, 3) + (np.array([0, 0, .34]) * (k / 33 - .5)); q1 /= np.linalg.norm(q1); t = np.linspace(0, 1, 12)[:, None]
                side = np.array([s * .75, -.35 + .5 * k / 33, .55]) * (.9 if st == "bun" else .25); q = (1 - t) * q0 + t * q1 + side * np.sin(np.pi * t); q /= np.linalg.norm(q, axis=1, keepdims=True)
                b.tube(q * [1.055, 1.07, 1.015] * (1 + .018 * rng.random()) + [0, .10, .15], .075 * (.55 + .45 * np.sin(np.pi * np.clip(t[:, 0] * .8 + .15, 0, 1))), mat, 8, .55)
        if st == "pigtails":
            rib = M.pbr("Ribbon", "#ffcf3f", .5, sheen=.3)
            for s in (-1, 1):
                b.lathe([(.05, -.09), (.17, -.06), (.17, .06), (.05, .09)], rib, (s * 1.12, .22, .22), 16, (0, s * 1.1, 0))
                for k in range(20):
                    a = k * 2.39996; o = np.array([.12 * math.cos(a), .12 * math.sin(a), 0]) * math.sqrt((k + .5) / 20) * 1.1; t = np.linspace(0, 1, 9)[:, None]
                    base = np.array([s * 1.16, .22, .20]) + o
                    pts = base + t * np.array([s * .42, .05, -.05]) + t ** 2 * np.array([s * .02, 0, -.85]) + o * np.sin(t * np.pi) * 1.1
                    b.tube(pts, .062 * np.sin(np.pi * np.clip(t[:, 0] * .75 + .22, 0, 1)) + .004, mat, 8, .8)
        else:
            v, f = S.mesh(lambda q: S.ellipsoid(q, (0, 1.12, .25), (.36, .30, .34)) + .02 * np.sin(q[..., 0] * 30 + q[..., 2] * 18), (-.5, .7, -.2), (.5, 1.5, .7), .05)
            b.raw(v, f.tolist(), mat, uv=[[(0, 0)] * 3] * len(f), smooth=True)
    for q in range(len(b.v)): b.v[q] = b.v[q] * p["hr"]
    return b


# ------------------------------------------------------------------ rig
BONES_DEF = ["hips", "spine", "chest", "neck", "head"]


def bone_table(p):
    j = J(p); z = lambda *a: np.array(a, float); hz = p["head_z"]; t = {}
    t["hips"] = (z(0, 0, p["hip"] - .02), z(0, 0, p["hip"] + .09), None)
    t["spine"] = (t["hips"][1], z(0, 0, p["chest"]), "hips"); t["chest"] = (t["spine"][1], z(0, .01, p["sh"] + .02), "spine")
    nk = z(0, .015, hz - p["hr"] * .80); t["neck"] = (t["chest"][1], nk, "chest"); t["head"] = (nk, nk + z(0, 0, p["hr"] * 1.8), "neck")
    for s, x in (("L", 1), ("R", -1)):
        m = lambda v: np.array([v[0] * x, v[1], v[2]]); hn = p["hand"]
        t[f"shoulder.{s}"] = (z(.03 * x, 0, p["sh"] - .01), m(j["shoulder"]), "chest")
        t[f"uparm.{s}"] = (m(j["shoulder"]), m(j["elbow"]), f"shoulder.{s}"); t[f"forearm.{s}"] = (m(j["elbow"]), m(j["wrist"]), f"uparm.{s}")
        k = j["wrist"] + j["d"] * .058 * hn; k2 = k + j["d"] * .028 * hn; t[f"hand.{s}"] = (m(j["wrist"]), m(k), f"forearm.{s}")
        t[f"fingers.{s}"] = (m(k), m(k2), f"hand.{s}"); t[f"tips.{s}"] = (m(k2), m(k2 + j["d"] * .035 * hn), f"fingers.{s}")
        tb = j["wrist"] + j["d"] * .022 * hn + z(0, -.022, 0) * hn; t[f"thumb.{s}"] = (m(tb), m(tb + (j["d"] * .6 + z(0, -.8, 0)) * .05 * hn), f"hand.{s}")
        t[f"thigh.{s}"] = (m(j["hip"]), m(j["knee"]), "hips"); t[f"shin.{s}"] = (m(j["knee"]), m(j["ankle"]), f"thigh.{s}")
        t[f"foot.{s}"] = (m(j["ankle"]), m(j["ankle"] + z(0, -.10, -.055)), f"shin.{s}")
        t[f"hand_ik.{s}"] = (m(j["wrist"]), m(k), None); t[f"foot_ik.{s}"] = (m(j["ankle"]), m(j["ankle"] + z(0, -.10, -.055)), None)
        t[f"elbow.{s}"] = (m(j["elbow"] + z(.05, .45, 0)), m(j["elbow"] + z(.05, .45, .05)), None)
        t[f"knee.{s}"] = (m(j["knee"] + z(0, -.6, 0)), m(j["knee"] + z(0, -.6, .05)), None)
    t["eye_target"] = (z(0, -2, hz), z(0, -2, hz + .06), None)
    return t


def _pole_angle(b, e, pole):
    n = (e.tail_local - b.head_local).cross(pole - b.head_local); ax = n.cross(b.tail_local - b.head_local)
    a = b.x_axis.angle(ax); return -a if b.x_axis.cross(ax).angle(b.tail_local - b.head_local) < 1 else a


def rig(p, coll):
    t = bone_table(p); ad = bpy.data.armatures.new(p["name"] + "_Rig"); o = bpy.data.objects.new(p["name"], ad); o["girth"] = p["girth"]; coll.objects.link(o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); eb = {}
    for n, (a, b, par) in t.items():
        e = ad.edit_bones.new(n); e.head, e.tail = Vector(a), Vector(b); eb[n] = e
        if par: e.parent = eb[par]
        e.use_deform = not any(k in n for k in ("_ik", "elbow", "knee", "eye"))
    bpy.ops.object.mode_set(mode="OBJECT")
    for s in "LR":
        for bone, up, ctl, pole in ((f"forearm.{s}", f"uparm.{s}", f"hand_ik.{s}", f"elbow.{s}"), (f"shin.{s}", f"thigh.{s}", f"foot_ik.{s}", f"knee.{s}")):
            c = o.pose.bones[bone].constraints.new("IK"); c.name = "IK"; c.target = o; c.subtarget = ctl; c.pole_target = o; c.pole_subtarget = pole; c.chain_count = 2
            c.use_stretch = False
            c.pole_angle = _pole_angle(ad.bones[up], ad.bones[bone], ad.bones[pole].head_local)
        for bone, ctl in ((f"hand.{s}", f"hand_ik.{s}"), (f"foot.{s}", f"foot_ik.{s}")):
            c = o.pose.bones[bone].constraints.new("COPY_ROTATION"); c.name = "ROT"; c.target = o; c.subtarget = ctl
    for b in o.pose.bones: b.rotation_mode = "QUATERNION"
    return o, t


RAD = dict(hips=.150, spine=.155, chest=.140, neck=.05, shoulder=.055, uparm=.058, forearm=.048, thigh=.074, shin=.058)


def skin(o, arm, t, bones, power=5):
    """Smooth automatic weights from distance to bone segments."""
    n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    g = arm.get("girth", 1.); D = np.stack([np.maximum(S.capsule(v, t[b][0], t[b][1], RAD.get(b.split(".")[0], .05) * g), 0) for b in bones], 1)
    w = 1 / (D + .010) ** (power * .8)
    top = np.argsort(-w, 1)[:, 3:]; np.put_along_axis(w, top, 0, 1); w /= w.sum(1, keepdims=True); set_weights(o, arm, bones, w)


def set_weights(o, arm, bones, w):
    for k, b in enumerate(bones):
        g = o.vertex_groups.new(name=b); q = np.round(w[:, k] * 60).astype(int)
        for lv in np.unique(q):
            if lv: g.add(np.where(q == lv)[0].tolist(), lv / 60, "REPLACE")
    o.parent = arm; m = o.modifiers.new("Armature", "ARMATURE"); m.object = arm


# ------------------------------------------------------------------ build
def build(p, coll=None):
    """Create the full character. Returns a Character controller."""
    def post(u):
        """Face-shape morph: longer, narrower lower face for adults."""
        u = np.array(u, dtype=float); zz = u[..., 2]; k = np.clip(-zz, 0, 1); lf = p["long"]; u[..., 0] = u[..., 0] * (1 - (lf - 1) * .55 * k); u[..., 2] = np.where(zz < 0, zz * lf, zz); return u
    coll = coll or bpy.context.scene.collection; j = J(p); arm, t = rig(p, coll); nm = p["name"]; res = p["res"]; g = p["girth"]; hr = p["hr"]
    x1 = lambda v: (abs(v[..., 0]),); hz = p["head_z"]
    def mir(q): r = q.copy(); r[..., 0] = np.abs(r[..., 0]); return r
    sk = M.pbr(f"Skin_{nm}", vcol="Col", rough=.58, sss=.10 if res <= 1.1 else 0, spec=.35, tex="skin", scale=9, nrm=.22)
    skin_c = np.array(M.rgb(p["skin"])[:3]); parts = []
    # head -------------------------------------------------------------
    v, f = S.mesh(lambda q: _head(q, p), (-1.25, -1.25, -1.35), (1.25, 1.25, 1.25), .026 * res)
    depth = _skull(v); inner = (S.ellipsoid(v, (0, -.95, ZC), (W * 1.02, .44, H0 * 1.03)) < .012) & (v[:, 1] > -.955) & (depth < -.012)
    c = np.tile(skin_c, (len(v), 1)); x, y, z = v.T; blush = np.exp(-(((np.abs(x) - .52) / .22) ** 2 + ((z + .30) / .17) ** 2)) * (y < 0)
    blush = .55 * blush + .45 * np.exp(-(x / .12) ** 2 - ((z + .2) / .12) ** 2) * (y < -.9) + .35 * (np.abs(x) > .93) * (np.abs(z + .1) < .35)
    c = c * (1 - blush[:, None] * [.02, .30, .32])
    lip = np.exp(-(np.maximum(np.abs(np.hypot(x / W, (z - ZC) / H0) - 1.12), 0) / .16) ** 2) * (y < -.86) * (np.abs(x) < W * .98); c = c * (1 - lip[:, None] * [.05, .28, .22])
    c = c * (1 + .05 * S.noise(v, 3, 3)[:, None]); c[inner] = [.10, .012, .014]
    b0 = mouth_warp(v, **CLOSED); off = np.array([0, 0, hz]); head = from_arrays(f"{nm}_Head", post(b0) * hr + off, f, [sk], c, coll)
    if p["face"]:
        head.shape_key_add(name="Basis")
        for k, a in KEYS.items():
            sh = head.shape_key_add(name=k); sh.data.foreach_set("co", (post(mouth_warp(v, **a)) * hr + off).astype(np.float32).ravel()); sh.value = 0; sh.slider_min = -1
    nw = np.clip((v[:, 2] + 1.05 + .9 * np.clip(-v[:, 1] - .05, 0, .5)) / .28, 0, 1); nw = nw * nw * (3 - 2 * nw)
    set_weights(head, arm, ["neck", "head"], np.stack([1 - nw, nw], 1)); parts.append(head)
    hm = M.pbr(f"Hair_{nm}", p["hair"], .42, spec=.5, sheen=.12); ho = hair(p, hm).build(f"{nm}_Hair", coll); ho.data.transform(Matrix.Translation(off)); 
    def to_head(o, loc=None):
        o.parent = arm; o.parent_type = "BONE"; o.parent_bone = "head"; bl = arm.data.bones["head"]
        o.matrix_parent_inverse = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        if loc is not None: o.location = loc
        return o
    to_head(ho); ey = {}; R = p["eye"]
    em = M.eye(f"Eye_{nm}", p["iris"]); lash = M.pbr("Lash", "#0c0806", .5); white = M.pbr("Teeth", "#f4efe6", .2, coat=.5)
    lidm = M.pbr(f"Lid_{nm}", p["skin"], .56, spec=.32, sss=.10 if res == 1 else 0)
    for s, sx in (("L", 1), ("R", -1)):
        c0 = Vector((sx * .355, R - .965, .03)) * hr + Vector(off); b = Builder(); n = 28 if res > 1 else 48
        b.lathe([(math.sin(a), -math.cos(a)) for a in np.linspace(.001, math.pi - .001, n // 2)], em, seg=n, rot=(math.pi / 2, 0, 0), cap=False)
        e = b.build(f"{nm}_Eye.{s}", coll); e.scale = (R * hr,) * 3; to_head(e, c0); ct = e.constraints.new("DAMPED_TRACK"); ct.target = arm; ct.subtarget = "eye_target"; ct.track_axis = "TRACK_NEGATIVE_Y"
        lids = []
        for up in (1, -1):
            b = Builder(); nu, nv = 20, 14; vv = []; r = R * 1.075
            for k in range(nv):
                th = up * k / (nv - 1) * math.radians(125)
                for i in range(nu):
                    al = (i / (nu - 1) - .5) * math.pi * .995; vv.append((r * math.sin(al), -r * math.cos(al) * math.cos(th), r * math.cos(al) * math.sin(th)))
            ff = [[k * nu + i, k * nu + i + 1, (k + 1) * nu + i + 1, (k + 1) * nu + i][::up] for k in range(nv - 1) for i in range(nu - 1)]
            b.raw(vv, ff, lidm, smooth=True); al = np.linspace(-1.40, 1.40, 17)
            pts = np.stack([(r + .008) * np.sin(al), -(r + .008) * np.cos(al), 0 * al], 1)
            if up > 0:
                w = (.020 + .016 * np.clip(al * sx, 0, 2)) * R / .30; b.tube(pts, w * np.cos(al * .85), lash, 6)
                for a0 in ((.62, .86, 1.08) if p["hairstyle"] in ("pigtails", "bun") else ()):                                   # outer lashes
                    q = np.array([(r + .01) * math.sin(a0 * sx), -(r + .01) * math.cos(a0), 0]); b.tube([q, q * 1.12 + [0, 0, .012], q * 1.22 + [0, 0, .05]], [.010, .007, .002], lash, 5)
            else: b.tube(pts, .012 * np.cos(al * .9), lidm, 6)
            lo = b.build(f"{nm}_Lid{'U' if up > 0 else 'D'}.{s}", coll); lo.data.transform(Matrix.Scale(hr, 4)); to_head(lo, c0); lids.append(lo)
        b = Builder(); tt = np.linspace(0, 1, 9); bp = np.stack([sx * (.15 + .47 * tt), -.985 + .30 * tt ** 1.7, .470 + .050 * np.sin(tt * 2.7) - .06 * tt], 1); cb = bp.mean(0)
        b.tube((bp - cb) * hr, (.050 - .026 * tt) * hr * p["brow"], hm, 8, .7); br = b.build(f"{nm}_Brow.{s}", coll); bc = Vector(cb * hr) + Vector(off); to_head(br, bc)
        ey[s] = dict(eye=e, up=lids[0], lo=lids[1], brow=br, brow0=bc)
    b = Builder(); al = np.linspace(-1.0, 1.0, 15); b.tube(np.stack([.25 * np.sin(al), -.60 - .24 * np.cos(al), ZC + .105 - .0 * al], 1), .038, white, 8)
    to = M.pbr("Tongue", "#c2494f", .35); vt, ft = S.mesh(lambda q: S.ellipsoid(q, (0, -.66, ZC - .15), (.17, .17, .05)), (-.25, -.9, ZC - .25), (.25, -.4, ZC), .03); b.raw(vt, ft.tolist(), to, smooth=True)
    tth = b.build(f"{nm}_Teeth", coll); tth.data.transform(Matrix.Translation(off) @ Matrix.Diagonal((hr, hr, hr * p["long"], 1))); to_head(tth)
    if p.get("moustache"):
        b = Builder(); tt = np.linspace(0, 1, 9)
        for sx in (-1, 1):
            for k in range(5): b.tube(post(np.stack([sx * (.01 + .30 * tt), -1.005 + .17 * tt ** 1.6 - .012 * k, -.345 - .018 * k - .055 * tt ** 1.5], 1)) * hr + off, (.030 * np.sin(np.pi * np.clip(tt * .8 + .2, 0, 1)) + .003) * hr, hm, 6)
        to_head(b.build(f"{nm}_Moustache", coll))
    if p.get("bindi"):
        b = Builder(); b.lathe([(.034 * hr, 0), (.028 * hr, .012 * hr), (.001, .016 * hr)], M.pbr("Bindi", "#c1101f", .4), Vector((0, -.915, .34)) * hr + Vector(off), 16, (math.pi / 2 - .15, 0, 0)); gd = M.gold()
        for sx in (-1, 1):
            c_ = post(np.array([sx * 1.02, .02, -.42])) * hr + off; b.lathe([(.001, .010), (.0035, .009), (.004, .004), (.009, -.004), (.011, -.012), (.001, -.013)], gd, c_, 14); b.lathe([(.001, .003), (.003, 0), (.001, -.003)], gd, c_ - [0, 0, .016], 8)
        to_head(b.build(f"{nm}_Jewels", coll)); b = Builder()
        for sd, sx in (("L", 1), ("R", -1)):
            b = Builder()
            for k in range(4):
                c_ = (j["wrist"] - j["d"] * (.030 + .013 * k)) * [sx, 1, 1]; b.lathe([(.030, -.004), (.034, -.004), (.034, .004), (.030, .004), (.030, -.004)], (gd, M.pbr("Bangle", "#c1101f", .2, coat=1.))[k % 2], c_, 24, Vector(j["d"] * [sx, 1, 1]).to_track_quat("Z", "Y").to_euler(), cap=False)
            o = b.build(f"{nm}_Bangles.{sd}", coll); set_weights(o, arm, [f"forearm.{sd}"], np.ones((len(o.data.vertices), 1)))
    # clothing ---------------------------------------------------------
    sh, el, wr, hipj, kn, an, d = (j[k] for k in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle", "d")); out = p["outfit"]; hp = p["hip"]
    torso_b = ["hips", "spine", "chest", "neck"]; arms_b = [f"{a}.{s}" for a in ("shoulder", "uparm", "forearm") for s in "LR"]; legs_b = ["hips"] + [f"{a}.{s}" for a in ("thigh", "shin") for s in "LR"]
    long = out == "hoodie"; slv = wr if out in ("hoodie", "kurta") else sh + (el - sh) * .78; sr = {"hoodie": 1., "kurta": .90}.get(out, .94)
    zlo = {"hoodie": hp - .035, "shirt": hp - .02, "frock": hp - .02, "kurta": hp * .62, "saree": hp + .05}[out]
    def top(q0):
        q = mir(q0); y = q.copy(); y[..., 1] = y[..., 1] * 1.22; w = p["shw"]
        dd = S.capsule(y, (0, 0, hp + .02), (0, 0, p["chest"]), .150 * g, .135 * g if out != "hoodie" else .148 * g)
        dd = S.smin(dd, S.capsule(q, (0, .005, p["sh"] + (-.035 if g <= 1.05 else .012)), tuple(sh + [-.02, 0, -.012 if g <= 1 else -.022]), .062 * g + .015, .060 * g), .06)
        if g > 1.05: dd = S.smin(dd, S.capsule(q, (0, .01, p["sh"] + .05), tuple(sh + [-.03, 0, -.005]), .062, .052), .05)
        a = S.capsule(q, sh, el, .060 * g * sr, .053 * g * sr)
        if long or out == "kurta": a = S.smin(a, S.capsule(q, el, wr, .053 * g * sr, .046 * g * sr), .02)
        a = S.smax(a, (q - slv.astype(np.float32)) @ d.astype(np.float32), .008); dd = S.smin(dd, a, .05 if g <= 1.05 else .09)
        if out == "kurta": dd = S.smin(dd, S.capsule(y, (0, 0, zlo), (0, 0, hp + .08), .19 * g, .145 * g), .06)
        if out == "hoodie":
            dd = S.smin(dd, S.box(q, (0, -.118, hp + .085), (.082, .028, .058), .02), .012)
            hq = S.rot(q, (0, .03, p["sh"] + .035), 0, -.42); hd = S.torus(hq, (0, .035, p["sh"] + .035), 2, .088, .034)
            hd = S.smin(hd, S.ellipsoid(q, (0, .115, p["sh"] - .02), (.105, .050, .105)), .06); dd = S.smin(dd, hd, .022)
        if out in ("shirt", "kurta"): dd = S.smin(dd, S.torus(S.rot(q, (0, .01, p["sh"]), 0, .22), (0, .005, p["sh"] + .062), 2, .066, .013), .008)
        dd = dd + (.0045 * S.noise(q0, 14, 2, 1) + .0035 * np.sin((q @ d.astype(np.float32)) * 150) * np.exp(-(S.sphere(q, el, 0) / .055) ** 2)) * g
        if out != "saree": dd = S.smax(dd, zlo - q[..., 2], .012)
        return S.sub(dd, S.capsule(q, (0, .015, p["sh"]), (0, .0, p["sh"] + .2), .056 if out == "hoodie" else (.050 if g < .9 else .060), .085), .012)
    X = sh[0] + p["upper"] + p["fore"] * .6 + .1; bw = .25 * g + .02
    v, f = S.mesh(top, (-X, -bw, min(zlo, hp) - .14), (X, bw, p["sh"] + .13), .0085 * res)
    tm = M.pbr(f"Top_{nm}", p["top"], .85, tex="knit", scale=7 if long else 10, nrm=.16 if long else .12, sheen=.35)
    o = from_arrays(f"{nm}_Top", v, f, [tm], None, coll); skin(o, arm, t, torso_b + arms_b + (["thigh.L", "thigh.R"] if out == "kurta" else [])); parts.append(o)
    if out == "hoodie":                                                     # ribbed cuffs, hem, drawstrings
        rm = M.pbr(f"Rib_{nm}", "#e2930a", .9, tex="knit", scale=5, sheen=.3)
        def rib(q0):
            q = mir(q0); y = q.copy(); y[..., 1] *= 1.22; ang = np.arctan2(y[..., 1], y[..., 0])
            h = S.smax(np.abs(np.hypot(y[..., 0], y[..., 1]) - .148) - .012, np.abs(q[..., 2] - hp + .032) - .026, .012) + .002 * np.sin(ang * 60)
            u = (q - wr.astype(np.float32)) @ d.astype(np.float32); return np.minimum(h, S.smax(S.capsule(q, wr - d * .05, wr + d * .05, .0445), np.abs(u + .004) - .019, .012))
        v, f = S.mesh(rib, (-X, -.2, hp - .1), (X, .2, wr[2] + .08), .0065 * res); o = from_arrays(f"{nm}_Rib", v, f, [rm], None, coll); skin(o, arm, t, torso_b + arms_b); parts.append(o)
        b = Builder(); cm = M.pbr("Cord", "#fbf3df", .8)
        for s in (-1, 1): b.tube([(s * .034, -.098, p["sh"] + .028), (s * .040, -.135, p["sh"] - .01), (s * .043, -.148, p["sh"] - .07), (s * .046, -.150, p["sh"] - .13)], [.0045, .0045, .0045, .007], cm, 8)
        o = b.build(f"{nm}_Cord", coll); skin(o, arm, t, ["chest"]); parts.append(o)
    pants = out in ("hoodie", "shirt", "kurta")
    if pants:
        lr = 1.0 if out != "kurta" else .82
        def leg(q0):
            q = mir(q0); dd = S.ellipsoid(q, (0, 0, hp - .005), (.130 * g, .108 * g, .10)); l = S.smin(S.capsule(q, hipj, kn, .079 * g * lr, .063 * g * lr), S.capsule(q, kn, an, .063 * g * lr, .057 * g * lr), .02)
            dd = S.smin(dd, l, .03); dd = S.smin(dd, S.smax(S.capsule(q, an + [0, 0, .0], an + [0, 0, .1], .065 * g * lr), np.abs(q[..., 2] - an[2] - .015) - .018, .01), .006)
            dd = dd + (.004 * S.noise(q0, 15, 2, 2) + .003 * np.sin(q[..., 2] * 130 + q[..., 0] * 30) * (np.exp(-((q[..., 2] - an[2] - .06) / .05) ** 2) + .7 * np.exp(-((q[..., 2] - kn[2]) / .04) ** 2))) * g
            if out == "hoodie": dd = S.smax(dd, q[..., 2] - hp + .005, .02)
            return S.smax(dd, an[2] - .008 - q[..., 2], .008)
        v, f = S.mesh(leg, (-.24 * g, -.18 * g, .06), (.24 * g, .18 * g, hp + .13), .0085 * res)
        o = from_arrays(f"{nm}_Pants", v, f, [M.pbr(f"Pants_{nm}", p["bottom"], .85, tex="denim", scale=5, nrm=.5, sheen=.1)], None, coll); skin(o, arm, t, legs_b, 6); parts.append(o)
    else:
        z0 = .30 if out == "frock" else .07; z1 = hp + (.03 if out == "frock" else .12); r0 = .235 if out == "frock" else .20; r1 = .125 * g
        def skirt(q):
            k = np.clip((z1 - q[..., 2]) / (z1 - z0), 0, 1); ang = np.arctan2(q[..., 1], q[..., 0]); r = r1 + (r0 - r1) * k ** (.75 if out == "frock" else .6) + .012 * k * np.sin(ang * (14 if out == "frock" else 18) + 2 * np.sin(ang * 3))
            dd = (np.hypot(q[..., 0], q[..., 1] * 1.12) - r) * .8; dd = S.smax(dd, -np.maximum(dd + .022, q[..., 2] - z1 + .06), .008); return S.smax(dd, np.maximum(z0 - q[..., 2], q[..., 2] - z1), .012)
        v, f = S.mesh(skirt, (-.32, -.32, z0 - .03), (.32, .32, z1 + .03), .010 * res); col = np.tile(M.rgb(p["top" if out == "frock" else "bottom"])[:3], (len(v), 1))
        tr = np.abs(v[:, 2] - z0 - .035) < .014 if out == "frock" else np.abs(v[:, 2] - z0 - .05) < .04; col[tr] = M.rgb("#ffd35a")[:3]
        o = from_arrays(f"{nm}_Skirt", v, f, [M.pbr(f"Skirt_{nm}", vcol="Col", rough=.8, tex="knit", scale=8, nrm=.3, sheen=.3)], col, coll); skin(o, arm, t, ["hips", "thigh.L", "thigh.R"] + (["shin.L", "shin.R"] if out == "saree" else []), 2.2); parts.append(o)
        if out == "saree":                                                  # pallu drape
            b = Builder(); nu, nv = 60, 22; vv = []; hz0 = hp + .02
            for a_ in range(nu):
                k = a_ / (nu - 1); fr = min(k / .52, 1); bk = max(0, (k - .52) / .48); cx = -.11 + .245 * fr - .05 * bk; cz = hz0 + (p["sh"] + .055 - hz0) * fr - (p["sh"] + .10 - hz0 + .12) * bk; wd = .115 - .035 * math.sin(math.pi * min(1, k / .52)) * 0 - .045 * math.exp(-((k - .52) / .12) ** 2)
                for c_ in range(nv):
                    w_ = (c_ / (nv - 1) - .5) * 2; px = cx - w_ * wd * (.55 if bk == 0 else 1.); pz = cz + w_ * wd * (.55 if bk == 0 else 0); Rb = .152 * g + .02 * max(0, 1 - abs(pz - p["chest"]) / .15); yy = math.sqrt(max(.0016, Rb * Rb - min(px * px, Rb * Rb))) / 1.22 + .014
                    top_ = max(0, min(1, (pz - p["sh"] + .06) / .09)); yy *= 1 - .75 * top_; sg = -1 if k < .52 else 1; bl = max(-1, min(1, (k - .52) / .05)); pl = .005 * math.sin(w_ * 16 + 1.5 * k); vv.append((px, bl * yy + pl if abs(bl) < 1 else sg * (yy + pl + .02 * bk), pz + .006 * math.cos(w_ * 16) * top_))
            b.raw(vv, [[a_ * nv + c_, a_ * nv + c_ + 1, (a_ + 1) * nv + c_ + 1, (a_ + 1) * nv + c_] for a_ in range(nu - 1) for c_ in range(1, nv - 2)], M.pbr(f"Drape_{nm}", p["bottom"], .6, tex="knit", scale=8, sheen=.4), smooth=True)
            b.raw(vv, [[a_ * nv + c_, a_ * nv + c_ + 1, (a_ + 1) * nv + c_ + 1, (a_ + 1) * nv + c_] for a_ in range(nu - 1) for c_ in (0, nv - 2)], M.pbr("Zari", "#ffd35a", .35, .6), smooth=True); o = b.build(f"{nm}_Drape", coll); skin(o, arm, t, ["hips", "spine", "chest"], 3); parts.append(o)
    # hands / bare limbs -----------------------------------------------
    hn = p["hand"]; wv, dv = wr, d; pn = np.array([-math.sin(math.radians(55)), 0, -math.cos(math.radians(55))]); sv = np.array([0, -1., 0])   # palm normal, thumb side
    def hand(q):
        dd = None
        for k, (o_, L) in enumerate(((.0245, .050), (.0085, .057), (-.0075, .053), (-.0225, .041))):
            a = wv + (dv * .012 + sv * o_ * .55) * hn; b_ = wv + (dv * .058 + sv * o_) * hn; m_ = b_ + (dv * L * .5 + pn * .006) * hn; e_ = m_ + (dv * L * .5 + pn * .012) * hn
            pal = S.capsule(q, a, b_, .0165 * hn, .0135 * hn); fi = S.smin(S.capsule(q, b_, m_, .0112 * hn, .0105 * hn), S.capsule(q, m_, e_, .0105 * hn, .0092 * hn), .002)
            r_ = S.smin(pal, fi, .006); dd = (r_, pal) if dd is None else (np.minimum(dd[0], r_), S.smin(dd[1], pal, .016))
        r_ = S.smin(dd[0], dd[1], .006); a = wv + (dv * .012 + sv * .012) * hn; b_ = wv + (dv * .034 + sv * .036 + pn * .008) * hn; c_ = b_ + (dv * .030 + sv * .016 + pn * .008) * hn
        r_ = S.smin(r_, S.smin(S.capsule(q, a, b_, .016 * hn, .0125 * hn), S.capsule(q, b_, c_, .0125 * hn, .0100 * hn), .004), .010)
        return S.smin(r_, S.capsule(q, wv - dv * .05, wv + dv * .02, .019 * hn), .012)
    lo = np.minimum(wr - d * .06, wr + d * .15 * hn) - .06; hi = np.maximum(wr - d * .06, wr + d * .15 * hn) + .06; lo[1] -= .05
    v, f = S.mesh(hand, lo, hi, .0030 * res); limb = out in ("shirt", "frock", "saree")
    for s, sx in (("L", 1), ("R", -1)):
        vv = v * [sx, 1, 1]; ff = f if sx > 0 else f[:, ::-1]; u = (v - wr) @ d / hn; sd = (v - wr) @ sv / hn; thumb = np.clip((sd - .024 - .012 * (u > .045)) / .010, 0, 1) * (u < .085) * (u > .01)
        st = lambda a, b_, z_: np.clip((z_ - a) / (b_ - a), 0, 1); tip = st(.079, .091, u); fin = st(.050, .066, u)
        w = np.stack([st(-.012, .006, -u) if False else 1 - st(-.02, .008, u), st(-.02, .008, u) * (1 - fin) * (1 - thumb), fin * (1 - tip) * (1 - thumb), tip * (1 - thumb), thumb * st(-.02, .008, u)], 1); w /= w.sum(1, keepdims=True) + 1e-9
        c = np.tile(skin_c, (len(v), 1)) * (1 - .10 * np.clip(((v - wr) @ pn / hn - .002) / .02, -1, 1)[:, None] * [-.9, -.8, -.7]); o = from_arrays(f"{nm}_Hand.{s}", vv, ff, [sk], c, coll); set_weights(o, arm, [f"forearm.{s}", f"hand.{s}", f"fingers.{s}", f"tips.{s}", f"thumb.{s}"], w); parts.append(o)
    if limb:
        def bare(q0):
            q = mir(q0); dd = S.smin(S.capsule(q, sh, el, .034 * g, .034 * g), S.capsule(q, el, wr, .035 * g, .021 * g), .015)
            return S.smax(dd, (slv - d * .012).astype(np.float32) @ d.astype(np.float32) - q @ d.astype(np.float32), .004)      # nothing hidden under the sleeve, so skin can never poke through
        v, f = S.mesh(bare, (-X, -.1, wr[2] - .05), (X, .1, p["sh"] + .1), .009 * res); o = from_arrays(f"{nm}_Arms", v, f, [sk], np.tile(skin_c, (len(v), 1)), coll); skin(o, arm, t, arms_b); parts.append(o)
    if out == "frock":
        v, f = S.mesh(lambda q: S.smin(S.capsule(mir(q), hipj, kn, .055, .043), S.capsule(mir(q), kn, an - [0, 0, .02], .043, .031), .015), (-.2, -.12, .03), (.2, .12, hp + .08), .009)
        c = np.tile(skin_c, (len(v), 1)); c[v[:, 2] < .125] = [.85, .83, .8]; o = from_arrays(f"{nm}_Legs", v, f, [sk], c, coll); skin(o, arm, t, legs_b); parts.append(o)
    # shoes --------------------------------------------------------------
    sc = .84 if nm == "Sister" else (1.18 if hp > .75 else 1.)
    def shoe(q):
        q = (q - [an[0], 0, 0]) / sc; y = q[..., 1]; wx = .043 + .008 * np.exp(-((y + .085) / .05) ** 2); n_ = q / 1.0; n_ = n_.copy(); n_[..., 0] = n_[..., 0] / wx * .045
        dd = S.smin(S.ellipsoid(n_, (0, -.080, .038), (.046, .072, .040)), S.ellipsoid(n_, (0, .020, .050), (.041, .058, .056)), .04); dd = S.smin(dd, S.capsule(q, (0, .012, .07), (0, .014, .105), .040, .044), .03)
        dd = S.sub(dd, S.capsule(q, (0, .012, .100), (0, .014, .2), .034), .008); so = S.smax(S.smin(S.ellipsoid(n_, (0, -.080, .012), (.054, .080, .2)), S.ellipsoid(n_, (0, .020, .012), (.049, .066, .2)), .05), np.abs(q[..., 2] - .014) - .014, .007)
        return S.smin(dd, so, .003) * sc
    v, f = S.mesh(shoe, (an[0] - .08 * sc, -.18 * sc, -.01), (an[0] + .08 * sc, .11 * sc, .16 * sc), .0042 * res); c = np.tile(M.rgb(p["shoe"])[:3], (len(v), 1)); zz = v[:, 2] / sc
    c[zz < .028] = np.array([.80, .79, .76]) if hp < .75 else .02; c[(zz > .011) & (zz < .0165)] = M.rgb("#e2930a")[:3] if nm == "Aarav" else c[0] * .7; b = Builder(); lm = M.pbr("Lace", "#ffffff", .8)
    if nm == "Aarav":
        for k in range(4): yy = -.045 + .021 * k; zz_ = .077 + .010 * k; b.tube([(an[0] + x_ * .024, yy + .003 * abs(x_), zz_ - .009 * x_ * x_) for x_ in np.linspace(-1, 1, 7)], .0042, lm, 6)
    smt = M.pbr(f"Shoe_{nm}", vcol="Col", rough=.45, coat=.1)
    for s, sx in (("L", 1), ("R", -1)):
        o = from_arrays(f"{nm}_Shoe.{s}", v * [sx, 1, 1], f if sx > 0 else f[:, ::-1], [smt], c, coll); set_weights(o, arm, [f"foot.{s}"], np.ones((len(v), 1))); parts.append(o)
        if b.v:
            o = b.build(f"{nm}_Lace.{s}", coll); o.data.transform(Matrix.Scale(sx, 4, (1, 0, 0))); set_weights(o, arm, [f"foot.{s}"], np.ones((len(o.data.vertices), 1))); parts.append(o)
    ch = Character(p, arm, t, head, ey, j); ch.set(); return ch


class Character:
    """Pose controller: all values are plain numbers in character space, so animation code stays readable."""
    def __init__(s, p, arm, t, head, ey, j):
        s.p, s.arm, s.t, s.head, s.ey, s.j = p, arm, t, head, ey, j; s.rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}; s.blink = 0

    def _rot(s, bone, e):
        B = s.rest[bone].to_3x3(); s.arm.pose.bones[bone].rotation_quaternion = (B.inverted() @ Euler(e).to_matrix() @ B).to_quaternion()

    def _ctl(s, bone, pos, R=None):
        r = s.rest[bone]; m = Matrix.Translation(pos) @ ((R or Matrix.Identity(3)) @ r.to_3x3()).to_4x4(); l, q, _ = (r.inverted() @ m).decompose()
        pb = s.arm.pose.bones[bone]; pb.location = l; pb.rotation_quaternion = q

    def rest_hand(s, side):
        """Relaxed hanging hand position."""
        x = 1 if side == "L" else -1; sh = s.j["shoulder"]; L = (s.p["upper"] + s.p["fore"]) * .97
        return np.array([x * (sh[0] + .055), -.035, sh[2] - L])

    def set(s, loc=(0, 0, 0), yaw=0., hips=(0, 0, 0), hips_r=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0),
            handL=None, handR=None, footL=(0, 0, 0, 0), footR=(0, 0, 0, 0), elbowL=None, elbowR=None, curlL=.35, curlR=.35, look=None,
            lid=0., squint=0., brow=0., brow_in=0., brow_tilt=0., mouth=None):
        """hand*: pos or (pos, finger_dir, palm_normal). foot*: (dx,dy,dz,pitch). look: world-space point. lid 0 open..1 closed."""
        a = s.arm; a.location = loc; a.rotation_euler = (0, 0, yaw); pb = a.pose.bones
        B = s.rest["hips"].to_3x3(); pb["hips"].location = B.inverted() @ Vector(hips); s._rot("hips", hips_r)
        for n, r in (("spine", spine), ("chest", chest), ("neck", neck), ("head", head)): s._rot(n, r)
        for sd, h, cu, el in (("L", handL, curlL, elbowL), ("R", handR, curlR, elbowR)):
            x = 1 if sd == "L" else -1; h = s.rest_hand(sd) if h is None else h; c = pb[f"hand.{sd}"].constraints["ROT"]
            if isinstance(h, tuple) and len(h) == 3 and np.ndim(h[0]) == 1:
                pos, dr, pn = (Vector(k) for k in h); dr = dr.normalized(); pn = (pn - dr * pn.dot(dr)).normalized()
                d0 = Vector(s.j["d"] * [x, 1, 1]).normalized(); n0 = Vector((-math.sin(math.radians(55)) * x, 0, -math.cos(math.radians(55))))
                F = lambda d_, n_: Matrix((d_, n_, d_.cross(n_))).transposed(); s._ctl(f"hand_ik.{sd}", pos, F(dr, pn) @ F(d0, n0).inverted()); c.influence = 1
            else: s._ctl(f"hand_ik.{sd}", Vector(h)); c.influence = 0
            r = Vector(s.rest[f"elbow.{sd}"].translation) if el is None else Vector(el); s._ctl(f"elbow.{sd}", r)
            for bn, k in (("fingers", 1.25), ("tips", 1.45)):                 # curl about the forward axis toward the palm
                s._rot(f"{bn}.{sd}", (0, x * cu * k, 0))
            s._rot(f"thumb.{sd}", (0, x * cu * .5, x * cu * .35))
        for sd, ft in (("L", footL), ("R", footR)):
            r = s.rest[f"foot_ik.{sd}"].translation; yaw_f = ft[4] if len(ft) > 4 else 0; s._ctl(f"foot_ik.{sd}", r + Vector(ft[:3]), Euler((ft[3], 0, yaw_f)).to_matrix())
            k = s.rest[f"knee.{sd}"].translation; s._ctl(f"knee.{sd}", k + Vector((ft[0] * .6, ft[1] * .5, 0)))
        hz = s.p["head_z"]; tgt = Vector((0, -2, hz)) if look is None else (Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, "Z")).inverted() @ Vector(look); s._ctl("eye_target", tgt)
        ep = Vector((0, -.1, hz)); gz = tgt - ep; hy = hips_r[2] + spine[2] + chest[2] + neck[2] + head[2]; ay = math.atan2(gz.x, -gz.y); off = (ay - hy + math.pi) % (2 * math.pi) - math.pi   # keep pupils in a natural range
        if abs(off) > .50: h_ = math.hypot(gz.x, gz.y); ay = hy + math.copysign(.50, off); tgt = Vector((ep.x + math.sin(ay) * h_, ep.y - math.cos(ay) * h_, tgt.z)); gz = tgt - ep; s._ctl("eye_target", tgt)
        nod = hips_r[0] + spine[0] + chest[0] + neck[0] + head[0]; gaze = max(-.75, min(.35, math.atan2(gz.z, max(.05, math.hypot(gz.x, gz.y))) + nod))   # lids follow the eyeball
        squint = max(squint, .42 if s.p["hr"] < .14 else .08)
        for sd, x in (("L", 1), ("R", -1)):
            e = s.ey[sd]; up = math.radians(47 * (1 - lid) - 14 * lid - 13 * squint * (1 - lid) + 9 * max(0, brow) * (1 - lid)); dn = math.radians(-47 * (1 - lid) - 14 * lid + 16 * squint * (1 - lid))
            up += gaze * .85 * (1 - lid); dn += gaze * .40 * (1 - lid); e["up"].rotation_euler = (-up, x * brow_tilt * .25, 0); e["lo"].rotation_euler = (-dn, 0, 0)
            e["brow"].location = e["brow0"] + Vector((-x * .02 * max(0, -brow), -.01 * max(0, brow), .13 * brow)) * s.p["hr"]; e["brow"].rotation_euler = (0, -x * (brow_tilt * .45 + .0), 0)
        if s.head.data.shape_keys:
            for k in KEYS: s.head.data.shape_keys.key_blocks[k].value = (mouth or {}).get(k, 0.)

    def key(s, f):
        """Bake the current pose as keyframes at frame f."""
        a = s.arm; a.keyframe_insert("location", frame=f); a.keyframe_insert("rotation_euler", frame=f)
        for b in a.pose.bones:
            n = b.name.split(".")[0]
            if n in ("hips", "hand_ik", "foot_ik", "elbow", "knee", "eye_target"): b.keyframe_insert("location", frame=f)
            if n in ("hips", "spine", "chest", "neck", "head", "hand_ik", "foot_ik", "fingers", "tips", "thumb"): b.keyframe_insert("rotation_quaternion", frame=f)
            if n == "hand": b.constraints["ROT"].keyframe_insert("influence", frame=f)
        if s.p["res"] > 1.2: return
        for e in s.ey.values():
            for k in ("up", "lo", "brow"): e[k].keyframe_insert("rotation_euler", frame=f)
            e["brow"].keyframe_insert("location", frame=f)
        if s.head.data.shape_keys:
            for k in KEYS: s.head.data.shape_keys.key_blocks[k].keyframe_insert("value", frame=f)
