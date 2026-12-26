"""PBR material library. Every material is a Principled BSDF node graph."""
import os
import bpy
from .textures import OUT

_cache = {}


def rgb(h, a=1.0):
    """#hex sRGB -> linear RGBA."""
    if not isinstance(h, str): return tuple(h) + (a,) if len(h) == 3 else tuple(h)
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (a,)


def img(name, data=False):
    im = bpy.data.images.get(name) or bpy.data.images.load(os.path.join(OUT, name))
    im.name = name
    if data: im.colorspace_settings.name = "Non-Color"
    return im


class Graph:
    """Tiny helper for writing node graphs compactly."""
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.l = tree.links
    def add(s, typ, **kw):
        n = s.n.new(typ); ins = kw.pop("ins", {})
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in ins.items(): s.set(n, k, v)
        return n
    def set(s, n, k, v):
        i = n.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, i)
        else: i.default_value = v
    def math(s, op, a, b=0.0, c=0.0, clamp=False):
        n = s.add("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): s.set(n, i, v)
        return n.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        n = s.add("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        s.set(n, 0, f); s.set(n, 6, a); s.set(n, 7, b); return n.outputs[2]
    def ramp(s, f, stops):
        n = s.add("ShaderNodeValToRGB", ins={0: f}); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = c
        return n.outputs[0]


def new(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    g = Graph(m.node_tree); g.n.clear()
    return m, g, g.add("ShaderNodeOutputMaterial")


def pbr(name, color="#ffffff", rough=.5, metal=0., tex=None, scale=1., nrm=.6, uv=False, emit=None, power=0.,
        coat=0., sheen=0., sss=0., vcol=None, alpha=None, trans=0., ior=1.5, image=None, spec=.5, var=0.):
    """tex: texture set (albedo/rough/normal/AO). uv=True -> UVs in metres + tangent normal map, else box projection + bump."""
    if name in _cache:
        try: _cache[name].name; return _cache[name]
        except ReferenceError: pass
    m, g, out = new(name); b = g.add("ShaderNodeBsdfPrincipled"); g.l.new(b.outputs[0], out.inputs[0])
    col = rgb(color); r = rough
    if vcol: col = g.add("ShaderNodeVertexColor", layer_name=vcol).outputs[0]
    if image: col = g.add("ShaderNodeTexImage", image=img(image)).outputs[0]
    if var:
        o = g.add("ShaderNodeObjectInfo").outputs["Random"]
        col = g.add("ShaderNodeHueSaturation", ins={"Hue": g.math("MULTIPLY_ADD", o, var * .15, .5 - var * .075),
                    "Value": g.math("MULTIPLY_ADD", o, var, 1 - var / 2), "Color": col}).outputs[0]
    if tex:
        tc = g.add("ShaderNodeTexCoord"); mp = g.add("ShaderNodeMapping", ins={"Vector": tc.outputs["UV" if uv else "Object"], "Scale": (scale,) * 3})
        def T(k, data=True):
            n = g.add("ShaderNodeTexImage", image=img(f"{tex}_{k}.png", data), ins={"Vector": mp.outputs[0]})
            if not uv: n.projection = "BOX"; n.projection_blend = .3
            return n.outputs[0]
        col = g.mix(1., g.mix(1., col, T("albedo", True), "MULTIPLY"), T("ao"), "MULTIPLY")
        r = g.math("MULTIPLY", T("rough"), rough / .8, clamp=True)
        if uv: g.set(b, "Normal", g.add("ShaderNodeNormalMap", ins={"Strength": nrm, "Color": T("normal")}).outputs[0])
        else: g.set(b, "Normal", g.add("ShaderNodeBump", ins={"Strength": nrm, "Distance": .004 / scale * 2, "Height": T("height")}).outputs[0])
    for k, v in {"Base Color": col, "Roughness": r, "Metallic": metal, "Coat Weight": coat, "Coat Roughness": .08, "IOR": ior,
                 "Sheen Weight": sheen, "Transmission Weight": trans, "Specular IOR Level": spec}.items(): g.set(b, k, v)
    if sss: g.set(b, "Subsurface Weight", sss); g.set(b, "Subsurface Radius", (1., .35, .2)); g.set(b, "Subsurface Scale", .012)
    if emit: g.set(b, "Emission Color", rgb(emit)); g.set(b, "Emission Strength", power)
    if alpha is not None: g.set(b, "Alpha", alpha)
    _cache[name] = m; return m


def emission(name, color, power, alpha=None):
    if name in _cache:
        try: _cache[name].name; return _cache[name]
        except ReferenceError: pass
    m, g, out = new(name); e = g.add("ShaderNodeEmission", name="E", ins={0: rgb(color), 1: power}); g.l.new(e.outputs[0], out.inputs[0])
    _cache[name] = m; return m


def eye(name, iris="#5a2f12"):
    """Procedural eye: sclera, limbal ring, striated iris, pupil, wet clear-coat."""
    m, g, out = new(name); b = g.add("ShaderNodeBsdfPrincipled", ins={"Roughness": .12, "Coat Weight": 1., "Coat Roughness": .02})
    g.l.new(b.outputs[0], out.inputs[0])
    s = g.add("ShaderNodeSeparateXYZ", ins={0: g.add("ShaderNodeTexCoord").outputs["Object"]})
    ang = g.math("ARCCOSINE", g.math("MULTIPLY", s.outputs[1], -1., clamp=False))       # unit sphere, looking down -Y
    th = g.math("ARCTAN2", s.outputs[2], s.outputs[0])
    st = g.add("ShaderNodeTexNoise", noise_dimensions="1D", ins={"W": g.math("MULTIPLY", th, 9.), "Scale": 2.}).outputs[0]
    a = g.math("ADD", ang, g.math("MULTIPLY", g.math("SUBTRACT", st, .5), .07))
    I = rgb(iris); dk = tuple(c * .25 for c in I[:3]) + (1,); lt = tuple(min(1, c * 2.6 + .015) for c in I[:3]) + (1,)
    f = lambda x: x / 1.4
    ir = g.ramp(g.math("DIVIDE", a, 1.4), [(0, (.002, .002, .003, 1)), (f(.27), (.002, .002, .003, 1)), (f(.31), dk), (f(.47), lt), (f(.60), I)])
    c = g.ramp(g.math("DIVIDE", ang, 1.4), [(0, (0, 0, 0, 1)), (f(.60), (0, 0, 0, 1)), (f(.655), (1, 1, 1, 1))])
    ring = g.ramp(g.math("DIVIDE", ang, 1.4), [(f(.52), (1, 1, 1, 1)), (f(.62), (.05, .04, .04, 1)), (f(.68), (1, 1, 1, 1))])
    g.set(b, "Base Color", g.mix(1., g.mix(c, ir, (.86, .85, .83, 1)), ring, "MULTIPLY")); return m


def glass(name="glass", tint="#ffffff", rough=0.):
    """Thin architectural glass: fresnel mix of transparent and glossy (cheap, no caustic noise)."""
    if name in _cache:
        try: _cache[name].name; return _cache[name]
        except ReferenceError: pass
    m, g, out = new(name)
    t = g.add("ShaderNodeBsdfTransparent", ins={0: rgb(tint)}); s = g.add("ShaderNodeBsdfGlossy", ins={"Roughness": rough})
    x = g.add("ShaderNodeMixShader", ins={0: g.add("ShaderNodeFresnel", ins={0: 1.5}).outputs[0], 1: t.outputs[0], 2: s.outputs[0]})
    g.l.new(x.outputs[0], out.inputs[0]); _cache[name] = m; return m


def gold(): return pbr("Gold_PBR", "#f2b34a", .28, 1., tex="metal", scale=8, nrm=.15)
