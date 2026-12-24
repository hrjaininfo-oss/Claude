#!/usr/bin/env python3
"""Synthesises the sound library (no samples, so no copyright claims).   python3 tools/sfx.py"""
import os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "audio", "library")
os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: R.standard_normal(int(d * SR))


def filt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x)


def fade(x, a=.01, b=.05):
    a, b = int(a * SR), int(b * SR); x = x.copy()
    x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x


def verb(x, dur=2.0, wet=.35, hi=5000):
    """Stereo reverb."""
    t = T(dur); ch = []
    for _ in range(2):
        ir = filt(R.standard_normal(len(t)), hi=hi) * np.exp(-t * 5 / dur); ir /= np.sqrt((ir ** 2).sum())
        ch.append(np.pad(x, (0, len(t))) + wet * fftconvolve(np.pad(x, (0, len(t))), ir)[:len(x) + len(t)])
    return np.stack(ch, 1)


def save(name, x, peak=.8):
    x = x / np.abs(x).max() * peak
    sf.write(os.path.join(OUT, name + ".wav"), x, SR, subtype="PCM_16"); print(f"{name:14s}{len(x) / SR:6.2f}s")


def wobble(d, pts, lo, hi):
    return np.interp(T(d), np.linspace(0, d, pts), R.uniform(lo, hi, pts))


# ---- ambience (30 s, long enough for any scene; Remotion trims it)
D = 30
w = sum(filt(noise(D), f * .8, f * 1.25) * wobble(D, 16, .1, 1) ** 1.6 * g for f, g in ((240, 1.2), (420, 1), (700, .5)))
w2 = sum(filt(noise(D), f * .8, f * 1.25) * wobble(D, 16, .1, 1) ** 1.6 * g for f, g in ((260, 1.2), (450, 1), (760, .5)))
save("wind", np.stack([fade(w, 1, 1), fade(w2, 1, 1)], 1), .7)

c = np.zeros((D * SR, 2)); t = T(.045)
for pan, f, gap in ((.2, 4300, .62), (.8, 4700, .81), (.55, 3900, 1.07)):
    at = R.uniform(0, .5)
    while at < D - .5:
        for k in range(3):
            i = int((at + k * .06) * SR); s = np.sin(2 * np.pi * f * t) * np.hanning(len(t))
            c[i:i + len(s), 0] += s * (1 - pan); c[i:i + len(s), 1] += s * pan
        at += gap * R.uniform(.9, 1.25)
save("crickets", c, .4)

# ---- effects
t = T(4.5)
crack = filt(noise(4.5), 900) * np.exp(-t * 14) * (1 + .8 * np.sign(np.sin(2 * np.pi * 31 * t)))
roll = filt(noise(4.5), hi=130) * 9 * np.exp(-t * 1.1) * (.5 + .5 * wobble(4.5, 26, 0, 1)) * np.minimum(1, t * 12)
save("thunder", verb(fade(np.tanh(crack * 1.3 + roll), .001, 1), 2.5, .4), .95)

d = 1.7; t = T(d)                                     # stick-slip creak: pulses through wooden resonances
rate = 26 + 55 * np.sin(np.pi * t / d) ** 2 + 8 * np.sin(2 * np.pi * 1.7 * t)
ph = np.cumsum(rate) / SR
pulse = np.diff(np.floor(ph), prepend=0) * R.uniform(.5, 1, len(t))
creak = sum(filt(pulse, f * .95, f * 1.05) * g for f, g in ((430, 1), (870, .9), (1460, .7), (2350, .4)))
save("door-creak", verb(fade(creak * np.sin(np.pi * t / d) ** .5, .05, .2), 1.6, .5), .75)

for i in range(4):                                    # footsteps on dry leaves / gravel
    t = T(.2); f = filt(noise(.2), 1200, 6000) * np.exp(-t * 28) * (R.random(len(t)) > .55) * .8
    save(f"step-{i + 1}", fade(f + np.sin(2 * np.pi * 72 * t) * np.exp(-t * 42) * .7 + filt(noise(.2), hi=350) * np.exp(-t * 40)), .7)

t = T(.9); b = lambda at: np.where(t > at, np.sin(2 * np.pi * 52 * (t - at) + 3 * np.exp(-(t - at) * 40)) * np.exp(-np.clip(t - at, 0, None) * 17), 0)
save("heartbeat", fade(b(.02) + .7 * b(.27)), .9)

d = 2.6; t = T(d); g = np.zeros(len(t))               # ghostly wail: gliding breathy voice
f0 = 330 + 160 * np.sin(np.pi * t / d) + 9 * np.sin(2 * np.pi * 5.3 * t)
for h, a in ((1, 1), (2, .45), (3, .2)): g += a * np.sin(2 * np.pi * np.cumsum(f0 * h) / SR)
g = (g * .5 + filt(noise(d), 500, 1800) * .8) * np.sin(np.pi * t / d) ** 1.5
save("ghost-wail", verb(fade(g, .1, .3), 3, 1.1), .7)

d = 1.3; t = T(d)                                     # jump-scare stinger: dissonant strings + hit
s = sum(np.sign(np.sin(2 * np.pi * f * (1 + .004 * np.sin(2 * np.pi * 7 * t + i)) * t)) for i, f in enumerate((311, 330, 466, 494, 698, 740)))
s = filt(s, 200, 4500) * np.exp(-t * 2.6) * .35 + np.sin(2 * np.pi * (45 + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 5) * 2
save("stinger", verb(fade(np.tanh(s), .002, .3), 2, .4), .9)

d = .5; t = T(d); save("whoosh", fade(filt(noise(d), 500, 3000) * np.sin(np.pi * t / d) ** 3, .02, .1), .6)
d = 2; t = T(d); save("riser", fade(filt(noise(d), 400, 2500) * (t / d) ** 3 * .6 + np.sin(2 * np.pi * np.cumsum(90 + 260 * (t / d) ** 2) / SR) * (t / d) ** 2 * .5, .1, .03), .6)

# ---- music: slow A-minor music box over a dark drone (30 s)
m = np.zeros((D + 4) * SR); t = T(D + 4)
for f, a in ((55, 1), (55.4, .8), (82.4, .5), (110.3, .3), (130.8, .16)):
    m += a * np.sin(2 * np.pi * f * t) * (.75 + .25 * np.sin(2 * np.pi * t / (5 + a * 3)))
m = m * .16 * np.minimum(1, t / 1.5)
NOTE = dict(A4=440, B4=493.9, C5=523.3, D5=587.3, Ds5=622.3, E5=659.3, F5=698.5, Gs4=415.3, A5=880)
seq = "A4 E5 C5 E5 Ds5 E5 C5 A4 Gs4 E5 B4 E5 F5 E5 B4 Gs4".split(); bx = np.zeros_like(m)
for i in range(int(D / .5)):
    n = seq[i % 16]
    if i % 8 == 7: continue
    tt = T(1.8); f = NOTE[n]
    s = (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 9) + .25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 16)) * np.exp(-tt * 3.2)
    k = int((i * .5 + R.uniform(0, .02)) * SR); bx[k:k + len(s)] += s * .12 * (1 if i % 4 == 0 else .7)
save("music-eerie", verb(m + bx, 3, .5)[:D * SR], .7)
