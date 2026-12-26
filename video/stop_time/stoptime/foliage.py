"""Instanced foliage: Geometry-Nodes point instancing, noise-driven wind and distance-based LOD."""
import math
import numpy as np
import bpy
from . import materials as M, sdf as S
from .meshkit import Builder


def leaf_mat(name, vcol="Col"):
    if name in M._cache:
        try: M._cache[name].name; return M._cache[name]
        except ReferenceError: pass
    m, g, out = M.new(name); c = g.add("ShaderNodeVertexColor", layer_name=vcol).outputs[0]
    d = g.add("ShaderNodeBsdfPrincipled", ins={"Base Color": c, "Roughness": .5, "Specular IOR Level": .35})
    t = g.add("ShaderNodeBsdfTranslucent", ins={0: g.mix(1., c, (1.35, 1.25, .55, 1), "MULTIPLY")})
    x = g.add("ShaderNodeMixShader", ins={0: .38, 1: d.outputs[0], 2: t.outputs[0]}); g.l.new(x.outputs[0], out.inputs[0]); M._cache[name] = m; return m


def _leaves(centers, normals, size, colors, rng, name, coll, mat, bark=None):
    n = len(centers); sz = size * rng.uniform(.7, 1.3, n)[:, None]; a = rng.normal(size=(n, 3)); t = np.cross(normals, a); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    b = np.cross(normals, t); L = [(0, -.5, 0), (.30, 0, .06), (0, .55, -.10), (-.30, 0, .06)]
    v = np.stack([centers + sz * (x * t + y * b + z * normals) for x, y, z in L], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4
    f = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]]); col = np.repeat(colors, 4, 0)
    from .meshkit import from_arrays
    o = from_arrays(name, v, f, [mat], col, coll)
    return o


def tree(name, coll, seed=0, leaves=5200, leaf=.17, flower=None, h=5.2, spread=2.3):
    rng = np.random.default_rng(seed); b = Builder(); bark = M.pbr("Bark", "#7a5a40", .9, tex="leafy", scale=1.5, nrm=1.); blobs = []
    top = np.array([rng.normal(0, .15), rng.normal(0, .15), h * .52]); tr = np.linspace(0, 1, 9)[:, None]
    b.tube(tr * top + np.sin(tr * 5) * [.07, .05, 0], np.linspace(.21, .12, 9), bark, 10)
    b.lathe([(.36, 0), (.24, .12), (.20, .3)], bark, seg=10)
    for k in range(7):
        a = k * 2.4 + rng.random(); r = spread * rng.uniform(.45, .85); e = np.array([r * math.cos(a), r * math.sin(a), h * rng.uniform(.66, .90)]); t = np.linspace(0, 1, 7)[:, None]
        b.tube(top * [1, 1, .85] * (1 - t) + e * t + np.sin(t * np.pi) * [0, 0, -.25], np.linspace(.10, .03, 7), bark, 7); blobs.append((e, rng.uniform(.95, 1.35)))
    blobs.append((np.array([0, 0, h * .97]), 1.4)); blobs.append((np.array([0, 0, h * .75]), 1.5)); P, Nn, C = [], [], []
    for c, r in blobs:
        n = int(leaves / len(blobs)); d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); rr = r * rng.uniform(.62, 1.04, n)[:, None] * (1 + .22 * S.noise(d * 2 + c, 1.5, 2, 5)[:, None])
        p = c + d * rr * [1, 1, .72]; P.append(p); Nn.append(d + rng.normal(0, .45, (n, 3))); sh = np.clip((d[:, 2] + 1) / 2, 0, 1)[:, None]
        g0, g1 = np.array(M.rgb("#2f5f1e")[:3]), np.array(M.rgb("#8fb83a")[:3]); cc = g0 + (g1 - g0) * (sh * .75 + rng.random((n, 1)) * .35)
        if flower: fl = (rng.random(n) < .12 + .62 * sh[:, 0] ** 1.5); cc[fl] = np.array(M.rgb(flower)[:3]) * rng.uniform(.7, 1.25, (fl.sum(), 1))
        C.append(cc)
    Nn = np.concatenate(Nn); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); o = _leaves(np.concatenate(P), Nn, leaf, np.concatenate(C), rng, name, coll, leaf_mat("Leaf"))
    tk = b.build(name + "_wood", coll); return o, tk


def bush(name, coll, seed, flower=None, n=900, leaf=.085):
    rng = np.random.default_rng(seed); d = rng.normal(size=(n, 3)); d[:, 2] = np.abs(d[:, 2]); d /= np.linalg.norm(d, axis=1, keepdims=True); p = d * rng.uniform(.6, 1, n)[:, None] * [.46, .46, .5] * (1 + .25 * S.noise(d * 3, 1, 2, seed)[:, None])
    g0, g1 = np.array(M.rgb("#2c5a24")[:3]), np.array(M.rgb("#7fae3c")[:3]); c = g0 + (g1 - g0) * (d[:, 2:] * .7 + rng.random((n, 1)) * .3)
    if flower: k = rng.random(n) < .22; c[k] = np.array(M.rgb(flower)[:3])
    nn = d + rng.normal(0, .5, (n, 3)); nn /= np.linalg.norm(nn, axis=1, keepdims=True); return _leaves(p, nn, leaf, c, rng, name, coll, leaf_mat("Leaf"))


def tuft(name, coll, seed, blades=16, h=.16, flower=None):
    from .meshkit import from_arrays
    rng = np.random.default_rng(seed); v, f, c = [], [], []; g0, g1 = np.array(M.rgb("#3b6a22")[:3]), np.array(M.rgb("#a3c24a")[:3])
    for k in range(blades):
        a = rng.random() * 6.28; o = rng.normal(0, .035, 2); hh = h * rng.uniform(.6, 1.2); d = np.array([math.cos(a), math.sin(a)]); s = np.array([-d[1], d[0]]) * .006; i = len(v)
        for t, w in ((0, 1), (.5, .8), (1, .05)):
            p = o + d * hh * .45 * t * t
            for sg in (-1, 1): v.append([*(p + s * w * sg), hh * t * (1 - .15 * t)]); c.append(g0 + (g1 - g0) * t)
        f += [[i, i + 1, i + 3], [i, i + 3, i + 2], [i + 2, i + 3, i + 5], [i + 2, i + 5, i + 4]]
    if flower:
        for k in range(4):
            o = rng.normal(0, .05, 2); z = h * rng.uniform(.9, 1.4); fc = np.array(M.rgb(flower)[:3])
            for q in range(6):
                a = q * math.pi / 3; i = len(v); v += [[*o, z], [o[0] + .028 * math.cos(a - .5), o[1] + .028 * math.sin(a - .5), z + .012], [o[0] + .028 * math.cos(a + .5), o[1] + .028 * math.sin(a + .5), z + .012]]; c += [np.array([.9, .6, .05]), fc, fc]; f.append([i, i + 1, i + 2])
    return from_arrays(name, np.array(v), np.array(f), [leaf_mat("Leaf")], np.array(c), coll)


def _wind_nodes(ng, g):
    v = g.add("ShaderNodeValue", name="WindTime", label="WindTime"); return v.outputs[0]


def flutter(o, amp):
    """Vertex-level wind: noise displacement of the leaf mesh."""
    ng = bpy.data.node_groups.new("Wind_" + o.name, "GeometryNodeTree"); ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    g = M.Graph(ng); i = g.add("NodeGroupInput"); o_ = g.add("NodeGroupOutput"); w = _wind_nodes(ng, g); n = g.add("ShaderNodeTexNoise", noise_dimensions="4D", ins={"Vector": g.add("GeometryNodeInputPosition").outputs[0], "W": w, "Scale": 1.1, "Detail": 1.})
    s = g.add("ShaderNodeVectorMath", operation="SUBTRACT", ins={0: n.outputs[1], 1: (.5, .5, .5)}); m = g.add("ShaderNodeVectorMath", operation="SCALE", ins={0: s.outputs[0], "Scale": amp})
    p = g.add("GeometryNodeSetPosition", ins={"Geometry": i.outputs[0], "Offset": m.outputs[0]}); ng.links.new(p.outputs[0], o_.inputs[0]); o.modifiers.new("Wind", "NODES").node_group = ng; return ng


def scatter(name, coll, variants, pos, rot, scl, idx, sway=.05, scale_noise=.15):
    """Instance `variants` (list of lists of objects) on points. rot = z angle, idx = variant index."""
    lib = bpy.data.collections.new(name + "_lib"); bpy.context.scene.collection.children.link(lib)
    for k, objs in enumerate(variants):
        c = bpy.data.collections.new(f"{name}_{k:02d}"); lib.children.link(c)
        for o in objs:
            for u in list(o.users_collection): u.objects.unlink(o)
            c.objects.link(o)
    bpy.context.view_layer.layer_collection.children[lib.name].exclude = True
    me = bpy.data.meshes.new(name); n = len(pos); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(pos, np.float32).ravel())
    for nm, ty, k, val in (("rotz", "FLOAT", "value", rot), ("scl", "FLOAT", "value", scl), ("idx", "INT", "value", idx)): me.attributes.new(nm, ty, "POINT").data.foreach_set(k, np.asarray(val, np.int32 if ty == "INT" else np.float32))
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    ng = bpy.data.node_groups.new("Scatter_" + name, "GeometryNodeTree"); ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    g = M.Graph(ng); i = g.add("NodeGroupInput"); out = g.add("NodeGroupOutput"); w = _wind_nodes(ng, g)
    att = lambda nm, ty: (lambda nd: (g.set(nd, "Name", nm), nd.outputs[0])[1])(g.add("GeometryNodeInputNamedAttribute", data_type=ty))
    nz = g.add("ShaderNodeTexNoise", noise_dimensions="4D", ins={"Vector": g.add("GeometryNodeInputPosition").outputs[0], "W": g.math("MULTIPLY", w, .8), "Scale": scale_noise, "Detail": 1.5}); s = g.add("ShaderNodeSeparateXYZ", ins={0: nz.outputs[1]})
    k = lambda c: g.math("MULTIPLY", g.math("SUBTRACT", c, .45), sway * 4); r = g.add("ShaderNodeCombineXYZ", ins={0: k(s.outputs[0]), 1: k(s.outputs[1]), 2: att("rotz", "FLOAT")})
    ci = g.add("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = lib; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = False
    e2r = g.add("FunctionNodeEulerToRotation", ins={0: r.outputs[0]})
    ip = g.add("GeometryNodeInstanceOnPoints", ins={"Points": i.outputs[0], "Instance": ci.outputs[0], "Pick Instance": True, "Instance Index": att("idx", "INT"), "Rotation": e2r.outputs[0], "Scale": att("scl", "FLOAT")}); ng.links.new(ip.outputs[0], out.inputs[0])
    o.modifiers.new("Scatter", "NODES").node_group = ng; return o


def set_wind(t, frame=None):
    """Drive every wind clock with story time (stops when the world freezes)."""
    for ng in bpy.data.node_groups:
        n = ng.nodes.get("WindTime")
        if n:
            n.outputs[0].default_value = t
            if frame is not None: n.outputs[0].keyframe_insert("default_value", frame=frame)
