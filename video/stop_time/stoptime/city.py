"""Procedural city: modular buildings, street furniture, plaza, fountain, clock tower and sky."""
import math
import numpy as np
import bpy
from mathutils import Vector
from . import materials as M, foliage as F, sdf as S, textures as T
from .meshkit import Builder, from_arrays

PI2 = 2 * math.pi
PAL = ["#e9a86a", "#d96c4f", "#7fb0a4", "#f0d9a8", "#c98ba0", "#7f9cc4", "#e8c25d", "#b9cfa0", "#e6e0d2"]
SUN = Vector((-.80, .36, .47)).normalized()


def wall(c): return M.pbr("Wall" + c, c, .85, tex="plaster", scale=.28, nrm=.5, uv=True)


class Local:
    """Builds with a facade frame: u along the street, d outwards (toward street), z up."""
    def __init__(s, b, org, u, n): s.b, s.o, s.u, s.n = b, np.array(org, float), np.array(u, float), np.array(n, float); s.yaw = math.atan2(u[1], u[0])
    def p(s, u, d, z): return s.o + s.u * u + s.n * d + np.array([0, 0, z])
    def box(s, u, d, z, su, sd, sz, mat, bevel=.012, rx=0.): s.b.box(s.p(u, d, z), (su, sd, sz), mat, bevel, (rx, 0, s.yaw))
    def quad(s, u, d, z, su, sz, mat): s.b.quad([s.p(u - su / 2, d, z - sz / 2), s.p(u + su / 2, d, z - sz / 2), s.p(u + su / 2, d, z + sz / 2), s.p(u - su / 2, d, z + sz / 2)], mat)


def window(L, u, z, w, h, rng, frame, style, lit):
    gl = M.pbr("WindowGlass", "#1b2a36", .05, coat=1., spec=.8) if not lit else M.pbr("WindowLit", "#3a2a18", .08, emit="#ffb45e", power=1.6, coat=1.)
    L.box(u, -.06, z, w, .06, h, gl, 0); f = .07
    for su, uu, sz, zz in ((w + 2 * f, 0, f, h / 2), (w + 2 * f, 0, f, -h / 2), (f, w / 2, h, 0), (f, -w / 2, h, 0), (.04, 0, h, 0), (w, 0, .04, h * .18)): L.box(u + uu, .02, z + zz, su, .12, sz, frame, .010)
    L.box(u, .10, z - h / 2 - .08, w + .30, .26, .07, frame, .015)
    if style == 0:                                                          # louvred shutters
        sh = M.pbr("Shutter%d" % rng.integers(3), ("#2f6f73", "#7a3b2a", "#3d5f3a")[rng.integers(3)], .6)
        for s in (-1, 1):
            L.box(u + s * (w * .75 + .08), .05, z, w * .46, .05, h + .06, sh, .01)
            for k in range(7): L.box(u + s * (w * .75 + .08), .085, z - h * .40 + k * h * .133, w * .36, .025, .05, sh, .004, .5)
    elif style == 1: L.box(u, .30, z + h / 2 + .16, w + .5, .62, .07, frame, .015, .12)                                # chajja sunshade
    else:                                                                   # arched hood
        for k in range(9): a = math.pi * k / 8; L.box(u - math.cos(a) * (w / 2 + .05), .05, z + h / 2 + math.sin(a) * w * .32, .16, .14, .12, frame, .02)


def balcony(L, u, z, w, rail, slab, rng):
    L.box(u, .52, z, w, 1.05, .12, slab, .02); L.box(u, 1.02, z + .92, w, .06, .06, rail, .015)
    n = int(w / .13)
    for k in range(n + 1): L.box(u - w / 2 + w * k / n, 1.02, z + .48, .022, .022, .86, rail, 0)
    for s in (-1, 1): L.box(u + s * w / 2, .55, z + .92, .05, .98, .05, rail, .01); L.box(u + s * w * .36, .30, z - .16, .10, .5, .20, slab, .02)
    for k in range(rng.integers(2, 5)): uu = u + rng.uniform(-.42, .42) * w; L.b.lathe([(.08, 0), (.13, .22), (.14, .24)], M.pbr("Terracotta", "#b7562f", .8), L.p(uu, .84, z + .06), 12); POTS.append(L.p(uu, .84, z + .28))


POTS = []


def building(coll, name, org, u, n, w, floors, color, sign, seed, hero=False, detail=True, depth=8.):
    rng = np.random.default_rng(seed); b = Builder(); L = Local(b, org, u, n); wl = wall(color); tr = M.pbr("Trim", "#f3ead8", .7, tex="plaster", scale=.5, nrm=.3, uv=True); g0, fh = 3.5, 3.05; H = g0 + floors * fh
    cu = w / 2; L.box(cu, -depth / 2, (H + g0) / 2, w, depth, H - g0, wl, .03); L.box(cu, -depth / 2 - .75, g0 / 2, w, depth - 1.5, g0, wl, .0)
    for s in (.18, w - .18): L.box(s, -.30, g0 / 2, .36, .72, g0, wl if not hero else M.pbr("HeroWood", "#5a2f1a", .5, tex="wood", scale=.7), .03); L.box(s, -.28, .22, .44, .80, .44, tr, .03)
    L.box(cu, .10, g0 + .02, w + .10, .34, .20, tr, .03)
    for k in range(1, floors): L.box(cu, .05, g0 + k * fh, w + .04, .18, .12, tr, .03)
    L.box(cu, .14, H + .02, w + .24, .46, .22, tr, .04); L.box(cu, .05, H - .20, w + .1, .26, .10, tr, .02); L.box(cu, -.06, H + .52, w, .16, .85, wl, .03); L.box(cu, -.06, H + .97, w + .1, .26, .09, tr, .02)
    if detail:
        for k in range(int(w / .42)): L.box(.25 + k * .42, .16, H - .13, .12, .22, .18, tr, .02)                    # dentils
    # shopfront
    warm = M.pbr("ShopGlow", "#40301f", .8, emit="#ffb765", power=.50); inn = M.pbr("ShopIn", "#6b5038", .8); wd = M.pbr("ShopWood", "#6e4526", .55, tex="wood", scale=.8)
    if not hero:
        L.box(cu, -1.40, g0 / 2, w - .7, .05, g0, warm, 0); L.box(cu, -.75, .05, w - .7, 1.5, .10, inn, 0)
        goods = [M.pbr(f"Goods{i}", c, .5) for i, c in enumerate(("#d9402f", "#f2b632", "#2f7fb5", "#58a04a", "#e9e2d0", "#a84f9a"))]
        for r in range(4 if detail else 2):
            L.box(cu, -1.2, .75 + r * .55, w - .9, .34, .05, wd, .008); uu = .6
            while uu < w - .7: s = rng.uniform(.14, .34); hh = rng.uniform(.18, .42); L.box(uu, -1.18, .78 + r * .55 + hh / 2, s * .9, .24, hh, goods[rng.integers(6)], .015); uu += s + rng.uniform(0, .10)
        L.box(cu, -.35, .48, w - 1.6, .55, .95, wd, .03); L.box(cu, -.35, .98, w - 1.5, .65, .06, tr, .02)
        ca, cb = [("#c4372c", "#f5ead6"), ("#1f6f78", "#f5ead6"), ("#e08e2b", "#fff4dd"), ("#3f7d45", "#f7efdc")][rng.integers(4)]; ma, mb = M.pbr("Awn" + ca, ca, .8, tex="knit", scale=3), M.pbr("Awn" + cb, cb, .8, tex="knit", scale=3); nst = int((w - .4) / .36)
        for k in range(nst):
            uu = .2 + (k + .5) * (w - .4) / nst; su = (w - .4) / nst; L.box(uu, .62, 2.78, su, 1.45, .035, (ma, mb)[k % 2], 0, -.38); L.box(uu, 1.29, 2.42, su, .03, .20, (ma, mb)[k % 2], 0)
        zs = 3.24
    else:                                                                   # the antique watch shop
        dk = M.pbr("HeroWood", "#5a2f1a", .5, tex="wood", scale=.7); gd = M.gold(); L.box(cu, -1.45, g0 / 2, w, .05, g0, M.pbr("HeroGlow", "#40301f", .8, emit="#ff8a38", power=.26), 0); L.box(cu, -.7, .06, w, 1.5, .12, dk, 0); dc = 1.05
        for a, c in ((1.95, w - .4),):
            um = (a + c) / 2; ww = c - a; L.box(um, -.12, .42, ww, .20, .84, dk, .03); L.quad(um, -.10, 1.75, ww - .1, 1.75, M.glass()); L.box(um, -.10, 2.68, ww, .16, .14, dk, .02); L.box(um, -.45, .88, ww, .7, .05, dk, .01)
            for k in range(4): L.box(a + (k) * ww / 3, -.10, 1.75, .06, .12, 1.80, dk, .015)
            for k in range(6): L.box(um, -.02, .20 + .0 * k, ww * .9, .04, .04, gd, .01) if k == 0 else None
            for k in range(14):                                            # clocks on display
                uu = a + .28 + (k % 7) * (ww - .5) / 6; r = .15 + .05 * (k % 3); L.b.lathe([(r * 1.12, 0), (r * 1.16, .05), (r, .07)], (gd, dk)[k % 2], L.p(uu, -.55, 1.14 + .44 * (k % 2) + .78 * (k // 7)), 24, (math.pi / 2, 0, L.yaw + math.pi), cap=False)
                c0 = L.p(uu, -.49, 1.14 + .44 * (k % 2) + .78 * (k // 7)); uv, zv = L.u * r, np.array([0, 0, r]); an = np.arange(24) * PI2 / 24; b.raw([c0 + math.cos(q) * uv + math.sin(q) * zv for q in an], [list(range(24))], M.pbr("DialFace", rough=.4, image="dial.png"), [[(.5 + .5 * math.cos(q), .5 + .5 * math.sin(q)) for q in an]])
        L.box(dc, -.30, 1.30, 1.10, .08, 2.50, dk, .03); L.quad(dc, -.24, 1.62, .74, 1.45, M.pbr("DoorGlass", "#5b3a1c", .1, emit="#ffa850", power=.7, coat=1.)); L.box(dc, -.24, 1.62, .05, .06, 1.45, dk, .01); L.box(dc, -.24, 1.72, .74, .06, .05, dk, .01); b.lathe([(.001, -.03), (.035, 0), (.001, .03)], gd, L.p(dc + .42, -.2, 1.12), 12)
        for zz in (2.86,): L.box(cu, .10, zz, w, .50, .10, dk, .03)
        c0 = L.p(w - .10, .75, 3.0)                                         # projecting double-sided clock
        b.cyl(L.p(w - .10, 0, 3.62), L.p(w - .10, .78, 3.62), .025, M.pbr("Iron", "#1d1d20", .5, 1.)); b.lathe([(.40, -.09), (.44, -.07), (.44, .07), (.40, .09)], gd, c0, 32, (math.pi / 2, 0, L.yaw + math.pi / 2)); zs = 3.24
        for s in (-1, 1): c1 = c0 + L.u * s * .10; nn, zz = L.n * .40 * s, np.array([0, 0, .40]); an = np.arange(32) * PI2 / 32; b.raw([c1 + math.cos(q) * nn + math.sin(q) * zz for q in an], [list(range(32))], M.pbr("DialFace", rough=.4, image="dial.png"), [[(.5 + .5 * math.cos(q), .5 + .5 * math.sin(q)) for q in an]])
    sm = M.pbr(f"Sign{sign}", rough=.45, image=f"sign_{sign}.png", coat=.3); sw = min(w - .5, 4.6); L.box(cu, .24, zs, sw + .12, .10, .78 if hero else .70, M.gold() if hero else tr, .02); L.quad(cu, .30, zs, sw, .66 if hero else .60, sm)
    # upper floors
    bays = max(2, int(w / 1.9)); st = int(rng.integers(3))
    for fl in range(floors):
        z = g0 + fl * fh + 1.55; bal = rng.random() < .55
        for k in range(bays):
            uu = (k + .5) * w / bays; window(L, uu, z, .95, 1.45, rng, tr, st, rng.random() < .28)
            if detail and rng.random() < .22: L.box(uu, .30, z - 1.12, .72, .34, .42, M.pbr("ACUnit", "#dfe1dd", .5), .03); L.b.lathe([(.15, 0), (.15, .02)], M.pbr("BlackTrim", "#101114", .5), L.p(uu - .1, .47, z - 1.12), 16, (math.pi / 2, 0, L.yaw + math.pi))
        if bal and detail: k = int(rng.integers(bays)); balcony(L, (k + .5) * w / bays, z - 1.05, min(2.3, w / bays * 1.1), M.pbr("Iron", "#1d1d20", .5, 1.), tr, rng)
    if detail: b.cyl(L.p(w - .45, .08, .2), L.p(w - .45, .08, H), .05, M.pbr("Pipe", "#8a8f94", .6), 10)
    bk = M.pbr("Tank", "#15171a", .55); c = L.p(w * .3, -2.4, H + .1); b.lathe([(.62, .4), (.66, .5), (.66, .8), (.63, .84), (.66, .9), (.66, 1.25), (.62, 1.3), (.60, 1.5), (.25, 1.68), (.25, 1.78), (.001, 1.8)], bk, c, 22); L.box(w * .3, -2.4, H + .3, 1.4, 1.4, .30, tr, .02); L.box(w * .74, -3.2, H + 1.2, 2.3, 2.4, 2.4, wl, .03)
    return b.build(name, coll)


def tower(coll, org):
    """Clock tower (ghanta ghar) landmark. Returns the hands so time can stop on it."""
    b = Builder(); st, tr = M.pbr("TowerBrick", "#c8643f", .85, tex="brick", scale=.45, nrm=.8, uv=True), M.pbr("Trim", "#f3ead8", .7, tex="plaster", scale=.5, nrm=.3, uv=True); x, y, _ = org; B = lambda c, s, m, bv=.04: b.box((x + c[0], y + c[1], c[2]), s, m, bv)
    B((0, 0, .5), (6.4, 6.4, 1.0), tr); B((0, 0, 5.5), (4.6, 4.6, 9), st)
    for z, s in ((1.2, 5.2), (5.2, 4.95), (9.9, 5.1), (14.2, 5.4)): B((0, 0, z), (s, s, .34), tr, .08)
    B((0, 0, 12.0), (4.2, 4.2, 4.0), st)
    for i in (-1, 1):
        for j in (-1, 1): B((i * 2.15, j * 2.15, 7.3), (.6, .6, 13.6), tr, .06); b.lathe([(.35, 0), (.40, .3), (.12, .9), (.05, 1.3), (.001, 1.5)], M.gold(), (x + i * 2.3, y + j * 2.3, 14.4), 14)
    dome = M.pbr("Dome", "#2e8f86", .35, coat=.4); b.lathe([(2.5, 14.4), (2.3, 14.9), (2.25, 15.5), (2.45, 16.1), (2.3, 17.0), (1.7, 17.9), (.8, 18.6), (.25, 19.0), (.12, 19.6), (.001, 20.6)], dome, (x, y, 0), 40); b.lathe([(.001, 20.4), (.18, 20.55), (.001, 20.7)], M.gold(), (x, y, 0), 14)
    face = M.pbr("TowerDial", rough=.4, image="dial.png", emit="#ffd890", power=.35); d = 2.14
    for a in (0, 1, 3):
        n = np.array([math.sin(a * math.pi / 2), -math.cos(a * math.pi / 2), 0]); u = np.array([-n[1], n[0], 0]); c = np.array([x, y, 12.0]) + n * d; r = 1.5; b.lathe([(r, 0), (r + .22, .02), (r + .22, .14), (r, .20)], M.gold(), c, 48, (math.pi / 2, 0, a * math.pi / 2), cap=False)
        seg = 48; ang = np.arange(seg) * 2 * np.pi / seg; v = [c + n * .06 + r * (math.cos(t) * u + math.sin(t) * np.array([0, 0, 1])) for t in ang]; b.raw(v, [list(range(seg))], face, [[(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in ang]])
    for z in (3.4, 7.5):
        for k in range(9): a = math.pi * k / 8; b.box((x - math.cos(a) * .7, y - 2.36, z + math.sin(a) * .6), (.24, .16, .2), tr, .03)
        b.box((x, y - 2.31, z - .7), (1.2, .06, 1.5), M.pbr("WindowGlass", "#1b2a36", .05, coat=1., spec=.8), 0)
    b.build("ClockTower", coll); hands = []; ink = M.pbr("Ink", "#1b120c", .4)
    for nm, L, w in (("Hour", .85, .13), ("Minute", 1.25, .08)):
        h = Builder(); h.box((0, 0, L / 2 - .1), (w, .03, L), ink, .012); o = h.build("Tower" + nm, coll); o.location = (x, y - d - (.10 if nm == "Hour" else .14), 12.0); hands.append(o)
    return hands


def ground(coll):
    b = Builder(); asp = M.pbr("Asphalt", "#53555c", .80, tex="asphalt", scale=.22, nrm=.7, uv=True); pav = M.pbr("Pavers", "#c9a98a", .8, tex="pavers", scale=.42, nrm=.9, uv=True); cur = [M.pbr("CurbY", "#f0c02f", .7), M.pbr("CurbK", "#23242a", .7)]; wht = M.pbr("RoadPaint", "#efece2", .7, tex="asphalt", scale=.3, nrm=.4, uv=True)
    b.raw([(-60, -45, 0), (60, -45, 0), (60, 100, 0), (-60, 100, 0)], [[0, 1, 2, 3]], asp)
    b.box((5.6, 6, .07), (3.0, 88, .16), pav, .0); b.box((-5.6, 6, .07), (3.0, 88, .16), pav, .0); b.box((-13.1, 2, .07), (12.0, 17.4, .16), pav, 0)
    for s in (-1, 1):
        for k in range(110): y = -38 + .8 * k; b.box((s * 4.06, y, .09), (.16, .79, .20), cur[k % 2], .015)
    for k in range(9): b.box((-3.6 + .9 * k, .2, .006), (.48, 3.0, .012), wht, 0)
    for k in range(30):
        y = -36 + 3 * k
        if abs(y - .2) > 2.4: b.box((0, y, .005), (.14, 1.5, .010), wht, 0)
    for s, y in ((1, 2.6), (-1, -2.2)): b.box((s * 2, y, .005), (3.7, .28, .010), wht, 0)
    ir = M.pbr("Iron", "#1d1d20", .5, 1.)
    for x, y in ((1.5, 7), (-2.2, -8), (2.4, 24)): b.lathe([(.36, .004), (.36, .012), (.33, .014), (.001, .012)], ir, (x, y, 0), 28)
    return b.build("Ground", coll)


def lamp_post(b, x, y, s):
    ir = M.pbr("Iron", "#1d1d20", .5, 1.); b.lathe([(.16, .15), (.16, .35), (.09, .5), (.055, .7), (.045, 3.9)], ir, (x, y, 0), 14); b.tube([(x, y, 3.8), (x, y, 4.25), (x - s * .25, y, 4.5), (x - s * .7, y, 4.5)], .032, ir, 8); lx = x - s * .7
    b.lathe([(.03, 4.52), (.10, 4.44), (.24, 4.34), (.25, 4.30)], ir, (lx, y, 0), 18, cap=False); b.lathe([(.001, 4.10), (.12, 4.14), (.18, 4.24), (.17, 4.31)], M.pbr("LampGlobe", "#fff1d0", .3, emit="#ffc870", power=7), (lx, y, 0), 18, cap=False); b.lathe([(.10, 1.1), (.16, 1.14), (.16, 1.2), (.10, 1.24)], M.gold(), (x, y, 0), 12)


def props(coll):
    b = Builder(); ir = M.pbr("Iron", "#1d1d20", .5, 1.); wd = M.pbr("BenchWood", "#a5673a", .55, tex="wood", scale=1.2)
    for y in range(-30, 46, 9): lamp_post(b, 4.7, y + 6.6, 1); lamp_post(b, -4.7, y - 1.2, -1)
    pw = M.pbr("Pole", "#7a6048", .9); wires = M.pbr("Wire", "#0e0e10", .6)                         # utility poles + sagging cables
    ys = [-30, -13, 13, 30, 47]
    for y in ys: b.cyl((-6.75, y, 0), (-6.75, y, 7.6), .10, pw, 10, .075); b.box((-6.75, y, 7.1), (1.5, .09, .1), pw, .01); [b.lathe([(.04, 7.15), (.05, 7.22), (.02, 7.32)], M.pbr("Ceramic", "#d9d3c2", .3), (-6.75 + dx, y, 0), 8) for dx in (-.65, 0, .65)]
    t = np.linspace(0, 1, 14)
    for a, c in zip(ys, ys[1:]):
        for dx in (-.65, 0, .65): b.tube(np.stack([-6.75 + dx + 0 * t, a + (c - a) * t, 7.3 - 2.4 * (.9 + .2 * dx) * t * (1 - t)], 1), .012, wires, 5)
    cols = [M.pbr(f"Bunt{i}", c, .7) for i, c in enumerate(("#ff4f3a", "#ffc02b", "#28a08a", "#f7efe0", "#e0498d", "#2f74c9"))]    # festival bunting
    for q, (y, z) in enumerate(((9, 7.2), (15, 7.8), (21, 7.4), (28, 8.), (-12, 7.4))):
        pts = np.stack([-7 + 14 * t, y + 1.5 * t, z - 5.0 * t * (1 - t)], 1); b.tube(pts, .010, wires, 4)
        for k in range(38):
            u = (k + .5) / 38; p = np.array([-7 + 14 * u, y + 1.5 * u, z - 5.0 * u * (1 - u)]); b.raw([p - [.13, 0, 0], p + [.13, 0, 0], p + [0, .04, -.34]], [[0, 1, 2]], cols[(k + q) % 6])
    for x, y, a in ((-8.2, 6.6, 0), (-8.2, -2.4, 0), (5.9, 12, 1), (5.9, -9, 1), (-15.6, 2, 1)):                    # benches
        R = a * math.pi / 2; c, s_ = math.cos(R), math.sin(R); P = lambda u, v, z: (x + c * u - s_ * v, y + s_ * u + c * v, z)
        for k in range(4): b.box(P(0, -.18 + .13 * k, .60), (1.6, .10, .04), wd, .012, (0, 0, R))
        for k in range(3): b.box(P(0, .30, .78 + .14 * k), (1.6, .04, .10), wd, .012, (0, 0, R))
        for u in (-.65, .65): b.box(P(u, .02, .37), (.06, .5, .44), ir, .015, (0, 0, R)); b.box(P(u, .32, .85), (.05, .05, .6), ir, .01, (0, 0, R))
    for x, y in ((5.0, 7.6), (-4.9, 11), (5.1, -14)): b.lathe([(.22, .15), (.27, .85), (.29, .88), (.29, .95), (.18, 1.08), (.001, 1.12)], M.pbr("Bin", "#2d6e4e", .5), (x, y, 0), 18)
    # flower-seller's cart
    x, y = 6.1, 9.2; b.box((x, y, .95), (.95, 1.9, .10), wd, .02); [b.lathe([(.27, -.03), (.30, -.03), (.30, .03), (.27, .03)], ir, (x + sx * .5, y + sy * .6, .45), 24, (0, math.pi / 2, 0)) for sx in (-1, 1) for sy in (-1, 1)]; [b.cyl((x + sx * .42, y + sy * .88, 1), (x + sx * .42, y + sy * .88, 2.3), .025, wd) for sx in (-1, 1) for sy in (-1, 1)]
    for k in range(6): b.box((x, y - .9 + .36 * k, 2.36), (1.3, .36, .04), cols[(0, 3)[k % 2]], 0)
    fc = [M.pbr(f"Fl{i}", c, .7) for i, c in enumerate(("#ff8a00", "#ffd000", "#e8265a", "#ffffff", "#c13fb0"))]; rng = np.random.default_rng(3)
    for k in range(180): b.lathe([(.015, -.03), (.05, 0), (.03, .03), (.001, .035)], fc[int((k // 36))], (x + rng.uniform(-.40, .40), y - .74 + .36 * (k // 36) + rng.uniform(-.15, .15), 1.03 + rng.uniform(0, .16)), 7)
    return b.build("StreetProps", coll)


FOUNTAIN = (-12.0, 2.0)


def fountain(coll):
    b = Builder(); st = M.pbr("FountainStone", "#e7dcc6", .6, tex="plaster", scale=.6, nrm=.5); x, y = FOUNTAIN; b.lathe([(2.35, .1), (2.35, .25), (2.2, .32), (2.2, .62), (2.38, .70), (2.38, .80), (2.0, .80), (2.0, .3), (.001, .3)], st, (x, y, 0), 56, cap=False)
    b.lathe([(.5, .3), (.42, .5), (.22, .8), (.20, 1.25), (.45, 1.45), (1.0, 1.62), (1.08, 1.72), (.95, 1.70), (.3, 1.58), (.16, 1.9), (.14, 2.2), (.4, 2.38), (.44, 2.45), (.36, 2.44), (.08, 2.40), (.06, 2.6), (.001, 2.62)], st, (x, y, 0), 40, cap=False); b.build("Fountain", coll)
    w = Builder(); wm = M.pbr("PoolWater", "#2a7f8c", .04, coat=1., tex="leafy", scale=.8, nrm=.5); w.lathe([(2.02, .66), (.001, .66)], wm, (x, y, 0), 48, cap=False); w.lathe([(1.0, 1.69), (.001, 1.69)], wm, (x, y, 0), 32, cap=False); return w.build("Pool", coll)


def greenery(coll, quality=1.):
    """Lawns (noise-displaced terrain), trees, bushes, grass and flowers, all instanced."""
    rng = np.random.default_rng(11); beds = [(-14.5, 7.7, 7.6, 3.6), (-14.5, -3.9, 7.6, 3.2)]; gm = M.pbr("Soil", "#4f6f2c", .95, tex="leafy", scale=.6, nrm=1.)
    b = Builder(); st = M.pbr("FountainStone", "#e7dcc6", .6, tex="plaster", scale=.6, nrm=.5); G, GR, GS, GI = [], [], [], []
    hz = lambda x, y: .16 * S.noise(np.stack([x, y, 0 * x], -1).astype(np.float32), .55, 3, 8)
    for cx, cy, w, h in beds:
        nx, ny = int(w / .16), int(h / .16); X, Y = np.meshgrid(np.linspace(cx - w / 2, cx + w / 2, nx), np.linspace(cy - h / 2, cy + h / 2, ny), indexing="ij"); Z = .33 + hz(X, Y); v = np.stack([X, Y, Z], -1).reshape(-1, 3); q = np.arange(nx * ny).reshape(nx, ny); a, c, d, e = (k.ravel() for k in (q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:])); from_arrays("Lawn", v, np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, e], 1)]), [gm], None, coll)
        for sx, sy, lx, ly in ((0, 1, w + .3, .2), (0, -1, w + .3, .2), (1, 0, .2, h), (-1, 0, .2, h)): b.box((cx + sx * w / 2, cy + sy * h / 2, .26), (lx, ly, .40), st, .03)
        n = int(1500 * quality); x = rng.uniform(cx - w / 2 + .12, cx + w / 2 - .12, n); y = rng.uniform(cy - h / 2 + .12, cy + h / 2 - .12, n); G.append(np.stack([x, y, .33 + hz(x, y)], 1)); GR.append(rng.uniform(0, 6.28, n)); GS.append(rng.uniform(.7, 1.5, n)); fl = S.noise(np.stack([x, y, 0 * x], -1).astype(np.float32), .9, 2, 9) > .25; GI.append(np.where(fl & (rng.random(n) < .5), rng.integers(3, 6, n), rng.integers(0, 3, n)))
    pit = [(5.2, y) for y in (-18, -6.5, 15.5, 24, 34)] + [(-5.2, y) for y in (-24, -15, 17, 26, 36)]
    for x, y in pit: b.box((x, y, .20), (1.15, 1.15, .22), st, .03); b.box((x, y, .24), (.95, .95, .20), gm, 0); n = 26; G.append(np.stack([x + rng.uniform(-.42, .42, n), y + rng.uniform(-.42, .42, n), .33 + 0 * rng.random(n)], 1)); GR.append(rng.uniform(0, 6.28, n)); GS.append(rng.uniform(.8, 1.4, n)); GI.append(rng.integers(0, 6, n))
    b.build("Planters", coll); Tf = [F.tuft(f"Grass{k}", coll, k) for k in range(3)] + [F.tuft(f"Flower{k}", coll, k + 9, 10, .17, c) for k, c in enumerate(("#ff5d8f", "#ffd23b", "#f7f3ff"))]
    F.scatter("Grass", coll, [[t] for t in Tf], np.concatenate(G), np.concatenate(GR), np.concatenate(GS), np.concatenate(GI), .10, .5)
    near = [F.tree("TreeA", coll, 1, int(5200 * quality), .17, "#ff4a17"), F.tree("TreeB", coll, 2, int(5200 * quality), .16), F.tree("TreeC", coll, 3, int(4600 * quality), .17, "#ffb21f", 4.6, 2.0)]; far = [F.tree(f"Tree{c}_LOD1", coll, k + 1, 1100, .36, f) for k, (c, f) in enumerate((("A", "#ff4a17"), ("B", None), ("C", "#ffb21f")))]
    for o, _ in near: F.flutter(o, .16)
    P = [(-16.6, 8, .4, 0), (-13.2, 7.9, .4, 1), (-16.8, -4, .4, 2), (-13.0, -4.1, .4, 0)] + [(x, y, .25, k % 3) for k, (x, y) in enumerate(pit)]; pos = np.array([p[:3] for p in P]); dist = np.abs(pos[:, 1]); lod = np.where(dist > 22, 3, 0)
    F.scatter("Trees", coll, [list(t) for t in near + far], pos, rng.uniform(0, 6.28, len(P)), np.where(np.arange(len(P)) < 4, 1.0, .82) * rng.uniform(.92, 1.1, len(P)), np.array([p[3] for p in P]) + lod, .018, .1)
    B = [F.bush(f"Bush{k}", coll, k, c) for k, c in enumerate((None, "#ff5fa2", "#ffe04f"))]; bp = [(x, y, .32) for x in np.arange(-18, -11, .95) for y in (9.1, -5.1)] + [tuple(p) for p in POTS]; n = len(bp); np_ = len(POTS); sc = rng.uniform(.8, 1.15, n)
    if np_: sc[-np_:] *= .45
    F.scatter("Bushes", coll, [[x] for x in B], np.array(bp), rng.uniform(0, 6.28, n), sc, rng.integers(0, 3, n), .05, .3)


def sky(scene, sun_e=5.2, strength=1.45):
    """Procedural golden-hour sky dome with multi-scale noise clouds + sun lamp."""
    w = bpy.data.worlds.new("Sky"); scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    g = M.Graph(w.node_tree); g.n.clear(); out = g.add("ShaderNodeOutputWorld"); v = g.add("ShaderNodeTexCoord").outputs["Generated"]; s = g.add("ShaderNodeSeparateXYZ", ins={0: v}); z = s.outputs[2]
    base = g.ramp(g.math("MULTIPLY_ADD", z, .5, .5), [(.0, (.20, .17, .17, 1)), (.495, (.55, .40, .30, 1)), (.51, (1.0, .66, .38, 1)), (.58, (.70, .62, .60, 1)), (.72, (.22, .40, .70, 1)), (1., (.07, .19, .48, 1))])
    dt = g.add("ShaderNodeVectorMath", operation="DOT_PRODUCT", ins={0: v, 1: tuple(SUN)}).outputs["Value"]; glow = g.math("POWER", g.math("MAXIMUM", dt, 0.), 7.); col = g.mix(g.math("MULTIPLY", glow, .8, clamp=True), base, (1.6, .95, .48, 1))
    pz = g.math("ADD", g.math("MAXIMUM", z, 0.), .16); uv = g.add("ShaderNodeCombineXYZ", ins={0: g.math("DIVIDE", s.outputs[0], pz), 1: g.math("DIVIDE", s.outputs[1], pz), 2: .3}); n = g.add("ShaderNodeTexNoise", ins={"Vector": uv.outputs[0], "Scale": .85, "Detail": 7., "Roughness": .56, "Distortion": .35}).outputs[0]
    cl = g.math("MULTIPLY", g.ramp(n, [(.50, (0, 0, 0, 1)), (.68, (1, 1, 1, 1))]), g.math("MULTIPLY", z, 9., clamp=True)); cc = g.mix(g.math("POWER", g.math("MAXIMUM", dt, 0.), 2.), (.62, .58, .66, 1), (1.9, 1.35, .88, 1)); col = g.mix(g.math("MULTIPLY", cl, .85), col, cc)
    bg = g.add("ShaderNodeBackground", name="BG", ins={0: col, 1: strength}); g.l.new(bg.outputs[0], out.inputs[0])
    try: w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512
    except Exception: pass
    l = bpy.data.lights.new("Sun", "SUN"); l.energy = sun_e; l.color = (1., .74, .46); l.angle = .018; o = bpy.data.objects.new("Sun", l); scene.collection.objects.link(o); o.rotation_euler = SUN.to_track_quat("Z", "Y").to_euler(); return o


def build(coll=None, quality=1.):
    coll = coll or bpy.context.scene.collection; POTS.clear(); T.build_all(); ground(coll); rng = np.random.default_rng(5)
    def row(x, n, spans, seed):
        for k, (y0, w, fl, c, sg, hero) in enumerate(spans):
            u = (0, -1, 0) if n[0] < 0 else (0, 1, 0); org = (x, y0 + w if n[0] < 0 else y0, .15); building(coll, f"Bldg_{seed}_{k}", org, u, n, w, fl, PAL[c], sg, seed * 20 + k, hero, abs(y0) < 32)
    row(7.1, (-1, 0, 0), [(-34, 7, 2, 2, 5, 0), (-27, 6, 3, 0, 2, 0), (-21, 7, 2, 4, 4, 0), (-14, 6, 3, 6, 7, 0), (-8, 5.6, 2, 1, 3, 0), (-2.4, 5.8, 2, 3, 0, 1), (3.4, 6, 3, 5, 6, 0), (9.4, 6.4, 2, 0, 1, 0), (15.8, 7, 3, 7, 4, 0), (22.8, 6, 2, 4, 5, 0), (28.8, 7, 3, 1, 2, 0), (35.8, 8, 2, 6, 7, 0), (43.8, 7, 3, 2, 3, 0)], 1)
    row(-7.1, (1, 0, 0), [(-36, 8, 2, 6, 1, 0), (-28, 7, 3, 5, 6, 0), (-21, 7, 2, 1, 2, 0), (-14, 7.4, 2, 7, 3, 0), (10.8, 6.6, 2, 6, 5, 0), (17.4, 6, 3, 2, 1, 0), (23.4, 7, 2, 4, 7, 0), (30.4, 6, 3, 3, 4, 0), (36.4, 7, 2, 0, 6, 0), (43.4, 7, 3, 5, 2, 0)], 2)
    row(-19.2, (1, 0, 0), [(-6.6, 8.6, 2, 3, 4, 0), (2, 8.8, 2, 4, 6, 0)], 3)
    for k, (x, w, fl, c) in enumerate(((-30, 9, 3, 5), (-21, 8, 2, 1), (-13, 7, 3, 3), (6, 7, 3, 6), (13, 8, 2, 2), (21, 9, 3, 4))): building(coll, f"Bldg_end_{k}", (x, 74, 0), (1, 0, 0), (0, -1, 0), w, fl, PAL[c], k, 90 + k, False, False)
    b = Builder(); tr = M.pbr("Trim", "#f3ead8", .7, tex="plaster", scale=.5, nrm=.3, uv=True)                  # side walls facing the plaza
    for L in (Local(b, (-15.1, 10.8, .15), (1, 0, 0), (0, -1, 0)), Local(b, (-7.1, -6.6, .15), (-1, 0, 0), (0, 1, 0))):
        for z in (5.05, 8.1):
            for u in (1.3, 4., 6.7): window(L, u, z, .95, 1.45, rng, tr, 1, u == 4.)
        L.quad(4., .02, 2.0, 6.2, 1.36, M.pbr("Mural", rough=.8, image="sign_0.png")); L.box(4., .01, 2.0, 6.4, .03, 1.5, M.gold(), .01)
        for z in (3.5, 6.55): L.box(4., .04, z, 8., .12, .12, tr, .02)
    b.build("PlazaWalls", coll); hands = tower(coll, (0, 60, 0)); props(coll); fountain(coll); greenery(coll, quality); return dict(tower_hands=hands)
