"""Original score, sound effects and voice processing - everything synthesised here, no samples.
Output: build/mix.wav (48 kHz stereo)"""
import json, math, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, lfilter
from scipy.linalg import solve_toeplitz
from concurrent.futures import ThreadPoolExecutor
SR = 48000; R = np.random.default_rng(7)
TL = json.load(open("timeline.json")); A = {s["id"]: s["start"] for s in TL}; D = {s["id"]: s["d"] for s in TL}
LN = {l["key"]: (s["start"] + l["a"], s["start"] + l["b"]) for s in TL for l in s["l"]}
END = TL[-1]["start"] + TL[-1]["d"]; N = int(END * SR) + SR
bus = {k: np.zeros((N, 2), np.float32) for k in ("music", "sfx", "voice", "amb", "wet", "bigwet")}
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x, axis=0)
def env(n, a, r):
    e = np.ones(n); a = min(int(a * SR), n); r = min(int(r * SR), n); e[:a] *= np.linspace(0, 1, a) ** 1.5; e[n - r:] *= np.linspace(1, 0, r) ** 1.5; return e
def put(b, x, t, g=1, pan=0, wet=0, big=0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if x.ndim == 1: x = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * 1.2
    n = min(len(x), N - i)
    if n <= 0: return
    y = (x[:n] * g).astype(np.float32); bus[b][i:i + n] += y
    if wet: bus["wet"][i:i + n] += y * wet
    if big: bus["bigwet"][i:i + n] += y * big
noise = lambda d: R.standard_normal(int(d * SR))
def lfo(n, f, s=0): # smooth random -1..1
    k = max(4, int(n / SR * f) + 4); p = np.random.default_rng(s).uniform(-1, 1, k); return np.interp(np.arange(n) / SR * f, np.arange(k), p)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ------------------------------------------------------------------ instruments
def saw(f, d, det=.004, v=3, vib=0):
    t = T(d); y = np.zeros(len(t))
    for i in range(v):
        ff = f * (1 + det * (i - (v - 1) / 2)); ph = ff * t + R.random() + vib * np.sin(2 * np.pi * 5.3 * t + i) / 60
        for h in range(1, min(14, int(9000 / ff) + 1)): y += np.sin(2 * np.pi * h * ph) / h ** 1.25
    return y / v
def strings(notes, d, a=1.2, r=1.5, hi=1800, trem=0):
    out = np.zeros((int(d * SR), 2)); t = T(d)
    for i, m in enumerate(notes):
        y = saw(hz(m), d, .006, 3, .12)
        if trem: y *= .55 + .45 * np.sin(2 * np.pi * trem * t + i)
        p = (i / (max(len(notes) - 1, 1))) * 1.2 - .6; out[:, 0] += y * (1 - max(p, 0)); out[:, 1] += y * (1 + min(p, 0))
    return filt(out, hi=hi) * env(len(t), a, r)[:, None] / len(notes) ** .7 * .35
def drone(m, d, a=2, r=2, hi=260):
    y = saw(hz(m), d, .01, 4); y = filt(y, hi=hi) * (1 + .3 * lfo(len(y), .4, int(m))); z = np.sin(2 * np.pi * hz(m - 12) * T(d)) * .7
    return np.stack([y + z, np.roll(y, 700) + z], 1) * env(len(y), a, r)[:, None] * .5
def choir(notes, d, a=1.5, r=2):
    out = np.zeros((int(d * SR), 2))
    for i, m in enumerate(notes):
        y = saw(hz(m), d, .008, 4, .3); f = sum(filt(y, c * .88, c * 1.12) * g for c, g in ((420, 1), (820, .5), (2600, .12)))
        out += np.stack([f, np.roll(f, 900 + i * 200)], 1)
    return out * env(len(out), a, r)[:, None] * .7
def mbox(m, d=2.2):
    t = T(d); f = hz(m); return sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, g, q in ((1, 1, 2.2), (2.01, .35, 4), (3.98, .28, 7), (6.7, .14, 14))) * env(len(t), .001, .3) * .3
def piano(m, d=4):
    t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (.7 + k * .5)) / k ** 1.3 for k in range(1, 9)) * env(len(t), .003, .5) * .3
def boom(d=2.5, f0=95, f1=32):
    t = T(d); ph = np.cumsum(f1 + (f0 - f1) * np.exp(-t * 14)) / SR
    return (np.sin(2 * np.pi * ph) * np.exp(-t * 2.6) + filt(noise(d), hi=300) * np.exp(-t * 9) * 1.2) * env(len(t), .001, .3)
def stinger(notes=(50, 56, 61, 62, 67, 73, 74, 79), d=3):
    s = strings(notes, d, .01, 2.2, 5200, 13) * 2.4; b = boom(d); return s * np.exp(-T(d) * .9)[:, None] + b[:, None] * .8
def riser(d, lo=45, hi_=78):
    t = T(d); k = (t / d) ** 2; y = 0
    for i in range(6): y = y + np.sin(2 * np.pi * np.cumsum(hz(lo + i * 6.2 + (hi_ - lo) * k * (.6 + .08 * i))) / SR) * .16
    n = filt(noise(d), 600, 5000) * .3; return (y + n) * k * env(len(t), .1, .03)
# ------------------------------------------------------------------ effects
def wind(d, s=1, lo=180, hi=900):
    n = int(d * SR); out = []
    for c in (0, 1):
        x = noise(d); a = filt(x, lo, hi) * (.45 + .55 * lfo(n, .35, s + c * 50)) ; w = filt(x, hi * .8, hi * 1.15, 2) * np.clip(lfo(n, .5, s + 9 + c), 0, 1) ** 2 * 1.4; out.append(a + w)
    return np.stack(out, 1) * env(n, 1, 1)[:, None] * .5
def crickets(d):
    n = int(d * SR); t = T(d); y = np.zeros((n, 2))
    for f, r, p, c in ((4300, 2.1, .2, .8), (4750, 1.6, -.5, .6), (3900, 1.2, .6, .5)):
        ch = (np.sin(2 * np.pi * r * t + f) > .35) * (np.sin(2 * np.pi * 34 * t) * .5 + .5); q = np.sin(2 * np.pi * f * t) * ch * c; y += np.stack([q * (1 - p), q * (1 + p)], 1)
    return y * env(n, .8, .8)[:, None] * .05
def owl():
    def h(f, d): t = T(d); return (np.sin(2 * np.pi * np.cumsum(f * (1 + .04 * np.sin(np.pi * t / d))) / SR) + .2 * filt(noise(d), 300, 700)) * np.sin(np.pi * t / d) ** .7
    return np.concatenate([h(400, .22), np.zeros(6000), h(390, .16), np.zeros(3500), h(385, .6)]) * .4
def step(kind="wood", s=1):
    d = .45; t = T(d); n = noise(d)
    if kind == "leaf": return (filt(n, 1400, 6500) * np.exp(-t * 26) * (.6 + .4 * R.random(len(t))) + filt(n, hi=220) * np.exp(-t * 40) * 2) * .6 * s
    f = R.uniform(82, 100); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 24) * 1.4 + filt(n, 250, 1500) * np.exp(-t * 60) * 1.4 + np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 38) * .4) * s
def creak(d, f0=70, f1=130, s=3):
    n = int(d * SR); f = np.interp(np.arange(n), [0, n * .3, n * .7, n], [f0, f1, f0 * 1.2, f1 * 1.4]) * (1 + .35 * lfo(n, 6, s)); ph = np.cumsum(f) / SR; p = np.zeros(n); i = np.where(np.diff(np.floor(ph)) > 0)[0]; p[i] = R.uniform(.5, 1, len(i))
    y = sum(filt(p, c * .94, c * 1.06) * g for c, g in ((520, 1), (1130, .9), (1870, .6), (2900, .35))); y *= np.clip(.55 + .6 * lfo(n, 4, s + 1), .05, 1.2); return y * env(n, .1, .25) * 9
def slam():
    d = 2.2; t = T(d); y = boom(d, 130, 40) * 1.6 + filt(noise(d), 120, 2200) * np.exp(-t * 18) * 2.2
    for k in (.09, .17): i = int(k * SR); m = len(t) - i; y[i:] += filt(noise(d), 600, 3500)[:m] * np.exp(-t[:m] * 45) * .6
    return y
def thunder(d=5):
    t = T(d); y = filt(noise(d), hi=170) * (np.exp(-t * .8)) * (1 + .8 * lfo(len(t), 7, 4)) * 5 + filt(noise(d), 500, 5000) * np.exp(-t * 11) * 1.6; return np.stack([y, np.roll(y, 1500)], 1) * env(len(t), .004, 1.5)[:, None] * .6
def whoosh(d=1, up=1):
    n = int(d * SR); k = np.linspace(0, 1, n); x = noise(d); e = np.sin(np.pi * k ** (1.6 if up else .5)) ** 2; return (filt(x, 300, 1200) * (1 - k) + filt(x, 1000, 4500) * k) * e * .9
def heart(bpm, d, grow=(1, 1)):
    y = np.zeros(int(d * SR) + SR); t = 0
    while t < d:
        g = grow[0] + (grow[1] - grow[0]) * t / d
        for o, q in ((0, 1), (.26 * 60 / bpm * 1.3, .7)):
            u = T(.32); b = np.sin(2 * np.pi * np.cumsum(38 + 45 * np.exp(-u * 30)) / SR) * np.exp(-u * 14) * q * g; i = int((t + o) * SR)
            if i + len(b) < len(y): y[i:i + len(b)] += b
        t += 60 / (bpm * (1 + .35 * t / d * (grow[1] > grow[0])))
    return y * 1.5
def flutter(d=2.4):
    t = T(d); return filt(noise(d), 500, 3000) * (np.sin(2 * np.pi * (13 + 2 * np.sin(t * 3)) * t) > .1) * env(len(t), .3, 1) * .35 + sum(np.sin(2 * np.pi * (6200 + 900 * np.sin(40 * t)) * t) * np.exp(-((t - c) * 26) ** 2) for c in (.5, .8, 1.5)) * .05
def glass():
    d = 2.4; t = T(d); y = filt(noise(d), 2500, 12000) * np.exp(-t * 9) * 1.6
    for _ in range(70):
        s = R.exponential(.45); f = R.uniform(2200, 9500); i = int(s * SR)
        if i < len(t) - 100: u = t[:len(t) - i]; y[i:] += np.sin(2 * np.pi * f * u) * np.exp(-u * R.uniform(14, 40)) * R.uniform(.05, .3)
    return y
def bird(f, n):
    return np.concatenate([np.concatenate([np.sin(2 * np.pi * np.cumsum(f * (1 + .18 * np.sin(np.linspace(0, R.uniform(3, 7), 3600)))) / SR) * np.hanning(3600), np.zeros(int(R.uniform(1200, 5000)))]) for _ in range(n)]) * .14
def buzz(): t = T(.42); return (np.sign(np.sin(2 * np.pi * 165 * t)) * .3 + np.sin(2 * np.pi * 165 * t)) * env(len(t), .02, .05) * .3
def pant(d, rate=2.6, s=5):
    n = int(d * SR); t = T(d); c = np.sin(2 * np.pi * rate * t); x = noise(d); return (filt(x, 700, 2200) * np.clip(c, 0, 1) ** 1.5 + filt(x, 1500, 4200) * np.clip(-c, 0, 1) ** 1.5 * .55) * env(n, .2, .3) * .35
# ------------------------------------------------------------------ voices
def load(k):
    x, sr = sf.read(f"build/lines/{k}.wav"); return resample_poly(x, 2, 1)
def shift(x, st): # simple resample pitch (also stretches) used for layered monster voice
    r = 2 ** (st / 12); return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
def whisper(x): # LPC: keep the vocal-tract filter, replace the voice source by breath noise
    y = resample_poly(x, 1, 2); f, h, o = 720, 180, 26; w = np.hanning(f); out = np.zeros(len(y) + f)
    for i in range(0, len(y) - f, h):
        s = y[i:i + f] * w; r = np.correlate(s, s, "full")[f - 1:f + o]
        if r[0] < 1e-5: continue
        r[0] *= 1.0005; a = solve_toeplitz(r[:-1], r[1:]); g = math.sqrt(max(r[0] - a @ r[1:], 1e-9) / f); e = R.standard_normal(f) * g
        out[i:i + f] += lfilter([1], np.concatenate([[1], -a]), e) * w
    out = resample_poly(out, 2, 1); out = filt(out, lo=350); return out / (np.abs(out).max() + 1e-9) * .8
inside = {"door_slam", "door_pull", "steps", "rahul_who", "sameer_gone", "diary_find", "diary_read", "diary_game", "blackout", "run_go", "run1", "same1", "alone"}
loud = {"run_go_0": 1.15, "baba_stop_0": 1.1, "door_slam_0": 1.08, "steps_0": .8, "rahul_who_0": .92, "diary_read_0": .92, "diary_game_0": .92}
for s in TL:
    for l in s["l"]:
        k = l["key"]; t = s["start"] + l["a"]; x = load(k); x = filt(x, lo=80); x = np.tanh(x * 1.5) * .72 * loud.get(k, 1)
        pan = {"sameer": .12, "aman": -.12}.get(l["who"], 0)
        if l["who"] == "house":
            w = whisper(x); lo = shift(np.interp(np.linspace(0, len(x) - 1, int(len(x) * .794)), np.arange(len(x)), x), -4)[:len(x)]; lo = np.pad(lo, (0, max(0, len(x) - len(lo)))); final = k == "black_0"
            y = (x * (.55 if final else .6) + lo * (.35 if final else .55) + np.pad(w, (0, max(0, len(x) - len(w))))[:len(x)] * (1.15 if final else .8))
            st = np.stack([y + np.roll(w[:len(x)] if len(w) >= len(x) else np.pad(w, (0, len(x) - len(w))), 900) * .4, y + np.roll(lo, 500) * .2], 1); put("voice", st, t, .85, big=.3); 
            put("voice", np.stack([np.zeros(len(w)), w], 1), t + .21, .22)
        elif l["who"] == "girl": w = whisper(x); put("voice", x, t, .75, .3, big=.35); put("voice", w, t + .02, .55, -.3, big=.2)
        elif l["who"] == "narrator": put("voice", x, t, .95, 0, big=.12)
        elif s["id"] in ("flashback", "diary_game"): put("voice", x, t, .95, 0, wet=.3)
        else: put("voice", x, t, 1, pan, wet=.2 if s["id"] in inside else .06)
# ------------------------------------------------------------------ ambience
def span(a, b): return A[a], A[b] + D[b] - A[a]
t0, d = span("open", "react"); put("amb", wind(d, 3), t0, .28); put("amb", crickets(d - 8), t0 + 1, .8)
t0, d = span("door_open", "girl_behind"); put("amb", wind(d, 8, 110, 420), t0, .26)
t0, d = span("escape", "outside"); put("amb", wind(d, 12, 200, 1100), t0 + 3.6, .4)
t0, d = span("morning", "realise"); put("amb", wind(d, 15, 150, 500), t0, .1)
for t in (1.2, 27.5, 46): put("sfx", owl(), t, .3, R.uniform(-.7, .7), big=.5)
t0 = A["morning"]
for i in range(11): put("sfx", bird(R.uniform(2600, 4300), R.integers(2, 6)), t0 + .5 + i * .95 + R.random() * .4, .45, R.uniform(-.8, .8), wet=.4)
t0, d = span("diary_find", "diary_game"); n = int(d * SR); cr = np.zeros(n); i = R.integers(0, n - 400, int(d * 9)); cr[i] = R.uniform(-1, 1, len(i)); put("amb", filt(cr, 700, 5000) * 3 + filt(noise(d), hi=130) * .5, t0, .25)
# ------------------------------------------------------------------ foley
for w, p, pan in (("s", .2, -.3), ("a", 1.7, 0), ("r", 3.1, .3)):
    k = 0
    while True:
        t = (math.pi / 2 + k * math.pi - p) / 6.2; k += 1
        if t > D["walk"]: break
        if t > 0: put("sfx", step("leaf"), A["walk"] + t, .22, pan)
    for k in range(9): put("sfx", step("leaf"), A["baba_pray"] + .3 + k * .5 + p * .1, .12 * (1 - k * .08), -.5)
    for k in range(4): put("sfx", step("leaf"), A["reveal"] + .1 + k * .5 + p * .1, .2, pan)
    for k in range(5): put("sfx", step("wood"), A["door_open"] + 2.4 + k * .5 + p * .13, .22, pan, wet=.5)
put("sfx", creak(2.5, 45, 95), A["door_open"] + .65, .5, -.3, big=.4); put("sfx", creak(1.0, 80, 150, 9), A["door_slam"] + 1.0, .3, -.3, big=.3)
put("sfx", whoosh(.6), A["door_slam"] + 1.5, .5, -.3); put("sfx", slam(), A["door_slam"] + 2.0, 1.0, -.15, big=.6)
for i in range(5): put("sfx", whoosh(.35), A["door_slam"] + 3 + i * .1, .22, R.uniform(-.6, .6), wet=.4)
for i in range(6): put("sfx", step("wood", 1.2), A["door_pull"] + .12 + i * .48, .45, -.2, wet=.4); put("sfx", creak(.25, 90, 160, i), A["door_pull"] + .1 + i * .48, .22, -.2)
ds = D["steps"]
for t in (.35, 1.05, 1.75, 2.45, ds - 1.3, ds - .6): put("sfx", filt(step("wood", 2.4), hi=520), A["steps"] + t, 1.0, R.uniform(-.4, .5), big=.55); put("sfx", creak(.3, 60, 110, int(t * 9)), A["steps"] + t + .08, .14, .2, big=.3)
for t in (.5, 1.3, 2.1, 2.9): put("sfx", step("wood", 2), A["stairs"] + t, .9, .5 - t * .2, big=.5)
for sh, sp, rate in (("run1", 1.45, 13), ("escape", 1.45, 13.5)):
    dd = 3.7 if sh == "escape" else D[sh]; k = 0
    for ph0, pan in (((0, 0), (2, -.4), (4, .4)) if sh == "run1" else ((0, -.1),)):
        for k in range(40):
            t = (math.pi / 2 + k * math.pi + ph0) / rate
            if t < dd: put("sfx", step("wood", 1.1), A[sh] + t, .4, pan, wet=.35)
for k in range(7): put("sfx", step("wood"), A["same1"] + .05 + k * .13, .38, -.4 + k * .1, wet=.3)
put("sfx", slam(), A["same1"] - .05, .6, -.5, wet=.5)
for i, q in enumerate((0, 1.15, 2.25, 3.35, 4.4, 5.5)):
    put("sfx", whoosh(.4), A["montage"] + q - .25, .45); 
    if i % 2: put("sfx", slam(), A["montage"] + q - .03, .6, -.4, wet=.5)
    for k in range(8 - i): put("sfx", step("wood"), A["montage"] + q + .1 + k * .24 / 2 * 1.15, .35, R.uniform(-.3, .3), wet=.3)
for sh, off, dd in (("run1", 0, D["run1"]), ("same1", 0, D["same1"]), ("montage", 0, D["montage"]), ("alone", 0, 4), ("escape", 0, 3.7), ("outside", 0, 5.6)): put("sfx", pant(dd, 2.4), A[sh] + off, .28, 0)
for k in range(15):
    t = (math.pi / 2 + k * math.pi) / 13.5
    if t < 3.2: put("sfx", step("leaf", 1.5), A["outside"] + t, .5)
put("sfx", glass(), A["escape"] + 3.68, .75, 0, big=.35); put("sfx", whoosh(1.4), A["escape"] + 3.8, .5)
for sh, ts, g in (("title", (.55, 3.6), 1), ("reveal", (2.6, 6.1), .95), ("react", (LN["react_1"][0] - A["react"] - .3,), .6)):
    for t in ts: put("sfx", thunder(), A[sh] + t + .05, g * .75)
for t, g in ((A["title"] + .3, .7), (A["open"] + 3, .5), (A["reveal"] + 2.7, 1), (A["reveal"] + 5, .7)): put("sfx", flutter(), t, g, R.uniform(-.5, .5), wet=.3)
put("sfx", whoosh(1.8), A["girl_vanish"] + .4, .8, 0, big=.6)
put("sfx", whoosh(.5), A["diary_find"] + 1.0, .25); put("sfx", step("leaf", .8), A["diary_read"] + .2, .5); put("sfx", step("leaf", .8), A["diary_game"] + .05, .6)
for i in range(6): put("sfx", whoosh(.3, 0), A["blackout"] + .45 + i * .12, .4, R.uniform(-.7, .7), wet=.3)
put("sfx", boom(), A["blackout"] + 1.3, .9, big=.4)
b0 = A["phone"] - 1.2
for t in (0, .55, 1.6): put("sfx", buzz(), b0 + t, .8, .1)
put("sfx", mbox(88, 1.2), b0 + .02, .5); put("sfx", mbox(95, 1.2), b0 + .16, .5)
for t in (4.5, 6.2): z = noise(.25); put("sfx", np.sign(filt(z, 200, 3000)) * .3 * env(len(z), .001, .02), A["photo"] + t, .45)
sh = A["shadow"]; put("sfx", creak(1.2, 40, 70, 5), sh + 4.6, .3, .4, wet=.4)
# whispers crawling through the house
import os
wl = [whisper(filt(load(k), lo=80)) for k in ("girl_behind_0", "black_0", "voice_0")]
for t, i, g, p in ((A["door_open"] + 3.2, 0, .2, .7), (A["stairs"] + .3, 1, .28, -.8), (A["hall_girl"] + .8, 0, .32, .8), (A["girl_turn"] + 1.2, 2, .26, -.7), (A["girl_turn"] + 2.6, 0, .32, .7), (A["diary_game"] + 3.8, 1, .25, .8), (A["blackout"] + 1.5, 0, .3, -.8), (A["alone"] + 2.9, 0, .3, .8), (A["photo"] + 4.2, 0, .34, .7), (sh + 1.8, 2, .24, -.8), (sh + 3.6, 0, .34, .8), (A["end"] + 4.8, 0, .4, 0)): put("sfx", wl[i], t, g, p, big=.6)
# heartbeats
for t, bpm, d, g in ((A["rahul_who"], 78, 3, (.5, .8)), (A["girl_turn"], 84, 6, (.6, 1.2)), (A["blackout"] + 1.6, 92, 3, (.7, 1)), (A["alone"], 100, 9.4, (.6, 1.1)), (A["photo"] + 1.5, 70, 5.5, (.5, 1)), (A["realise"], 88, 3.8, (.8, 1)), (sh, 80, 6.7, (.8, 1.6)), (A["black"] + .2, 46, 5.4, (.7, .7))): put("sfx", heart(bpm, d, g), t, .62)
# ------------------------------------------------------------------ score (D minor, lullaby motif of the little girl)
LULL = [(74, 0), (77, .5), (76, 1), (74, 1.5), (69, 2), (70, 3), (74, 3.5), (73, 4), (74, 5), (69, 6), (65, 6.5), (68, 7), (69, 8)]
def lull(t, beat=.62, g=.3, tr=0, n=13, det=0):
    for m, b in LULL[:n]: put("music", mbox(m + tr + det * R.uniform(-1, 1)), t + b * beat, g, R.uniform(-.3, .3), big=.5)
M = lambda x, t, g, big=.25: put("music", x, t, g, big=big)
M(drone(38, D["open"] + D["title"] + 1, 2.5, 2), 0, .5); lull(1.0, .7, .24); M(choir((50, 57, 62), 6, 2, 2), 3.5, .3); M(riser(1.6), A["title"] - 1.05, .5); M(stinger(), A["title"] + .55, .62); M(strings((50, 57, 62, 65, 69), 4.8, .3, 2, 2600), A["title"] + .7, .8)
t = A["walk"]
for i, ch in enumerate(((50, 57, 62, 65), (46, 53, 58, 65), (43, 50, 58, 62), (45, 52, 57, 61))): M(strings(ch, 3.8, 1, 1.4, 1100), t + i * 3.15, .5)
lull(t + .4, .8, .15, 0)
t0, d = span("baba_stop", "baba_pray"); M(drone(38, d, 1, 2), t0, .5); M(strings((62, 63, 69), d, 3, 2.5, 1500, 6), t0 + .5, .26); M(boom(), t0 + .1, .5)
for k, (m, b) in enumerate(((62, 5.2), (63, 6), (57, 7), (62, 10), (65, 10.8), (61, 11.6))): M(piano(m), t0 + b, .28, .4)
t = A["reveal"]; M(riser(2.6), t, .42); M(stinger((38, 50, 57, 62, 63, 69, 74)), t + 2.6, .6); M(choir((50, 57, 62, 65, 68), 5.8, .4, 2.5), t + 2.6, .62); M(strings((38, 45, 50, 53, 57), 6, .5, 2, 1500), t + 2.6, .7); M(drone(38, D["reveal"] + D["react"], 1, 2), t, .5); M(strings((74, 75), D["react"], 2, 2, 3200, 7), A["react"], .15); lull(A["react"] + 1, .9, .12)
t0, d = span("door_open", "stairs"); M(drone(33, d, 1.5, 2), t0, .62); M(strings((68, 69, 75), 6, 3, 2, 2400, 5), t0, .2); M(stinger(), A["door_slam"] + 2.0, .62); M(strings((57, 58, 64), 8, 2, 2.5, 1500, 8), A["door_slam"] + 3.5, .24); M(strings((81, 82, 87), D["steps"] + 4, 2, 2, 5000, 9), A["steps"], .15)
for k in range(5): M(piano(33 + (k % 2)), A["steps"] + .3 + k * 1.9, .42, .4)
t0, d = span("hall_girl", "sameer_gone"); M(drone(38, d, .5, 1.5), t0, .55); lull(t0 + 1.2, .74, .32); lull(A["girl_turn"] + .2, .72, .3, 0, 9, .25); M(strings((61, 62, 68, 74), 4.6, 3.2, .3, 4500, 10), A["girl_turn"] + 1, .42); M(stinger(), A["girl_turn"] + 4.75, .85); M(stinger((62, 63, 68, 69, 80, 81, 86, 87), 3), A["girl_vanish"] + .15, .55)
t0, d = span("diary_find", "diary_game"); M(drone(38, d, 1, 1), t0, .42)
for k, (m, b) in enumerate(((50, 1), (57, 2), (62, 3), (65, 4), (61, 6), (58, 8), (57, 10), (55, 12), (53, 14), (52, 16), (50, 18), (49, 20))): M(piano(m), t0 + b * 1.02, .3, .45)
lull(A["flashback"], .66, .3, 0, 9); M(choir((50, 53, 57), D["flashback"], 1, 1.5), A["flashback"], .4); M(strings((56, 62, 63), D["diary_game"], 3, .2, 3000, 8), A["diary_game"], .4); M(riser(2.8), A["diary_game"] + D["diary_game"] - 2.3, .5)
t = A["voice"]; M(drone(26, D["voice"] + .5, .5, .5, 400), t, .95); M(choir((38, 44, 50, 51), D["voice"], 1, .4), t, .9); M(stinger((38, 44, 50, 51, 56), 4), t + .5, .7); M(riser(1.6), t + D["voice"] - 1.6, .7)
# chase ostinato, 150 bpm sixteenths
t0, d = span("run_go", "montage"); st = 60 / 150 / 4; pat = [50, 50, 51, 50, 56, 50, 51, 50, 57, 56, 51, 50, 49, 50, 53, 51]; ost = {}
M(stinger(), t0 + .35, .7); k = 0; T1 = t0 + 1.3
def stac(m):
    if m not in ost: ost[m] = filt(saw(hz(m), .16, .008, 3), hi=2600) * np.exp(-T(.16) * 14) * env(int(.16 * SR), .004, .03) * .8
    return ost[m]
while T1 + k * st < t0 + d - .1:
    t = T1 + k * st; up = 1 if t > A["montage"] else 0; lv = .55 if A["same1"] + 1.0 < t < A["montage"] else 1; m = pat[k % 16] + up * (1 + int((t - A["montage"]) / 1.6))
    M(stac(m), t, .5 * lv, .1); M(stac(m - 12), t, .5 * lv, .1)
    if k % 4 == 0: M(boom(.5, 110, 45), t, .42 * lv, .1)
    if k % 8 == 4: M(filt(noise(.18), 900, 6000) * np.exp(-T(.18) * 26), t, .28 * lv, .2)
    if k % 16 == 0: M(strings((38, 50, 56 + up), 1.6, .02, .5, 1700), t, .5 * lv)
    k += 1
M(riser(5.5), A["montage"] + D["montage"] - 5.5, .6)
t0, d = span("alone", "girl_behind"); M(boom(3), t0, .8); M(drone(33, d, .3, 1), t0, .6); M(strings((80, 81), d, 3, 1, 5000, 6), t0, .15); lull(A["girl_behind"] - .4, .7, .3, 0, 8, .4); M(stinger(), LN["girl_behind_0"][1] + .15, .8)
t0 = A["escape"]; k = 0
while k * st < 3.6:
    m = pat[k % 16] + 3 + int(k * st); M(stac(m), t0 + k * st, .55, .1); M(stac(m - 12), t0 + k * st, .5, .1)
    if k % 4 == 0: M(boom(.5, 110, 45), t0 + k * st, .5, .1)
    k += 1
M(riser(3.6), t0, .7); M(strings((50, 57, 62, 65, 69, 74), 5, .05, 3, 3200), t0 + 3.7, .8); M(drone(38, 7.5, .3, 3), t0 + 3.7, .5); M(strings((62, 65, 69), 4, 1, 2.5, 1500), A["outside"] + 2, .45); M(piano(38), A["outside"] + 4.4, .5, .5)
t0 = A["morning"]
for i, ch in enumerate(((50, 57, 62, 66), (55, 59, 62, 67), (50, 57, 62, 65))): M(strings(ch, 4.6, 1.6, 2, 1300), t0 + .2 + i * 3, .5)
for m, b in ((74, 1), (78, 1.8), (81, 2.6), (79, 4), (78, 5), (74, 6), (70, 7)): M(piano(m), t0 + b, .22, .5)
t0, d = span("phone", "realise"); M(drone(38, d, 2, 1), t0, .5); M(strings((62, 63, 68), d - 2, 5, .5, 2800, 7), t0 + 2, .32); lull(A["photo"] + .6, .7, .3, 0, 9, .3); M(stinger((50, 51, 56, 62, 63)), A["photo"] + 4.45, .6)
M(strings((38, 44, 50), 7, 3, .02, 900), sh, .7); M(strings((74, 75, 80, 81, 86, 87), 6.7, 5.5, .02, 6500, 11), sh, .75); M(riser(4.5), sh + 2.22, .9); M(drone(26, 6.7, 3, .02, 400), sh, .9)
M(boom(3), A["black"] + LN["black_0"][1] - A["black"] + .35, .9, .6); M(stinger((38, 44, 50, 51, 56, 62), 3.5), LN["black_0"][1] + .4, .5)
t = A["end"]; lull(t + .3, .62, .42); M(drone(38, D["end"], .5, 2), t, .5); M(choir((50, 57, 62, 65), D["end"], 1.5, 2), t, .42); M(mbox(62, 3), t + 6.2, .4)
# ------------------------------------------------------------------ mix
# the picture cuts to black: hard silence right after the shadow
cut = int((A["black"] - .3) * SR); g = np.ones(N, np.float32); g[cut:cut + int(1.0 * SR)] = 0.0; g[cut - 400:cut] = np.linspace(1, 0, 400); e_ = cut + int(1.0 * SR); g[e_:e_ + 4800] = np.linspace(0, 1, 4800)
def ir(d, hi, seed): r = np.random.default_rng(seed); n = int(d * SR); x = r.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / d)[:, None]; x[:300] *= np.linspace(0, 1, 300)[:, None]; x = filt(filt(x, hi=hi), lo=160); return x / np.sqrt((x ** 2).sum(0))
def rev(x, h): return np.stack([fftconvolve(x[:, c], h[:, c])[:N] for c in (0, 1)], 1)
with ThreadPoolExecutor(2) as ex: w1, w2 = ex.map(lambda a: rev(*a), ((bus["wet"], ir(1.3, 4200, 1)), (bus["bigwet"], ir(3.6, 3400, 2))))
v = np.abs(bus["voice"]).max(1); q = int(.02 * SR); ve = np.maximum.reduceat(v, np.arange(0, N, q)); s = 0; o = np.zeros(len(ve))
for i, z in enumerate(ve): s = z if z > s else s * .955; o[i] = s
duck = 1 - .7 * np.clip(np.interp(np.arange(N), np.arange(len(o)) * q, o) * 3, 0, 1)
for k in bus: print(k, "peak", round(float(np.abs(bus[k]).max()), 2), "rms", round(float(np.sqrt((bus[k] ** 2).mean())), 4))
mix = (bus["music"] * .62 + w2 * .5) * duck[:, None] + (bus["sfx"] * .8 + bus["amb"] + w1 * .7) * (.2 + .8 * duck)[:, None] + bus["voice"] * 1.25
mix *= g[:, None]; mix = np.tanh(mix * 1.05) ; mix = mix[:int(END * SR)]; sf.write("build/mix.wav", mix / max(1, np.abs(mix).max()) * .97, SR, subtype="PCM_24"); np.save("build/voice.npy", (bus["voice"][:int(END*SR)]).astype(np.float16))
