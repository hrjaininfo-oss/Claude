"""Signed-distance-field sculpting: smooth organic meshes built from maths."""
import numpy as np
from skimage.measure import marching_cubes

V = lambda *a: np.array(a, dtype=np.float32)


def ln(v): return np.sqrt((v * v).sum(-1))
def sphere(p, c, r): return ln(p - V(*c)) - r


def ellipsoid(p, c, r):
    q = p - V(*c); r = V(*r)
    k0 = ln(q / r); k1 = ln(q / (r * r))
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def capsule(p, a, b, ra, rb=None):
    """Tapered capsule between a and b."""
    rb = ra if rb is None else rb
    a, b = V(*a), V(*b); ab = b - a
    h = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1)
    return ln(p - a - h[..., None] * ab) - (ra + (rb - ra) * h)


def box(p, c, half, r=0.0):
    q = np.abs(p - V(*c)) - (V(*half) - r)
    return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r


def cyl(p, c, axis, r, h, round_=0.0):
    """Cylinder along axis index (0,1,2), half height h."""
    q = p - V(*c); o = [i for i in range(3) if i != axis]
    d = np.stack([np.hypot(q[..., o[0]], q[..., o[1]]) - r + round_, np.abs(q[..., axis]) - h + round_], -1)
    return ln(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - round_


def torus(p, c, axis, R, r):
    q = p - V(*c); o = [i for i in range(3) if i != axis]
    return np.hypot(np.hypot(q[..., o[0]], q[..., o[1]]) - R, q[..., axis]) - r


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k): return -smin(-a, -b, k)
def sub(a, b, k=0.01): return smax(a, -b, k)


def rot(p, c, axis, ang):
    """Rotate sample space about point c (radians)."""
    c = V(*c); q = p - c; o = [(1, 2), (2, 0), (0, 1)][axis]
    s, k = np.sin(-ang), np.cos(-ang); r = q.copy()
    r[..., o[0]] = k * q[..., o[0]] - s * q[..., o[1]]
    r[..., o[1]] = s * q[..., o[0]] + k * q[..., o[1]]
    return r + c


def _lattice(seed):
    return np.random.default_rng(seed).random((32, 32, 32)).astype(np.float32)


_L = {}
def noise(p, scale=1.0, octaves=3, seed=0):
    """Multi-scale value noise in [-1,1] used for displacement."""
    if seed not in _L: _L[seed] = _lattice(seed)
    L = _L[seed]; out = 0; amp = 0.5; tot = 0; q = np.asarray(p, np.float32) * scale
    for _ in range(octaves):
        i = np.floor(q).astype(np.int32); f = q - i; f = f * f * (3 - 2 * f); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                    v = v + w * L[(i[..., 0] + dx) & 31, (i[..., 1] + dy) & 31, (i[..., 2] + dz) & 31]
        out = out + amp * v; tot += amp; amp *= 0.5; q = q * 2.03 + 7.1
    return out / tot * 2 - 1


def mesh(fn, lo, hi, res):
    """Marching cubes of fn over the box lo..hi. Returns (verts, faces)."""
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / res).astype(int) + 1
    ax = [lo[i] + np.arange(n[i], dtype=np.float32) * res for i in range(3)]
    vol = np.empty(n, np.float32)
    Y, Z = np.meshgrid(ax[1], ax[2], indexing="ij")
    step = max(1, int(1.5e6 // (n[1] * n[2])))
    for s in range(0, n[0], step):
        x = ax[0][s:s + step]
        P = np.empty((len(x),) + Y.shape + (3,), np.float32)
        P[..., 0] = x[:, None, None]; P[..., 1] = Y; P[..., 2] = Z
        vol[s:s + step] = fn(P)
    v, f, _, _ = marching_cubes(vol, 0.0)
    return v.astype(np.float32) * res + lo, f[:, ::-1].astype(np.int32)
