"""The magical pocket watch prop."""
import math
import numpy as np
import bpy
from . import materials as M
from .meshkit import Builder

R = .036


def _dial():
    m, g, out = M.new("WatchDial"); b = g.add("ShaderNodeBsdfPrincipled", ins={"Roughness": .35, "Coat Weight": .6}); g.l.new(b.outputs[0], out.inputs[0])
    uv = g.add("ShaderNodeTexCoord").outputs["UV"]; d = g.add("ShaderNodeTexImage", image=M.img("dial.png"), ins={"Vector": uv}); w = g.add("ShaderNodeTexImage", image=M.img("warning.png", True), ins={"Vector": uv})
    wv = g.add("ShaderNodeValue", name="Warning"); gl = g.add("ShaderNodeValue", name="Glow"); wv.outputs[0].default_value = 0; gl.outputs[0].default_value = .5
    dark = g.mix(g.math("MULTIPLY", wv.outputs[0], .93, clamp=True), d.outputs[0], (.03, .008, .006, 1)); g.set(b, "Base Color", dark)
    e1 = g.mix(1., d.outputs[0], (1., .55, .14, 1), "MULTIPLY"); s1 = g.math("MULTIPLY", gl.outputs[0], g.math("SUBTRACT", 1., g.math("MULTIPLY", wv.outputs[0], .97, clamp=True)))
    e = g.add("ShaderNodeEmission", ins={0: e1, 1: s1}); e2 = g.add("ShaderNodeEmission", ins={0: (1., .13, .03, 1), 1: g.math("MULTIPLY", g.math("MULTIPLY", w.outputs[0], wv.outputs[0]), 9.)})
    a = g.add("ShaderNodeAddShader", ins={0: b.outputs[0], 1: e.outputs[0]}); a2 = g.add("ShaderNodeAddShader", ins={0: a.outputs[0], 1: e2.outputs[0]}); g.l.new(a2.outputs[0], out.inputs[0]); return m


class Watch:
    """Face looks along local +Z, 12 o'clock is +Y."""
    def __init__(s, coll, light=True):
        gd = M.gold(); b = Builder(); s.root = bpy.data.objects.new("Watch", None); coll.objects.link(s.root); r = R
        b.lathe([(.001, -.0085), (r * .55, -.0082), (r * .9, -.0055), (r * 1.06, 0), (r * 1.06, .003), (r * 1.0, .0058), (r * .93, .0062), (r * .91, .0040)], gd, seg=72, cap=False)
        for k in range(60): a = k * math.pi / 30; b.lathe([(.0008, -.0012), (.0014, 0), (.0008, .0012)], gd, (r * 1.07 * math.cos(a), r * 1.07 * math.sin(a), .0012), 6)   # milled edge
        b.cyl((0, r * 1.04, .0005), (0, r * 1.20, .0005), .0042, gd, 14); b.lathe([(.0062, 0), (.0070, .001), (.0070, .006), (.0058, .0072)], gd, (0, r * 1.20, .0005), 18, (-math.pi / 2, 0, 0))
        t = np.linspace(0, 2 * np.pi, 33); b.tube(np.stack([.0105 * np.sin(t), r * 1.42 + .0105 * np.cos(t), .0005 + 0 * t], 1), .0014, gd, 8)
        s.body = b.build("WatchCase", coll); d = Builder(); a = np.arange(64) * 2 * np.pi / 64; d.raw([(r * .92 * math.cos(k), r * .92 * math.sin(k), .0032) for k in a], [list(range(64))], _dial(), [[(.5 + .5 * math.cos(k), .5 + .5 * math.sin(k)) for k in a]]); s.dial = d.build("WatchDialMesh", coll)
        s.hands = []; ink = M.pbr("WatchHand", "#241205", .25, .8)
        for nm, L, w, z in (("H", .50, .0030, .0040), ("M", .74, .0020, .0046), ("S", .80, .0007, .0051)):
            h = Builder(); h.raw([(-w * .35, -L * r * .16, z), (w * .35, -L * r * .16, z), (w, L * r * .62, z), (0, L * r, z), (-w, L * r * .62, z)], [[0, 1, 2, 3, 4]], ink if nm != "S" else M.pbr("SecHand", "#b3201a", .4)); h.lathe([(.0022, z - .0004), (.0018, z + .0005), (.001, z + .0008)], M.gold(), seg=14); s.hands.append(h.build("WatchHand" + nm, coll))
        gl = Builder(); gl.lathe([(r * .92, .0056), (r * .7, .0072), (r * .35, .0081), (.0001, .0084)], M.glass(), seg=48, cap=False); s.glass = gl.build("WatchGlass", coll)
        ch = Builder(); s.chain = None; n = 26                               # chain links hanging in a catenary
        for k in range(n):
            u = k / (n - 1); c = np.array([.10 * u + .015 * math.sin(u * 9), r * 1.62 + .02 * math.sin(u * 3.1), -.002 - .008 * u]); ph = np.linspace(0, 2 * np.pi, 13); ax = np.array([.0052 * np.cos(ph), .0030 * np.sin(ph)])
            ch.tube(np.stack([c[0] + ax[0], c[1] + (ax[1] if k % 2 else 0 * ph), c[2] + (0 * ph if k % 2 else ax[1])], 1), .0009, gd, 5)
        s.chain = ch.build("WatchChain", coll)
        for o in [s.body, s.dial, s.glass, s.chain] + s.hands: o.parent = s.root
        s.light = None
        if light:
            l = bpy.data.lights.new("WatchLight", "POINT"); l.color = (1., .60, .20); l.energy = 0; l.shadow_soft_size = .03; s.light = bpy.data.objects.new("WatchLight", l); coll.objects.link(s.light); s.light.parent = s.root; s.light.location = (0, 0, .06)
        s.nodes = s.dial.data.materials[0].node_tree.nodes

    def attach(s, ch, side="R", d=.058, n=.026, spin=0., flip=1):
        """Hold in a character's palm (face along the palm normal)."""
        from mathutils import Matrix, Vector
        x = 1 if side == "L" else -1; j = ch.j; dv = Vector(j["d"] * [x, 1, 1]).normalized(); pn = Vector((-math.sin(math.radians(55)) * x, 0, -math.cos(math.radians(55)))); wr = Vector(j["wrist"] * [x, 1, 1]); y = dv; z = pn; F = Matrix((y.cross(z), y, z)).transposed() @ Matrix.Rotation(spin, 3, "Z")
        m = Matrix.Translation(wr + dv * d + pn * n) @ F.to_4x4(); s.root.parent = ch.arm; s.root.parent_type = "BONE"; s.root.parent_bone = f"hand.{side}"; bl = ch.arm.data.bones[f"hand.{side}"]
        s.root.matrix_parent_inverse = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted(); s.root.matrix_basis = m

    def set(s, f, hours=10.15, glow=.5, light=0., warning=0., sec=0.):
        """hours: displayed time. Values are keyframed at frame f."""
        for h, a in zip(s.hands, (hours / 12, hours % 1, sec)): h.rotation_euler = (0, 0, -a * 2 * math.pi); h.keyframe_insert("rotation_euler", index=2, frame=f)
        for n, v in (("Glow", glow), ("Warning", warning)): s.nodes[n].outputs[0].default_value = v; s.nodes[n].outputs[0].keyframe_insert("default_value", frame=f)
        if s.light: s.light.data.energy = light; s.light.data.keyframe_insert("energy", frame=f)
