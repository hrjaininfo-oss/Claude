"""Mesh construction: batches primitives into single optimised objects with UVs in metres."""
import numpy as np
import bpy


def _R(rot):
    if rot is None: return np.eye(3)
    from mathutils import Euler
    return np.array(Euler(rot).to_matrix())


class Builder:
    def __init__(s): s.v, s.f, s.m, s.uv, s.sm, s.mats, s.n = [], [], [], [], [], [], 0

    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)

    def raw(s, v, faces, mat, uv=None, smooth=False):
        """faces: list of index lists. uv: per-corner list or None (box-projected in metres)."""
        v = np.asarray(v, float); mi = s.mat(mat)
        for k, f in enumerate(faces):
            s.f.append([i + s.n for i in f]); s.m.append(mi); s.sm.append(smooth)
            if uv is not None: s.uv.extend(uv[k]); continue
            p = v[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); a = np.argmax(np.abs(n))
            o = [(1, 2), (0, 2), (0, 1)][a]; s.uv.extend(p[:, o].tolist())
        s.v.append(v); s.n += len(v)

    def box(s, c, size, mat, bevel=.0, rot=None, taper=1.0):
        """Chamfered box."""
        h = np.asarray(size, float) / 2; b = min(bevel, h.min() * .9); R = _R(rot)
        if b <= 0:
            v = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]) * h
            f = [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]]
        else:
            v, idx = [], {}
            for x in (-1, 1):
                for y in (-1, 1):
                    for z in (-1, 1):
                        for a in range(3):
                            p = np.array([x, y, z]) * (h - b); p[a] = (x, y, z)[a] * h[a]; idx[x, y, z, a] = len(v); v.append(p)
            v = np.array(v); f = []
            for a in range(3):
                o = [i for i in range(3) if i != a]
                for sg in (-1, 1):
                    q = []
                    for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        k = [0, 0, 0]; k[a] = sg; k[o[0]] = i; k[o[1]] = j; q.append(idx[(*k, a)])
                    f.append(q)
                for i in (-1, 1):
                    for j in (-1, 1):
                        q = []
                        for e, ax in ((-1, o[0]), (1, o[0]), (1, o[1]), (-1, o[1])):
                            k = [0, 0, 0]; k[a] = e; k[o[0]] = i; k[o[1]] = j; q.append(idx[(*k, ax)])
                        f.append(q)
            for x in (-1, 1):
                for y in (-1, 1):
                    for z in (-1, 1): f.append([idx[x, y, z, a] for a in range(3)])
            f2 = []
            for q in f:                                                      # outward winding
                p = v[q]; n = np.cross(p[1] - p[0], p[2] - p[0]); f2.append(q if n @ p.mean(0) > 0 else q[::-1])
            f = f2
        if taper != 1.0: k = 1 + (taper - 1) * (v[:, 2:3] / h[2] + 1) / 2; v = np.hstack([v[:, :2] * k, v[:, 2:]])
        s.raw(v @ R.T + np.asarray(c, float), f, mat)

    def lathe(s, prof, mat, c=(0, 0, 0), seg=24, rot=None, smooth=True, cap=True):
        """Revolve [(r,z),...] about Z."""
        a = np.arange(seg) * 2 * np.pi / seg; R = _R(rot)
        v = np.array([[r * np.cos(t), r * np.sin(t), z] for r, z in prof for t in a]); f = []
        for i in range(len(prof) - 1):
            for j in range(seg): k = (j + 1) % seg; f.append([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j])
        s.raw(v @ R.T + np.asarray(c, float), f, mat, smooth=smooth)
        if cap:
            for i, fl in ((0, True), (len(prof) - 1, False)):
                if prof[i][0] > 1e-4: s.raw(v[i * seg:(i + 1) * seg] @ R.T + np.asarray(c, float), [list(range(seg))[::-1] if fl else list(range(seg))], mat)

    def cyl(s, a, b, r, mat, seg=12, r2=None, smooth=True):
        """Cylinder between two points."""
        from mathutils import Vector
        a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat("Z", "Y").to_euler()
        s.lathe([(r, 0), (r if r2 is None else r2, d.length)], mat, a, seg, q, smooth)

    def tube(s, pts, r, mat, seg=8, flat=1.0, cap=True):
        """Swept tube through points; r scalar or per-point; flat squashes the section."""
        P = np.asarray(pts, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,))
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        u = np.cross(T[0], [0.013, .027, 1.]); u /= np.linalg.norm(u) + 1e-9; v = []
        for i in range(n):
            u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(T[i], u)
            for t in np.arange(seg) * 2 * np.pi / seg: v.append(P[i] + r[i] * (np.cos(t) * u + flat * np.sin(t) * w))
        f = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
        if cap: f += [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]
        s.raw(v, f, mat, smooth=True)

    def quad(s, p, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))): s.raw(p, [[0, 1, 2, 3]], mat, [list(uv)])

    def build(s, name, coll=None, link=True):
        me = bpy.data.meshes.new(name); V = np.concatenate(s.v)
        me.from_pydata(V.tolist(), [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", np.array(s.m, np.int32)); me.polygons.foreach_set("use_smooth", np.array(s.sm, bool))
        me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.array(s.uv, np.float32).ravel()); me.update()
        o = bpy.data.objects.new(name, me)
        if link: (coll or bpy.context.scene.collection).objects.link(o)
        return o


def from_arrays(name, v, f, mats=(), colors=None, coll=None, link=True, face_mat=None):
    """Triangle mesh from numpy arrays, smooth shaded, optional vertex colour layer 'Col' (linear)."""
    me = bpy.data.meshes.new(name); n = len(f)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    me.loops.add(n * 3); me.loops.foreach_set("vertex_index", np.asarray(f, np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    for m in mats: me.materials.append(m)
    if face_mat is not None: me.polygons.foreach_set("material_index", np.asarray(face_mat, np.int32))
    me.update(calc_edges=True); me.validate()
    if colors is not None:
        c = np.ones((len(v), 4), np.float32); c[:, :3] = colors
        me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
    o = bpy.data.objects.new(name, me)
    if link: (coll or bpy.context.scene.collection).objects.link(o)
    return o
