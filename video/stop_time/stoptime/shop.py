"""Interior of the old watch shop. Player space: x -3..3, y -3 (door) .. 3 (counter wall)."""
import math
import numpy as np
import bpy
from . import materials as M, textures as T, sdf as S
from .meshkit import Builder

TABLE = (0., .75)


def clock(b, c, r, yaw, style, t, coll, rng):
    """Wall clock with its own time. c = centre, faces yaw direction (0 -> -Y)."""
    wd = [M.pbr("ClockWoodA", "#6b3a1e", .4, tex="wood", scale=2., coat=.4), M.pbr("ClockWoodB", "#3b2014", .4, tex="wood", scale=2., coat=.4), M.gold(), M.pbr("Copper", "#c9704a", .3, 1.)][style % 4]; n = np.array([math.sin(yaw), -math.cos(yaw), 0]); u = np.array([math.cos(yaw), math.sin(yaw), 0]); up = np.array([0, 0, 1.]); c = np.array(c, float); rot = (math.pi / 2, 0, yaw)
    if style % 3 == 2: b.box(c - up * r * .55, (r * 2.3, .09, r * 3.4), wd, .02, (0, 0, yaw)); b.box(c + up * r * 1.25, (r * 1.7, .10, r * .4), wd, .03, (0, 0, yaw)); b.lathe([(r * .30, 0), (r * .28, .02), (.001, .022)], M.gold(), c - up * r * 1.6 + n * .05, 20, rot)
    b.lathe([(r * 1.16, 0), (r * 1.20, .03), (r * 1.12, .065), (r * 1.0, .075), (r * .98, .045)], wd if style % 3 != 2 else M.gold(), c + n * 0, 36, rot, cap=False); a = np.arange(36) * 2 * np.pi / 36; b.raw([c + n * .048 + r * (math.cos(k) * u + math.sin(k) * up) for k in a], [list(range(36))], M.pbr("DialFace", rough=.4, image="dial.png"), [[(.5 + .5 * math.cos(k), .5 + .5 * math.sin(k)) for k in a]])
    ink = M.pbr("Ink", "#1b120c", .4)
    for L, w, h in ((.5, .05, t / 12), (.78, .032, t % 1)):
        ang = h * 2 * math.pi; d = math.sin(ang) * u + math.cos(ang) * up; s_ = np.cross(n, d); e = c + n * (.056 + .004 * (L > .6)); b.raw([e - s_ * r * w - d * r * .12, e + s_ * r * w - d * r * .12, e + s_ * r * w * .6 + d * r * L, e - s_ * r * w * .6 + d * r * L], [[0, 1, 2, 3]], ink)


def build(coll):
    T.build_all(); rng = np.random.default_rng(21); b = Builder(); fl = M.pbr("ShopFloor", "#7d4a28", .38, tex="wood", scale=.55, nrm=.5, uv=True, coat=.25); wl = M.pbr("ShopWall", "#2f5a5a", .85, tex="plaster", scale=.4, nrm=.6, uv=True); wd = M.pbr("ShopOak", "#6a3c20", .45, tex="wood", scale=.9, nrm=.5, uv=True, coat=.2); dk = M.pbr("ShopDark", "#3a2013", .45, tex="wood", scale=.9, nrm=.5, uv=True, coat=.2); gd = M.gold()
    b.box((0, 0, -.05), (6.4, 6.6, .1), fl, 0); b.box((0, 3.1, 1.6), (6.4, .2, 3.3), wl, 0); b.box((3.1, 0, 1.6), (.2, 6.6, 3.3), wl, 0); b.box((0, 0, 3.3), (6.4, 6.6, .1), dk, 0)
    # window wall (left) with a tall mullioned opening y -.9..1.7, z .9..2.7
    b.box((-3.1, -2.1, 1.6), (.2, 2.4, 3.3), wl, 0); b.box((-3.1, 2.4, 1.6), (.2, 1.4, 3.3), wl, 0); b.box((-3.1, .4, .45), (.2, 2.6, .9), wl, 0); b.box((-3.1, .4, 3.0), (.2, 2.6, .6), wl, 0)
    for y in (-.9, -.03, .83, 1.7): b.box((-3.05, y, 1.8), (.14, .09, 1.9), dk, .015)
    for z in (.9, 1.5, 2.1, 2.7): b.box((-3.05, .4, z), (.14, 2.7, .07), dk, .015)
    b.box((-2.92, .4, .86), (.36, 2.9, .06), wd, .015); b.box((0, -3.1, 1.6), (6.4, .2, 3.3), wl, 0); b.box((1.4, -2.97, 1.12), (1.15, .08, 2.25), wd, .03); b.box((1.4, -2.93, 1.55), (.75, .06, 1.1), M.pbr("DoorPane", "#2a1a0c", .1, emit="#ffc37a", power=2.2), 0)
    for k in range(5): b.box((0, -2.4 + 1.2 * k, 3.14), (6.2, .18, .24), dk, .03)
    for y, x0, x1 in ((2.98, -3, 3),): b.box((0, y, .55), (6.2, .06, 1.1), wd, .01); b.box((0, y - .03, 1.12), (6.2, .10, .07), dk, .015); [b.box((-2.8 + .7 * k, y - .04, .56), (.06, .05, 1.0), dk, .01) for k in range(9)]
    b.box((2.98, 0, .55), (.06, 6.2, 1.1), wd, .01); b.box((2.95, 0, 1.12), (.10, 6.2, .07), dk, .015)
    # back wall: tall shelf unit packed with curios, flanked by clocks
    for x in (-1.75, -.02, 1.75): b.box((x, 2.72, 1.35), (.08, .42, 2.7), dk, .015)
    for z in (.5, 1.0, 1.5, 2.0, 2.5): b.box((0, 2.72, z), (3.5, .42, .05), wd, .01)
    b.box((0, 2.72, 2.74), (3.8, .5, .12), dk, .03); bk = [M.pbr(f"Book{i}", c, .7) for i, c in enumerate(("#7b1f24", "#1f4a5c", "#8a6a2b", "#2f4f33", "#5a2f58", "#b98a4a"))]
    for z in (.525, 1.025, 1.525, 2.025):
        for s in (-1, 1):
            x = s * .88 - .76
            while x < s * .88 + .62:
                k = rng.random()
                if k < .42:
                    for _ in range(rng.integers(3, 6)):
                        w = rng.uniform(.03, .055); h = rng.uniform(.24, .36); b.box((x + w / 2, 2.70, z + h / 2), (w * .94, .24, h), bk[rng.integers(6)], .006); x += w
                    x += .04
                elif k < .78: r = rng.uniform(.10, .145); clock(b, (x + r * 1.2, 2.62, z + r * 1.24), r, 0, int(rng.integers(12)), rng.uniform(0, 12), coll, rng); x += r * 2.6
                else: r = rng.uniform(.05, .08); b.lathe([(r * .7, 0), (r, .03), (r * 1.2, r * 1.6), (r * .5, r * 3), (r * .7, r * 3.6)], [gd, M.pbr("Copper", "#c9704a", .3, 1.), M.pbr("Porcelain", "#dfe8ee", .15, coat=1.)][rng.integers(3)], (x + r * 1.3, 2.66, z), 22); x += r * 2.9
    for x, z, r, st in ((-2.42, 2.25, .30, 0), (-2.35, 1.50, .19, 2), (2.40, 2.30, .28, 5), (2.25, 1.55, .20, 3), (-2.62, 1.0, .0, 0)):
        if r: clock(b, (x, 2.98, z), r, 0, st, rng.uniform(0, 12), coll, rng)
    for y, z, r, st in ((2.2, 2.2, .26, 2), (1.5, 1.7, .20, 0), (.8, 2.35, .30, 3), (.15, 1.75, .19, 5), (-.6, 2.2, .27, 1), (-1.5, 1.8, .24, 6), (-2.2, 2.35, .20, 2), (1.45, 2.55, .15, 7)): clock(b, (2.98, y, z), r, math.pi * 1.5, st, rng.uniform(0, 12), coll, rng)
    # grandfather clocks
    for x, y, yw in ((-2.55, 2.55, 0.0), (2.62, 2.45, -.5)):
        c, s_ = math.cos(yw), math.sin(yw); P = lambda u, v, z: (x + c * u - s_ * v, y + s_ * u + c * v, z); B = lambda u, v, z, sz, m, bv=.02: b.box(P(u, v, z), sz, m, bv, (0, 0, yw))
        B(0, 0, .22, (.56, .40, .44), dk, .03); B(0, .12, 1.0, (.40, .10, 1.2), dk); [B(u, 0, 1.0, (.06, .34, 1.2), wd) for u in (-.19, .19)]; B(0, 0, 1.88, (.58, .40, .56), dk, .03); B(0, 0, 2.20, (.66, .46, .08), wd, .025); clock(b, P(0, -.20, 1.88), .20, yw, 2 + 1, 10.15, coll, rng); [b.cyl(P(u, 0, 1.55), P(u, 0, 1.0), .028, gd, 12) for u in (-.07, .07)]
    # display table with velvet cushion
    x, y = TABLE; b.lathe([(.34, 0), (.36, .04), (.12, .09), (.07, .18), (.09, .45), (.06, .62), (.10, .74), (.30, .78)], dk, (x, y, 0), 32); b.lathe([(.42, .78), (.44, .79), (.44, .82), (.42, .83)], wd, (x, y, 0), 48); vv, ff = S.mesh(lambda q: S.ellipsoid(q, (0, 0, 0), (.17, .17, .05)) * .6 + .4 * S.box(q, (0, 0, 0), (.15, .15, .035), .03) + .016 * np.exp(-((q[..., 0] ** 2 + q[..., 1] ** 2) / .003)) * (q[..., 2] > 0), (-.2, -.2, -.07), (.2, .2, .07), .006); b.raw(vv + [x, y, .868], ff.tolist(), M.pbr("Velvet", "#7a1230", .8, sheen=1.), smooth=True)
    for sx in (-1, 1):
        for sy in (-1, 1): b.lathe([(.001, -.012), (.012, 0), (.001, .012)], gd, (x + sx * .145, y + sy * .145, .868), 10)
    # counter, till, globe, stacked books, trunk, rug
    b.box((1.75, 1.2, .48), (.7, 1.9, .96), wd, .03); b.box((1.75, 1.2, .99), (.82, 2.05, .07), dk, .02); gl = M.pbr("Globe", "#3f7f8f", .35, tex="leafy", scale=4., coat=.6); a = np.linspace(-1.5, 1.5, 14); b.lathe([(.17 * math.cos(k) + .001, .17 * math.sin(k)) for k in a], gl, (1.75, 1.85, 1.33), 28, (.4, 0, 0)); b.lathe([(.12, 0), (.10, .03), (.02, .05), (.02, .16)], gd, (1.75, 1.85, 1.03), 20)
    for k in range(5): b.box((1.72 + .02 * k, .62, 1.05 + .05 * k), (.34 - .02 * k, .26, .048), bk[k], .008, (0, 0, .2 * math.sin(k * 5)))
    clock(b, (1.36, 1.25, 1.24), .16, math.pi * 1.5, 1, 10.15, coll, rng); b.box((1.45, 1.25, 1.04), (.16, .3, .05), dk, .01)
    b.box((-2.45, -1.7, .28), (.7, 1.1, .56), M.pbr("Trunk", "#5b3a22", .6, tex="wood", scale=1.4), .04); [b.box((-2.45, -1.7 + dy, .29), (.73, .06, .59), gd, .01) for dy in (-.4, .4)]
    for k in range(4): b.box((-2.45, -1.75 + .02 * k, .60 + .06 * k), (.42 - .03 * k, .32, .055), bk[(k + 2) % 6], .008, (0, 0, .3 * k))
    rg = [M.pbr("RugA", "#7b1c2c", .95, tex="knit", scale=4, sheen=.5), M.pbr("RugB", "#d6a24a", .95, tex="knit", scale=4, sheen=.5), M.pbr("RugC", "#1c3f55", .95, tex="knit", scale=4, sheen=.5)]
    for r, m, z in ((1.55, 0, .010), (1.42, 1, .013), (1.34, 2, .016), (.95, 1, .019), (.88, 0, .022)): b.lathe([(r, 0), (.001, 0)], rg[m], (0, .2, z), 64, cap=False)
    # hanging filament lamps
    lamps = [(-.9, -.4, 2.25), (.95, .2, 2.4), (0, 1.9, 2.5)]; shade = M.pbr("Shade", "#1f4d4a", .3, coat=.6)
    for x_, y_, z_ in lamps: b.cyl((x_, y_, z_ + .22), (x_, y_, 3.2), .008, dk, 6); b.lathe([(.04, .24), (.06, .17), (.21, .04), (.22, .02)], shade, (x_, y_, z_), 28, cap=False); b.lathe([(.001, -.07), (.045, -.03), (.05, .02), (.02, .09)], M.pbr("Bulb", "#fff0d0", .2, emit="#ffb458", power=22), (x_, y_, z_), 16, cap=False)
    b.build("ShopInterior", coll)
    for x_, y_, z_ in lamps: l = bpy.data.lights.new("Lamp", "POINT"); l.energy = 16; l.color = (1., .66, .34); l.shadow_soft_size = .06; o = bpy.data.objects.new("Lamp", l); coll.objects.link(o); o.location = (x_, y_, z_ - .12)
    for loc, d, e, c, sz in (((-1.2, -1.6, 2.9), (-.3, -.7, .9), 55, (1., .80, .58), 1.8), ((1.9, -1.9, 2.6), (.6, -.8, .7), 34, (.62, .76, 1.), 1.6), ((0., 1.7, 2.95), (0, -.35, 1), 30, (1., .74, .46), 1.6)):   # soft bounce fill
        l = bpy.data.lights.new("Fill", "AREA"); l.energy = e; l.color = c; l.size = sz; o = bpy.data.objects.new("Fill", l); coll.objects.link(o); o.location = loc; from mathutils import Vector; o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); o.visible_volume_scatter = False
    # brass pendulums (animated)
    pend = []
    for x, y, yw in ((-2.55, 2.50, 0.0), (2.60, 2.41, -.5)):
        p = Builder(); p.cyl((0, 0, 0), (0, 0, -.62), .006, gd, 8); p.lathe([(.001, -.012), (.075, -.006), (.075, .006), (.001, .012)], gd, (0, 0, -.66), 28, (math.pi / 2, 0, 0)); o = p.build("Pendulum", coll); o.location = (x, y, 1.62); o.rotation_euler = (0, 0, yw); pend.append(o)
    # real scattering volume -> sunlight shafts through the window
    v = Builder(); v.box((0, 0, 1.6), (6.0, 6.0, 3.25), volume(), 0); vo = v.build("ShopAir", coll); vo.visible_shadow = False
    s_ = bpy.data.lights.new("SunShaft", "SUN"); s_.energy = 9.; s_.color = (1., .72, .40); s_.angle = .012; so = bpy.data.objects.new("SunShaft", s_); coll.objects.link(so); from mathutils import Vector; so.rotation_euler = Vector((-.80, -.10, .62)).to_track_quat("Z", "Y").to_euler()
    return dict(pendulums=pend, air=vo)


def volume(density=.030):
    m, g, out = M.new("Air"); v = g.add("ShaderNodeVolumeScatter", name="Vol", ins={"Color": (1, .93, .82, 1), "Density": density, "Anisotropy": .45}); g.l.new(v.outputs[0], out.inputs["Volume"]); return m
