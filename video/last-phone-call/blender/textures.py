#!/usr/bin/env python3
"""Stage B0 - tileable procedural PBR maps (base colour, normal, roughness+height), generated from noise only."""
import os, numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tex"); os.makedirs(OUT, exist_ok=True)
S = 1024; rng = np.random.default_rng(3); yy, xx = np.mgrid[0:S, 0:S] / S

def fade(t): return t * t * t * (t * (t * 6 - 15) + 10)
def perlin(fx, fy, seed=0):                       # periodic gradient noise
    g = np.random.default_rng(seed).random((fy, fx)) * 2 * np.pi; x, y = xx * fx, yy * fy; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j
    d = lambda a, b: np.cos(g[(j + b) % fy, (i + a) % fx]) * (u - a) + np.sin(g[(j + b) % fy, (i + a) % fx]) * (v - b)
    U, V = fade(u), fade(v); return ((d(0, 0) * (1 - U) + d(1, 0) * U) * (1 - V) + (d(0, 1) * (1 - U) + d(1, 1) * U) * V) * 1.41
def fbm(fx, fy, o=5, seed=0, gain=.5): return sum(perlin(fx * 2 ** k, fy * 2 ** k, seed + k) * gain ** k for k in range(o))
def worley(n, seed=0):
    p = np.random.default_rng(seed).random((n, n, 2)); x, y = xx * n, yy * n; i, j = x.astype(int), y.astype(int); d = []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = p[(j + b) % n, (i + a) % n]; d.append(np.hypot(i + a + q[..., 0] - x, j + b + q[..., 1] - y))
    d = np.sort(np.stack(d), 0); return d[0], d[1]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
warp = lambda im, dx, dy: im[((yy + dy) % 1 * S).astype(int) % S, ((xx + dx) % 1 * S).astype(int) % S]
def save(name, col, h, rough, ns=4.0):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * ns; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * ns; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    w = lambda k, a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/{name}_{k}.webp", quality=92)
    w("c", col); w("n", n * .5 + .5); hh = (h - h.min()) / (np.ptp(h) + 1e-9); w("r", np.stack([hh, np.clip(rough, 0, 1), hh * 0], -1)); print(name)
rgb = lambda *c: np.array(c)[None, None, :]
mix = lambda a, b, t: a + (b - a) * t[..., None]

# cracked plaster -----------------------------------------------------------
n1, n2, n3 = fbm(3, 3, 6, 1), fbm(8, 8, 5, 20), fbm(48, 48, 3, 40); F1, F2 = worley(5, 5); e = warp(F2 - F1, n2 * .035, fbm(8, 8, 5, 70) * .035)
crack = ss(.030, .004, e) * ss(.02, .30, fbm(3, 3, 3, 90) + .08); f1, f2 = worley(19, 8); fine = ss(.05, .01, warp(f2 - f1, n3 * .01, n2 * .012)) * ss(.05, .35, fbm(4, 4, 3, 95))
crack = np.maximum(crack, fine * .5); stain = ss(.05, .55, fbm(3, 2, 5, 60)); peel = ss(.34, .37, fbm(4, 4, 6, 77))
h = n1 * .012 + n3 * .010 + n2 * .008 - crack * .09 - peel * .03
c = mix(rgb(.56, .60, .60), rgb(.47, .50, .49), ss(-.4, .5, n1)); c = mix(c, rgb(.36, .35, .30), stain * .5); c = mix(c, rgb(.55, .51, .45), peel * .8); c = mix(c, rgb(.07, .07, .07), crack * .85)
save("plaster", c, h * 5, .80 - stain * .12 + n3 * .1 + peel * .1, 3.2)
# concrete ------------------------------------------------------------------
pit = ss(.10, .03, worley(40, 11)[0]) * ss(0, .4, n2); c = mix(rgb(.34, .345, .35), rgb(.22, .225, .235), ss(-.5, .6, n1 + n2 * .5)); c = mix(c, rgb(.08, .08, .085), np.maximum(crack, pit * .7))
save("concrete", c, n1 * .05 + n2 * .06 + n3 * .05 - pit * .2 - crack * .3, .62 + n2 * .25, 3.0)
# wooden planks -------------------------------------------------------------
def wood(vert=0, seed=0): g = perlin(3, 40, seed) * .5 + perlin(5, 110, seed + 1) * .35 + perlin(9, 256, seed + 2) * .25; r = np.sin((yy * 14 + fbm(2, 5, 4, seed + 3) * 1.6) * 6.283) ; return g, r
P = 8; row = (yy * P).astype(int); off = np.random.default_rng(2).random(P)[row]; seg = ((xx + off) * 2) % 2; pid = (row * 7 + seg.astype(int) * 13) % 31; pr = np.random.default_rng(4).random(31)[pid]
g, r = wood(seed=100); g = np.take_along_axis(g, ((xx * S + pr * 700).astype(int) % S), 1); r = np.take_along_axis(r, ((xx * S + pr * 300).astype(int) % S), 1)
edge = np.minimum(np.minimum(yy * P % 1, 1 - yy * P % 1) / P, np.minimum(seg % 1, 1 - seg % 1) / 2); gap = ss(.0035, .0010, edge); scr = ss(.32, .5, perlin(4, 200, 140)) * ss(0, .4, n1)
c = mix(rgb(.30, .17, .095), rgb(.15, .08, .045), np.clip(.45 + g * .8 + r * .16, 0, 1)); c *= (.72 + .5 * pr)[..., None]; c = mix(c, rgb(.02, .012, .01), gap * .95); c = mix(c, rgb(.33, .25, .18), scr * .25)
save("floor", c, g * .06 + r * .015 - gap * .5 + pr * .05 - scr * .04, .40 + g * .22 + scr * .25 + ss(-.1, .5, n1) * .18 + gap * .3, 2.2)
g, r = wood(seed=200); c = mix(rgb(.22, .115, .06), rgb(.09, .045, .025), np.clip(.5 + g * .7 + r * .3, 0, 1)); save("wood", c, g * .05 + r * .02, .46 + g * .2 + n2 * .1, 2.0)
c = mix(rgb(.40, .43, .43), rgb(.30, .31, .30), np.clip(.4 + g * .7, 0, 1)); chip = ss(.40, .43, fbm(6, 6, 6, 33)); c = mix(c, rgb(.18, .10, .06), chip * .9); c = mix(c, rgb(.16, .16, .15), ss(.1, .6, n2) * .4); save("doorpaint", c, g * .03 - chip * .10 + n3 * .015, .50 + chip * .3 + n2 * .15, 3.0)
# fabrics -------------------------------------------------------------------
def weave(k): a, b = np.sin(xx * 6.283 * k), np.sin(yy * 6.283 * k); o = np.sign(np.sin(xx * 3.1416 * k) * np.sin(yy * 3.1416 * k)); return np.where(o > 0, np.abs(a), np.abs(b))
w = weave(96); fz = fbm(16, 16, 5, 50); c = np.clip(.80 + w * .16 + fz * .12, 0, 1)[..., None] * rgb(1, 1, 1); save("fabric", c, w * .10 + fz * .12 + fbm(5, 5, 4, 55) * .5, .88 + fz * .08, 1.6)
rib = np.abs(np.sin(xx * 3.1416 * 64)); kn = np.abs(np.sin((yy * 128 + np.abs((xx * 64) % 1 - .5) * 1.2) * 3.1416)); c = np.clip(.72 + rib * .14 + kn * .14 + fz * .08, 0, 1)[..., None] * rgb(1, 1, 1); save("knit", c, rib * .16 + kn * .10 + fz * .1, .90 + fz * .05, 1.6)
R = np.hypot(xx - .5, yy - .5); band = np.sin(R * 6.283 * 9 + np.sin(np.arctan2(yy - .5, xx - .5) * 12) * .5); c = mix(rgb(.24, .055, .05), rgb(.11, .035, .045), ss(-.2, .2, band)); c = mix(c, rgb(.40, .30, .18), ss(.88, .95, band)); c *= (.7 + weave(128) * .35 + fz * .2)[..., None]; save("rug", c, weave(128) * .2 + fz * .3, .95 + fz * 0, 2.0)
# metal, tile, paper --------------------------------------------------------
br = perlin(2, 300, 9) * .6 + perlin(3, 500, 10) * .4; smd = fbm(4, 4, 5, 15); c = mix(rgb(.62, .63, .65), rgb(.48, .48, .5), ss(-.3, .6, smd)); save("metal", c, br * .03 + smd * .02, .30 + br * .08 + ss(0, .6, smd) * .25, 1.2)
T = 4; tx, ty = np.minimum(xx * T % 1, 1 - xx * T % 1), np.minimum(yy * T % 1, 1 - yy * T % 1); gr = ss(.012, .004, np.minimum(tx, ty)); tr = np.random.default_rng(6).random((T, T))[(yy * T).astype(int), (xx * T).astype(int)]
c = mix(rgb(.62, .68, .68), rgb(.55, .61, .62), tr); c = mix(c, rgb(.48, .52, .52), ss(-.1, .6, smd) * .4); c = mix(c, rgb(.25, .27, .27), gr); save("tile", c, -gr * .4 + smd * .02 + tr * .03, .22 + gr * .5 + ss(-.1, .5, smd) * .25, 2.2)
c = mix(rgb(.03, .045, .02), rgb(.075, .06, .035), ss(-.3, .5, n2)); save("soil", c, n1 * .5 + n2 * .5 + n3 * .4, .75 - ss(.05, .4, fbm(3, 3, 4, 66)) * .65, 2.0)
bk = np.minimum(np.minimum(yy * 12 % 1, 1 - yy * 12 % 1) / 12, np.minimum((xx * 5 + (yy * 12).astype(int) * .5) % 1, 1 - (xx * 5 + (yy * 12).astype(int) * .5) % 1) / 5); mo = ss(.006, .003, bk); br2 = np.random.default_rng(8).random(97)[((yy * 12).astype(int) * 5 + ((xx * 5 + (yy * 12).astype(int) * .5) % 5).astype(int) * 3) % 97]
c = mix(rgb(.26, .12, .085), rgb(.15, .075, .06), br2); c = mix(c, rgb(.22, .21, .20), mo); c = mix(c, rgb(.05, .06, .05), ss(.0, .6, n1) * .5); save("brick", c, -mo * .5 + n3 * .15 + br2 * .1, .75 + n2 * .2, 2.4)
