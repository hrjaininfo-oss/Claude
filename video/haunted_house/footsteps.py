"""Physically-inspired footsteps, timed to the animated feet.

Every step = heel strike + toe roll. Hard floors are struck modal resonators (boards, stone); leaf litter is a cloud of
tiny random fractures. Each step is generated fresh, so no two sound the same.
"""
import math, numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
SR = 48000; F = np.random.default_rng(1923)
# weight, pitch of the body thump, sole hardness (0 rubber .. 1 leather)
WHO = {"rahul": (1.0, 1.0, .25), "aman": (.82, 1.1, .75), "sameer": (1.22, .88, .3), "ghost": (1.35, .8, .9)}
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def pulse(n, at, ms, g): # contact force: short half-sine, longer = softer
    x = np.zeros(n); m = max(4, int(ms * SR / 1000)); i = int(at * SR); x[i:i + m] = np.sin(np.pi * np.arange(m) / m)[:n - i] * g / m * 60; return x
def nrm(x): return x / (np.abs(x).max() + 1e-9)
def modes(force, fs, decays, gains): # each resonance normalised, so gains are the audible balance
    y = np.zeros(len(force))
    for f, d, g in zip(fs, decays, gains):
        r = math.exp(-1 / (d * SR)); w = 2 * math.pi * f / SR; y += g * nrm(lfilter([math.sin(w)], [1, -2 * r * math.cos(w), r * r], force))
    return nrm(y)
def swell(n, at, rise, fall): t = np.arange(n) / SR - at; return np.exp(np.where(t < 0, t / rise, -t / fall))
def grains(n, density, lo, hi): # crackle: sparse, heavy-tailed impulses following a density curve
    hit = F.random(n) < density / SR; x = np.zeros(n); k = hit.sum(); x[hit] = F.pareto(2.2, k).clip(0, 9) * F.choice([-1, 1], k)
    c = np.geomspace(lo, hi, 4) * F.uniform(.85, 1.15, 4); return sum(bp(x, f * .8, f * 1.25, 1) * g for f, g in zip(c, (1, .9, .65, .4)))
def make(surface, who="rahul", run=False):
    wt, pt, hard = WHO[who]; v = wt * F.uniform(.82, 1.15) * (1.3 if run else 1); n = int(.75 * SR)
    h, toe = .02, .02 + (F.uniform(.03, .05) if run else F.uniform(.10, .145)); tg = F.uniform(.45, .7) * (1.3 if run else 1); nz = F.standard_normal(n)
    j = lambda k: F.uniform(1 - k, 1 + k)
    if surface == "leaf":
        body = modes(pulse(n, h, 14, 1) + pulse(n, toe, 22, tg), [78 * pt * j(.1), 125 * pt * j(.1), 210 * j(.1)], [.018, .014, .01], [.8, .8, .6])
        den = 1500 * swell(n, h, .006, .028) + 2300 * tg * swell(n, toe, .03, .05) + 120 * swell(n, toe + .08, .03, .09)
        dry = grains(n, den, 1100, 6200); rustle = bp(nz, 1500, 6500) * (swell(n, h, .008, .025) * .8 + swell(n, toe, .035, .05) * tg)
        soil = bp(nz, 280, 1100) * (swell(n, h, .004, .02) + swell(n, toe, .02, .035) * tg)
        y = .32 * body + .62 * nrm(dry) + .30 * nrm(rustle) + .40 * nrm(soil)
    else:
        soft = {"wood": 1, "stone": .5, "carpet": 2, "above": 1.5}[surface] * (1.4 - .8 * hard)
        force = pulse(n, h, 2.2 * soft, 1) + pulse(n, toe, 4.5 * soft, tg * .75)
        if surface == "stone":
            y = modes(force, [105 * pt * j(.08), 230 * j(.1), 640 * j(.12), 1150 * j(.12), 1900 * j(.12), 3100 * j(.12)], [.016, .012, .007, .005, .004, .003], [.4, .45, .55, .5, .36, .24])
        else:
            b = j(.09); y = modes(force, [m * b * j(.03) * (pt if m < 200 else 1) for m in (92, 148, 225, 335, 480, 710, 1120, 1720)], [.034, .03, .025, .02, .015, .011, .007, .005], [.34, .55, .8, .85, .7, .5, .3, .16])
        tick = nrm(bp(nz, 1600, 5500) * (swell(n, h, .0007, .004) + swell(n, toe, .004, .009) * tg * .4)) * {"stone": .30, "wood": .16}.get(surface, .08) * (.5 + hard)
        grit = nrm(grains(n, 300 * swell(n, toe, .03, .04), 1800, 5200)) * (.10 if surface == "stone" else .06)
        scuff = nrm(bp(nz, 700, 3200) * swell(n, toe + .03, .03, .03)) * (.10 if run else .055)
        y = .8 * y + tick + grit + scuff
        if surface == "carpet": y = .8 * nrm(lp(y, 1300)) + .22 * nrm(bp(nz, 500, 2600) * (swell(n, h, .006, .018) + swell(n, toe, .02, .03) * tg))
        if surface == "above": # heard through the ceiling: boards boom, joists rattle
            y = .9 * nrm(lp(y, 560, 2)) + .10 * nrm(bp(grains(n, 90 * swell(n, h + .02, .004, .10), 500, 1500), 300, 1500))
    y[-2400:] *= np.linspace(1, 0, 2400); return nrm(y) * v * .6
def lands(rate, phase, t0, t1, view): # moments a foot meets the ground, from the rig: profile legs land fully forward, front/back views on leg extension
    a = math.pi / 2 if view == "side" else 0; k = math.ceil((rate * t0 + phase - a) / math.pi); out = []
    while (t := (a + k * math.pi - phase) / rate) < t1: out.append(t); k += 1
    return out
def schedule(A, D):
    """-> list of (time, surface, who, run, gain, pan, room, hall)"""
    S = []
    def walk(sh, who, surf, rate, ph, t0, t1, view, g, pan, room=0, hall=0, run=False, speed=1, off=0, tail=None):
        g *= {"walk": 1.35, "baba_pray": 1.5, "run1": 1.25, "montage": 1.25, "door_open": 1.3}.get(sh, 1)
        for i, u in enumerate(lands(rate, ph, t0, t1, view)):
            q = (u - t0) / max(t1 - t0, .01); p = pan if not isinstance(pan, tuple) else pan[0] + (pan[1] - pan[0]) * q
            S.append((A[sh] + off + (u if speed == 1 else (u - t0) / speed), surf, who, run, g * (1 if tail is None else 1 + (tail - 1) * q), p + (.05 if i % 2 else -.05), room, hall))
    T3 = ("sameer", "aman", "rahul")
    for w, p, pan in zip(T3, (.2, 1.7, 3.1), (-.35, 0, .35)): walk("walk", w, "leaf", 6.2, p, .05, D["walk"], "side", .5, pan)
    for w, p, pan in zip(T3, (0, 2, 4), (-.5, -.35, -.2)): walk("baba_stop", w, "leaf", 6.2, p, 0, .62, "side", .5, pan)
    for w, p in (("rahul", 0), ("aman", 2), ("sameer", 4)): walk("baba_pray", w, "leaf", 6, p, .1, D["baba_pray"], "front", .24, -.5, .15, tail=.25)
    for i, (w, pan) in enumerate((("sameer", -.2), ("rahul", 0), ("aman", .2))): walk("reveal", w, "leaf", 6, i * 2, .05, 2.1, "front", .42, pan)
    for i, (w, a, pan) in enumerate((("sameer", 2.9, -.3), ("aman", 2.6, .1), ("rahul", 2.2, -.05))): walk("door_open", w, "stone", 5, i * 2, a - .1, min(a + 2.4, D["door_open"]), "front", .62, pan, .25, .3)
    run = dict(run=True)
    for w, p, pan in (("aman", 2, -.4), ("sameer", 4, .4), ("rahul", 0, 0)): walk("run1", w, "carpet", 13, p, 0, D["run1"], "front", .62, pan, .3, .05, **run)
    walk("escape", "rahul", "carpet", 13.5, 0, 0, 3.65, "front", .85, -.15, .3, .08, **run)
    walk("outside", "rahul", "leaf", 13.5, 0, 0, 3.3, "side", .8, 0, **run)
    def burst(sh, off, speed, stop, who):
        for i, w in enumerate(who): walk(sh, w, "wood", 13, i * 2, 0, .93 * stop + i * .1, "side", .62, (-.55, .1 - i * .25), .3, .06, True, speed, off)
    burst("same1", 0, 1.0001, 1.0, ("rahul", "aman", "sameer"))
    q = (0, 1.15, 2.25, 3.35, 4.4, 5.5); burst("montage", q[1], 1.25, .9, ("rahul", "aman")); burst("montage", q[3], 1.3, .9, ("rahul",)); burst("montage", q[5], 1.05, .8, ("rahul",))
    for i, o, who in ((0, 3, (("sameer", 4, -.4), ("aman", 2, .4), ("rahul", 0, 0))), (2, 7, (("aman", 2, .35), ("rahul", 0, -.1))), (4, 11, (("rahul", 0, 0),))):
        for w, p, pan in who: walk("montage", w, "carpet", 13, p, o, o + q[i + 1] - q[i], "front", .62, pan, .3, .05, True, off=q[i] - o)
    d = D["steps"]
    for i, t in enumerate((.35, 1.05, 1.75, 2.45, d - 1.3, d - .6)): S.append((A["steps"] + t, "above", "ghost", False, 1.15, -.35 + i * .14, .2, .4))
    for i, t in enumerate((.5, 1.3, 2.1, 2.9)): S.append((A["stairs"] + t, "wood", "ghost", False, .85, .6 - i * .3, .3, .35))
    return S
