"""Stylised vehicles. All face -Y with wheels on z=0."""
import math
import numpy as np
import bpy
from . import sdf as S, materials as M
from .meshkit import Builder, from_arrays


def paint(name, color, c2=None):
    """Car paint: R channel = signed distance to windows, G = panel gaps, B = second colour zone (crisp at any distance)."""
    if name in M._cache:
        try: M._cache[name].name; return M._cache[name]
        except ReferenceError: pass
    m, g, out = M.new(name); s = g.add("ShaderNodeSeparateColor", ins={0: g.add("ShaderNodeVertexColor", layer_name="Col").outputs[0]})
    st = lambda x, e: g.math("MULTIPLY_ADD", x, 1 / e, .5, clamp=True); win = st(s.outputs[0], .006); gap = st(s.outputs[1], .005); z2 = st(s.outputs[2], .006)
    c = g.mix(z2, M.rgb(color), M.rgb(c2 or color)); c = g.mix(gap, c, (.01, .01, .012, 1)); c = g.mix(win, c, (.012, .018, .024, 1))
    b = g.add("ShaderNodeBsdfPrincipled", ins={"Base Color": c, "Roughness": g.math("MULTIPLY_ADD", win, -.30, .34), "Coat Weight": .9, "Coat Roughness": .05, "Metallic": g.math("MULTIPLY", g.math("SUBTRACT", 1., win), .15)})
    g.l.new(b.outputs[0], out.inputs[0]); M._cache[name] = m; return m


def wheel(b, c, r, w):
    ty, rim = M.pbr("Tyre", "#17171a", .85), M.pbr("Rim", "#c9ced6", .25, 1.); R = (0, math.pi / 2, 0)
    b.lathe([(r * .62, -w / 2), (r * .93, -w / 2), (r, -w * .32), (r, w * .32), (r * .93, w / 2), (r * .62, w / 2)], ty, c, 28, R)
    b.lathe([(r * .64, -w * .42), (r * .60, -w * .2), (r * .2, -w * .30), (.001, -w * .34)], rim, c, 28, R, cap=False); b.lathe([(r * .64, w * .42), (r * .60, w * .2), (r * .2, w * .30), (.001, w * .34)], rim, c, 28, R, cap=False)
    for k in range(5):
        a = k * 2 * math.pi / 5
        for s in (-1, 1): b.box((c[0] + s * w * .34, c[1] + r * .38 * math.cos(a), c[2] + r * .38 * math.sin(a)), (.02, r * .5, r * .16), rim, .008, (a, 0, 0))


def _box2(u, v, cu, cv, hu, hv, r):
    a = np.abs(u - cu) - hu + r; b = np.abs(v - cv) - hv + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


_parts = {}
def car(name, color, coll, kind="hatch"):
    key = ("car", color)
    if key not in _parts or not _valid(_parts[key]):
        def fn(q):
            y = q.copy(); y[..., 0] *= 1 + .10 * np.abs(q[..., 1] / 1.9) ** 3; d = S.box(y, (0, 0, .60), (.80, 1.86, .30), .20); d = S.smin(d, S.box(y, (0, -.1, .52), (.82, 1.80, .20), .12), .06)
            t = q.copy(); k = np.clip((q[..., 2] - .8) / .65, 0, 1.2); t[..., 0] = q[..., 0] * (1 + .20 * k); t[..., 1] = (q[..., 1] - .28) * (1 + .30 * k); d = S.smin(d, S.box(t, (0, 0, 1.02), (.76, 1.32, .47), .22), .10)
            for yy in (-1.18, 1.18): d = S.sub(d, S.cyl(q, (0, yy, .32), 0, .375, 1.2), .03)
            return S.smax(d, .20 - q[..., 2], .05)
        v, f = S.mesh(fn, (-1, -2.05, .1), (1, 2.05, 1.62), .026); x, y, z = v.T; k = np.clip((z - .8) / .65, 0, 1.2); yt = (y - .28) * (1 + .30 * k); xt = x * (1 + .2 * k)
        side = np.abs(xt) > .60; sw = -np.minimum(_box2(yt, z, -.50, 1.16, .56, .17, .09), _box2(yt, z, .62, 1.16, .46, .17, .09)); fr = -_box2(xt, z, 0, 1.15, .62, .20, .10); win = np.where(side, sw, np.where(np.abs(yt) > .95, fr, -.05))
        win = np.where(z < .9, -.05, win); gap = np.where((np.abs(x) > .6) & (z > .28) & (z < 1.0), .004 - np.minimum(np.abs(y - .34), np.minimum(np.abs(y + .86 + .0 * z), np.abs(y - 1.0))), -.05); gap = np.maximum(gap, np.where((z < .42), .43 - z - .01 - .0, -.05)); col = np.stack([win, gap, -.05 + 0 * x], 1)
        body = from_arrays("CarBody", v, f, [paint("Paint" + color, color)], col, coll, link=False); b = Builder(); hl = M.pbr("Headlamp", "#fff6df", .1, emit="#fff0cc", power=2.5, coat=1.); tl = M.pbr("Taillamp", "#b3101a", .15, emit="#ff2010", power=1.5, coat=1.); bl = M.pbr("BlackTrim", "#101114", .5); cr = M.pbr("Chrome", "#e6e9ee", .12, 1.)
        for s in (-1, 1):
            b.lathe([(.13, 0), (.12, .05), (.07, .085), (.001, .095)], hl, (s * .54, -1.80, .70), 20, (math.pi / 2 + .12, 0, s * -.30)); b.lathe([(.15, .0), (.15, .03), (.125, .04)], cr, (s * .54, -1.79, .70), 20, (math.pi / 2 + .12, 0, s * -.30), cap=False)
            b.box((s * .60, 1.82, .74), (.22, .07, .13), tl, .03); b.box((s * .92, -.72, 1.02), (.18, .10, .13), M.pbr("Paint" + color, color) if False else bl, .04); b.box((s * .845, .1, .80), (.03, .17, .03), cr, .012)
            for yy in (-1.18, 1.18): wheel(b, (s * .70, yy, .32), .32, .22)
        b.box((0, -1.87, .50), (.95, .06, .15), bl, .03); b.box((0, -1.90, .37), (.46, .03, .11), M.pbr("Plate", "#f4f4ee", .5), .01); b.box((0, 1.87, .55), (.46, .03, .11), M.pbr("Plate", "#f4f4ee", .5), .01)
        for k in range(3): b.box((0, -1.905, .455 + .045 * k), (.80, .02, .012), cr, .004)
        _parts[key] = (body, b.build("CarParts", link=False))
    return _inst(name, _parts[key], coll)


def _valid(t):
    try: t[0].name; return True
    except ReferenceError: return False


def _inst(name, parts, coll):
    """Linked duplicate: shares mesh data (true instancing in Cycles)."""
    e = bpy.data.objects.new(name, None); coll.objects.link(e)
    for k, p in enumerate(parts): o = bpy.data.objects.new(f"{name}_{k}", p.data); coll.objects.link(o); o.parent = e
    return e


def auto(name, coll):
    if "auto" not in _parts or not _valid(_parts["auto"]):
        def fn(q):
            w = q.copy(); w[..., 0] *= 1 + .28 * np.clip((-.15 - q[..., 1]) / 1.0, 0, 1.2); d = S.box(w, (0, .1, .92), (.64, 1.22, .74), .20); d = S.smax(d, -(q[..., 1] * .9 + (q[..., 2] - .95) * -.32 + 1.10), .06)
            d = S.sub(d, S.box(q, (0, .12, 1.10), (.555, 1.02, .52), .1), .02); d = S.sub(d, S.box(q, (0, -.22, 1.16), (1, .36, .36), .10), .03); d = S.sub(d, S.box(q, (0, .62, 1.24), (1, .33, .26), .10), .03)
            t = q.copy(); d = S.sub(d, S.box(q, (0, -1.1, 1.26), (.42, .4, .24), .08), .02); d = S.sub(d, S.cyl(q, (0, .82, .24), 0, .29, 2), .02); return S.sub(d, S.cyl(q, (0, -.98, .22), 0, .28, .22), .02)
        v, f = S.mesh(fn, (-.75, -1.45, .1), (.75, 1.45, 1.75), .021); z = v[:, 2]; col = np.stack([-.05 + 0 * z, .008 - np.abs(z - .93), .93 - z], 1); body = from_arrays("AutoBody", v, f, [paint("AutoPaint", "#ffc21a", "#1f8a45")], col, coll, link=False)
        b = Builder(); sm = M.pbr("SeatVinyl", "#3a2320", .5); cr = M.pbr("Chrome", "#e6e9ee", .12, 1.); hl = M.pbr("Headlamp", "#fff6df", .1, emit="#fff0cc", power=2.5, coat=1.); bl = M.pbr("BlackTrim", "#101114", .5)
        b.box((0, .60, .58), (1.0, .48, .20), sm, .06); b.box((0, .88, .92), (1.0, .14, .6), sm, .06, (-.15, 0, 0)); b.box((0, -.25, .62), (.5, .36, .14), sm, .05); b.box((0, 0, .33), (1.05, 2.1, .05), bl, .01); b.cyl((0, -.98, .5), (0, -.72, 1.02), .025, bl); b.cyl((-.26, -.72, 1.02), (.26, -.72, 1.02), .02, bl)
        wheel(b, (0, -.98, .23), .23, .12); [wheel(b, (s * .55, .82, .23), .23, .13) for s in (-1, 1)]; b.lathe([(.11, 0), (.10, .05), (.001, .08)], hl, (0, -1.24, .82), 18, (math.pi / 2, 0, 0)); b.quad([(-.40, -1.17, 1.04), (.40, -1.17, 1.04), (.38, -1.06, 1.48), (-.38, -1.06, 1.48)], M.glass())
        for s in (-1, 1): b.cyl((s * .50, -1.02, 1.05), (s * .66, -1.10, 1.12), .012, cr); b.box((s * .68, -1.10, 1.16), (.10, .03, .13), cr, .02)
        _parts["auto"] = (body, b.build("AutoParts", link=False))
    return _inst(name, _parts["auto"], coll)


def truck(name, coll):
    """Decorated Indian goods truck."""
    b = Builder(); P = lambda n, c, r=.35: M.pbr("Truck" + n, c, r, coat=.7); org, blu, yel, red, grn, wht = P("O", "#e4581b"), P("B", "#1b57a6"), P("Y", "#f6b91d"), P("R", "#c01f2b"), P("G", "#1f7f4c"), P("W", "#f7f1e2"); bl = M.pbr("BlackTrim", "#101114", .5); cr = M.pbr("Chrome", "#e6e9ee", .12, 1.)
    gl = M.pbr("TruckGlass", "#0d1620", .04, coat=1.); hl = M.pbr("TruckLamp", "#fff6df", .1, emit="#ffe9b0", power=14, coat=1.)
    b.box((0, .85, 1.55), (2.30, 1.70, 1.80), org, .14); b.box((0, .85, 2.62), (2.34, 1.75, .42), blu, .10); b.box((0, .85, .72), (2.26, 1.66, .30), blu, .05)
    for s in (-1, 1): b.box((s * .54, -.01, 2.00), (.98, .06, .66), gl, .025); b.box((s * 1.16, .75, 2.02), (.05, .86, .58), gl, .02); b.box((s * 1.42, .02, 2.05), (.10, .16, .42), bl, .03); b.cyl((s * 1.15, .08, 2.25), (s * 1.42, .02, 2.22), .018, cr)
    b.box((0, -.02, 2.00), (.10, .07, .74), yel, .02); b.box((0, -.02, 1.63), (2.14, .07, .07), yel, .02); b.box((0, -.02, 2.37), (2.14, .07, .07), yel, .02)
    b.quad([(-.98, -.045, 2.46), (.98, -.045, 2.46), (.98, -.045, 2.78), (-.98, -.045, 2.78)], M.pbr("TruckSign", rough=.5, image="truck.png")); b.box((0, .0, 2.62), (2.08, .07, .40), red, .02)
    b.box((0, -.03, 1.22), (1.30, .10, .56), bl, .04)
    for k in range(6): b.box((0, -.095, 1.02 + .08 * k), (1.22, .03, .030), cr, .01)
    for k in range(9): b.lathe([(.055, 0), (.03, .03), (.001, .035)], (yel, red, grn)[k % 3], (-.96 + .24 * k, -.03, 1.56), 8, (math.pi / 2, 0, 0))
    for s in (-1, 1):
        b.lathe([(.20, 0), (.20, .06), (.165, .09)], cr, (s * .86, -.02, 1.12), 26, (math.pi / 2, 0, 0), cap=False); b.lathe([(.17, .04), (.13, .09), (.001, .12)], hl, (s * .86, -.02, 1.12), 26, (math.pi / 2, 0, 0)); b.box((s * .86, -.03, .84), (.26, .06, .10), P("Amb", "#ff8a12"), .02)
        for k in range(5): b.lathe([(.035, -.10), (.045, 0), (.01, .06)], bl, (s * (1.02 - .0 * k), -.06, 2.5 - .12 * k) if False else (s * 1.42, -.05, 1.78 - .05 * k), 8)
    for k in range(10): b.box((-1.08 + .24 * k, -.12, .60), (.24, .16, .26), (yel, bl)[k % 2], .0)
    b.box((0, -.12, .60), (2.5, .13, .22), bl, .03); b.box((0, -.21, .60), (.60, .02, .15), M.pbr("Plate", "#f4f4ee", .5), .01)
    mg = [M.pbr("Marigold", "#ff8a00", .8), M.pbr("Marigold2", "#ffc400", .8)]                    # flower garland across the bonnet
    for k in range(41): t = k / 40 * 2 - 1; b.lathe([(.02, -.045), (.055, -.02), (.055, .02), (.02, .045)], mg[k % 2], (t * 1.02, -.13, 1.56 - .30 * (1 - t * t)), 8)
    b.box((0, 4.1, .82), (2.3, 4.6, .22), bl, .03); b.box((0, 4.1, 1.75), (2.42, 4.6, 1.70), yel, .04)      # cargo body with painted panels
    for s in (-1, 1):
        for k in range(5): y = 2.35 + .88 * k; b.box((s * 1.22, y, 1.78), (.05, .70, 1.30), (org, blu, red, grn, blu)[k], .02); b.box((s * 1.25, y, 1.78), (.03, .44, .44), (wht, yel)[k % 2], .01, (math.pi / 4, 0, 0)); b.box((s * 1.25, y + .44, 1.75), (.07, .09, 1.76), red, .02)
        b.box((s * 1.23, 4.1, 2.64), (.08, 4.62, .12), red, .02)
        for y in (.85, 4.7, 5.7): wheel(b, (s * 1.02, y, .50), .50, .34)
    e = bpy.data.objects.new(name, None); coll.objects.link(e); o = b.build(name + "_mesh", coll); o.parent = e; return e
