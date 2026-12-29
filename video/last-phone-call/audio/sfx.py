"""Every sound effect is synthesised here (no samples): each function returns a mono or stereo float array at 48 kHz."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
SR = 48000
R = np.random.default_rng(12071)
def n(d): return int(round(d * SR))
def t(d): return np.arange(n(d)) / SR
def noise(d): return R.standard_normal(n(d))
def flt(x, kind, f, o=2): return sosfilt(butter(o, np.clip(np.asarray(f) / (SR / 2), 1e-5, .99), kind, output="sos"), x, axis=0)
lp = lambda x, f, o=2: flt(x, "low", f, o)
hp = lambda x, f, o=2: flt(x, "high", f, o)
bp = lambda x, a, b, o=2: flt(x, "band", [a, b], o)
def env(d, a, r, p=1.0):
    q = t(d); return np.minimum(1, q / max(a, 1e-4)) * np.exp(-np.maximum(0, q - a) / r) ** p
def sw(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def pad(x, d): y = np.zeros(n(d)); y[:min(len(y), len(x))] = x[:len(y)]; return y
def at(parts, d):
    y = np.zeros(n(d))
    for s, x in parts:
        i = n(s); m = min(len(x), len(y) - i)
        if m > 0: y[i:i + m] += x[:m]
    return y
def modal(d, fs, ds, gs, hit=.002):
    q = t(d); y = sum(g * np.sin(2 * np.pi * f * q + R.random() * 6) * np.exp(-q / k) for f, k, g in zip(fs, ds, gs)); return y * np.minimum(1, q / hit)
def fades(x, a=.01, b=.05): x = x.copy(); i, j = n(a), n(b); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x

def vibrate(d=.95):
    q = t(d); am = .5 + .5 * np.sign(np.sin(2 * np.pi * 21 * q)) * .5; b = np.sin(2 * np.pi * 158 * q) + .6 * np.sin(2 * np.pi * 316 * q + 1) + .35 * np.sign(np.sin(2 * np.pi * 158 * q)); wood = bp(noise(d), 180, 900) * np.abs(np.sin(2 * np.pi * 79 * q)) ** 6 * 2.2
    return fades(lp(b * am * .5 + wood, 2600), .02, .06) * .5
def step(out=False):
    d = .5; x = modal(d, [62, 91, 143, 310], [.07, .05, .035, .02], [1, .7, .4, .15]) + lp(noise(d), 700) * env(d, .001, .018) * .9 + hp(noise(d), 2500) * env(d, .004, .01) * .06
    if out: x = np.tanh(x * 1.6) + at([(.055, x * .35)], d)
    return x * .8
def floor(d=1.1):
    q = t(d); f = 210 + 60 * np.sin(q * 5) + 25 * np.sin(q * 17); g = np.maximum(0, np.sin(2 * np.pi * (18 + 14 * q) * q)) ** 8; return bp(g * noise(d) + .5 * g * sw(f), 150, 1400) * fades(np.ones(n(d)), .15, .4) * 1.4
def creak(d=3.2):
    q = t(d); r = 26 + 22 * np.sin(q * 1.4) + 9 * np.sin(q * 6.1); ph = np.cumsum(r) / SR; g = (1 - (ph % 1)) ** 9; x = 0
    for f, w, a in ((310, 30, 1), (520, 60, .9), (890, 90, .6), (1430, 160, .35), (2300, 300, .15)): x = x + bp(g * (1 + .3 * noise(d)), f * (1 - w / f), f * (1 + w / f)) * a
    return x * fades(np.ones(n(d)), .3, .8) * 3.2
def knock():
    d = .6; return np.tanh((modal(d, [78, 131, 204, 372, 590], [.10, .07, .05, .03, .018], [1.2, 1, .7, .4, .25], .001) + lp(noise(d), 1500) * env(d, .001, .010) * 1.4) * 1.5) * .8
def knob():
    d = 1.1; c = modal(.25, [1900, 2740, 4100, 6300], [.03, .025, .014, .008], [1, .8, .5, .3], .0005); r = bp(noise(d), 900, 4200) * np.maximum(0, np.sin(2 * np.pi * 27 * t(d))) ** 12 * fades(np.ones(n(d)), .2, .3) * .8
    return at([(0, r * .5), (.12, c * .35), (.31, c * .25), (.52, c * .5), (.70, c * .3)], d)
def thunder(d=6.0):
    q = t(d); crack = hp(noise(d), 900) * (env(d, .003, .05) + .6 * np.roll(env(d, .003, .07), n(.09))) * .9; rum = 0
    for k in range(7): s = R.random() * 2.2 * (k > 0); e = np.where(q > s, np.exp(-(q - s) / (.5 + R.random())), 0) * np.minimum(1, np.maximum(0, q - s) / .06); rum = rum + e * (1 - .1 * k)
    return np.tanh((crack + lp(noise(d), 130, 3) * rum * 7 + lp(noise(d), 420) * rum * .9) * .9) * .9
def hit(d=3.5):
    q = t(d); f = 34 + 70 * np.exp(-q * 14); return np.tanh((sw(f) * env(d, .002, .9) * 1.3 + lp(noise(d), 260) * env(d, .002, .16) * 1.6 + modal(d, [97, 163, 241], [.8, .5, .35], [.18, .12, .08])) * 1.3) * .8
def titlehit(d=5.0): return hit(d) * .9 + modal(d, [146.8, 220, 311.1, 466.2, 622], [2.2, 1.9, 1.6, 1.2, .9], [.12, .10, .11, .05, .04], .03) + at([(0, thunder(4) * .18)], d)
def drum(d=1.6): q = t(d); return np.tanh((sw(46 + 60 * np.exp(-q * 22)) * env(d, .001, .34) * 1.5 + bp(noise(d), 120, 1800) * env(d, .001, .05) * .9) * 1.6) * .85
def whoosh(d=.9): q = t(d) / d; e = np.sin(np.pi * q ** .7) ** 3; x = noise(d); return (bp(x, 250, 900) * (1 - q) + bp(x, 700, 3200) * q) * e * 1.3
def riser(d=2.6):
    q = t(d) / d; f = 90 * 2 ** (q * 2.6); x = sum(sw(f * k * (1 + .006 * i)) for i, k in enumerate((1, 1.06, 1.41, 2.01, 2.83))) * .16; return (x + bp(noise(d), 900, 5200) * .25 * q) * q ** 2.4 * fades(np.ones(n(d)), .01, .03) * 1.2
def sting(d=3.4):
    q = t(d); x = 0
    for i, f in enumerate((587.3, 622.3, 830.6, 880, 1244.5, 1318.5)): v = f * (1 + .006 * np.sin(2 * np.pi * (5.1 + i * .37) * q + i)); s = 2 * ((np.cumsum(v) / SR) % 1) - 1; x = x + s * .16
    x = lp(x, 4200) * env(d, .008, .75); return np.tanh((x + hit(d) * .7) * 1.3) * .72
def tick(): d = .18; return modal(d, [2300, 3650, 5200, 980], [.012, .008, .005, .02], [.8, .6, .3, .5], .0003) * .5
def tock(): d = .2; return modal(d, [1650, 2500, 740], [.016, .010, .03], [.9, .5, .7], .0003) * .55
def ticks(d=3.0): return at([(k, (tick if i % 2 else tock)()) for i, k in enumerate(np.cumsum(np.linspace(.34, .05, 30)))], d)
def rewind(d=.9): q = t(d) / d; f = 300 + 2400 * q ** 2; return (sw(f) * .12 * np.sign(np.sin(q * 160)) + bp(noise(d), 500, 5000) * .3) * np.sin(np.pi * q) ** .6 * .9
def click(): d = .12; return modal(d, [1500, 2900, 4700], [.008, .005, .003], [.6, .5, .3], .0003) * .5
def static(d=1.4): x = hp(noise(d), 1200) * (np.abs(lp(noise(d), 14)) * 22) ** 1.3 * .10; c = (R.random(n(d)) > .9995) * R.standard_normal(n(d)) * 3; return fades(bp(x + c, 500, 4200), .01, .5) * .8
def glitch(d=.45):
    y = np.zeros(n(d)); i = 0
    while i < len(y): m = R.integers(300, 2600); f = R.choice([90, 180, 740, 1480, 2960, 0]); s = np.sign(np.sin(2 * np.pi * f * np.arange(m) / SR)) if f else R.standard_normal(m); y[i:i + m] = s[:len(y) - i] * R.choice([0, .3, .6, .8]); i += m
    return lp(y, 7000) * .45
def cloth(d=.8): return bp(noise(d), 700, 5200) * (np.abs(lp(noise(d), 9)) * 26) * np.sin(np.pi * t(d) / d) * .32
def paper(d=.7): return hp(noise(d), 2200) * (np.abs(lp(noise(d), 28)) * 20) ** 1.6 * np.sin(np.pi * t(d) / d) * .28
def breath(d=1.5): q = t(d) / d; e = np.where(q < .45, np.sin(np.pi * np.clip(q / .45, 0, 1)) ** 1.5, .8 * np.sin(np.pi * np.clip((q - .45) / .55, 0, 1)) ** 1.3); return (bp(noise(d), 480, 1900) * np.where(q < .45, 1.1, .5) + bp(noise(d), 260, 950) * np.where(q < .45, .2, .9)) * e * .30
def sigh(): return breath(2.0) * .8
def heart(): d = .75; b = lambda f0, g: np.tanh(sw(f0 + 42 * np.exp(-t(.3) * 32)) * env(.3, .004, .055) * 2.0) * g; return at([(0, b(46, 1.0)), (.245, b(52, .72))], d) * .95
def bone(): d = .7; return at([(k, modal(.09, [900 + 300 * R.random(), 2100, 3300], [.012, .006, .004], [1, .6, .4], .0003) * (.4 + .6 * R.random())) for k in np.sort(R.random(11) * .5)], d) * .8
def thud(): d = 1.0; return np.tanh((modal(d, [44, 71, 118], [.16, .10, .06], [1.6, .9, .5], .002) + lp(noise(d), 480) * env(d, .002, .05) * 2 + at([(.13, step() * .5), (.22, cloth(.4) * .5)], d)) * 1.3) * .9
def crack(d=1.3): return at([(k, hp(noise(.03), 900) * env(.03, .0004, .004) * (.3 + R.random())) for k in np.sort(R.random(34) ** 1.6 * 1.1)], d) * .55 + lp(noise(d), 160) * env(d, .1, .4) * 1.2
def glass(d=1.4): q = t(d); return modal(d, [1180, 1910, 2760, 4210], [.25, .18, .1, .05], [.25, .2, .12, .07]) * .35 + bp(noise(d), 1900, 3600) * (np.sin(2 * np.pi * (9 + 3 * q) * q) > .6) * fades(np.ones(n(d)), .2, .6) * .07 + lp(noise(d), 300) * env(d, .002, .06) * .8
def surge(d=1.6): q = t(d); return lp(np.sign(np.sin(2 * np.pi * 50 * q)) * .4 + np.sin(2 * np.pi * 100 * q) * .5 + hp(noise(d), 3000) * (R.random(n(d)) > .995) * 5, 5200) * (np.abs(lp(noise(d), 12)) * 22) * fades(np.ones(n(d)), .02, .7) * .4
def bulb(d=2.4): q = t(d); return bp(np.sign(np.sin(2 * np.pi * 50 * q)), 90, 2600) * .10 * (.7 + .3 * np.sin(2 * np.pi * .33 * q)) * fades(np.ones(n(d)), .2, .5) + at([(k, floor(.5) * .12) for k in (.2, 1.7)], d)
def flash(d=.9): return at([(0, hit(.9) * .8), (0, hp(noise(.25), 1500) * env(.25, .002, .05) * .5)], d)
def beep(): d = .32; q = t(d); return lp(np.sign(np.sin(2 * np.pi * 1480 * q)), 5200) * fades(np.ones(n(d)), .003, .03) * .16 + pad(hit(.32) * .4, d)
def notify(): d = .9; return modal(d, [1318.5, 2637], [.18, .1], [.35, .1]) * .7 + at([(.13, modal(.7, [1760, 3520], [.24, .1], [.35, .1]) * .7)], d)
def type(): d = 1.3; return at([(.0 + .085 * i + .02 * R.random(), click() * (.3 + .3 * R.random())) for i in range(13)], d)
def vhs(d=1.6): q = t(d); return fades(bp(noise(d), 300, 3800) * .10 + sw(np.full(n(d), 100.)) * .05 + pad(glitch(.3) * .6, d), .005, .7)
def ecg(): d = .16; return np.sin(2 * np.pi * 988 * t(d)) * fades(np.ones(n(d)), .004, .03) * .22
def flatline(d=6.0): return np.sin(2 * np.pi * 988 * t(d)) * fades(np.ones(n(d)), .01, .4) * .16
def tone(d=1.2): return np.sin(2 * np.pi * 425 * t(d)) * fades(np.ones(n(d)), .01, .1) * .08
def dissolve(d=4.2): q = t(d) / d; x = sum(at([(k, modal(.6, [f, f * 2.76], [.16, .06], [.2, .1]))], d) for k, f in zip(np.sort(R.random(70)) * (d - .7), 900 + 3600 * R.random(70))); return x * .45 * (.3 + q) + bp(noise(d), 600, 7000) * .22 * q ** 1.4 * np.minimum(1, (1 - q) * 6) + riser(d) * .5
def whiteout(d=3.4): q = t(d); return (modal(d, [880, 1318, 1760, 2637], [1.4, 1.2, 1, .8], [.10, .09, .07, .05], .02) + hp(noise(d), 2500) * env(d, .01, .5) * .16 + hit(d) * .5)
def music_box(notes, d, step_=.42):
    return at([(i * step_, modal(1.9, [f, f * 2.0, f * 3.01, f * 5.4], [.8, .45, .25, .08], [.30, .10, .06, .04], .001)) for i, f in enumerate(notes) if f], d)
def rain(d, tone=5200, drops=1.0):
    """stereo rain bed: broadband wash plus individual drop impacts"""
    o = []
    for ch in range(2):
        w = hp(noise(d), 500) * .5; w = lp(w, tone) * (1 + .22 * np.interp(np.arange(n(d)), np.linspace(0, n(d), int(d * 1.3) + 2), R.standard_normal(int(d * 1.3) + 2)))
        k = np.zeros(n(d)); i = R.integers(0, n(d), int(d * 230 * drops)); k[i] = R.random(len(i)) ** 3 * 9; o.append(w * .30 + bp(k, 900, 5200) * .55)
    return np.stack(o, 1) * .32
def ir(d, bright=5000, seed=1, pre=.008):
    r = np.random.default_rng(seed); m = n(d * 1.2); q = np.arange(m) / SR; x = r.standard_normal((m, 2)) * np.exp(-6.9 * q / d)[:, None]; x = lp(x, bright); x[:n(pre)] = 0; return x / np.sqrt((x ** 2).sum(0))
def verb(x, h): x = x if x.ndim == 2 else np.stack([x, x], 1); return np.stack([fftconvolve(x[:, c], h[:, c]) for c in (0, 1)], 1)
def pan(x, p, itd=True):
    """p -1..1 constant-power pan with a small inter-aural delay for headphone localisation"""
    a = (p + 1) * np.pi / 4; L, Rr = x * np.cos(a) * 1.2, x * np.sin(a) * 1.2; k = int(abs(p) * .00045 * SR) if itd else 0
    if k: far = R; (L, Rr) = (np.concatenate([np.zeros(k), L[:-k]]), Rr) if p > 0 else (L, np.concatenate([np.zeros(k), Rr[:-k]]))
    return np.stack([L, Rr], 1)
