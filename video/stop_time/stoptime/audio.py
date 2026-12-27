"""Original orchestral score (MIDI -> fluidsynth), sound design (numpy synthesis), dialogue and final mix.

  python -m stoptime.audio   -> build/mix.wav
"""
import json
import os
import subprocess
import numpy as np
import mido
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample
from .script import LINES, DURATION

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(HERE, "build"); SR = 48000; N = int(DURATION * SR); rng = np.random.default_rng(1)
SF2 = os.environ.get("SOUNDFONT", "/usr/share/sounds/sf2/FluidR3_GM.sf2")


# ------------------------------------------------------------------ score (1 beat = 1 second)
def score(path):
    mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); ev = [(0, mido.MetaMessage("set_tempo", tempo=1000000))]
    P = dict(strings=(0, 48, 64, 95), celesta=(1, 8, 84, 80), harp=(2, 46, 44, 88), choir=(3, 52, 64, 72), flute=(4, 73, 76, 84), horn=(5, 60, 50, 92), cello=(6, 42, 70, 96), pizz=(7, 45, 58, 88), timp=(8, 47, 64, 105), piano=(10, 0, 60, 98), trem=(11, 44, 64, 80), brass=(12, 61, 64, 86), taiko=(13, 116, 64, 100), bass=(14, 43, 64, 96), violin=(15, 40, 58, 84))
    for c, p, pan, vol in P.values(): ev += [(0, mido.Message("program_change", channel=c, program=p)), (0, mido.Message("control_change", channel=c, control=10, value=pan)), (0, mido.Message("control_change", channel=c, control=7, value=vol)), (0, mido.Message("control_change", channel=c, control=91, value=70))]
    def n(i, t, d, p, v): c = P[i][0]; ev.append((t, mido.Message("note_on", channel=c, note=p, velocity=int(max(1, min(127, v)))))); ev.append((t + d - .01, mido.Message("note_off", channel=c, note=p)))
    def ch(i, t, d, ps, v): [n(i, t, d, p, v) for p in ps]
    def swell(i, t0, t1, a, b): [ev.append((t0 + (t1 - t0) * k / 24, mido.Message("control_change", channel=P[i][0], control=11, value=int(a + (b - a) * k / 24)))) for k in range(25)]
    Dm, Bb, F, C, Gm, A = (50, 57, 62, 65), (46, 53, 58, 62), (41, 53, 57, 60), (48, 52, 55, 60), (43, 50, 55, 58), (45, 52, 57, 61)
    theme = [(0, 1, 74), (1, .5, 77), (1.5, 1.5, 81), (3, 1, 79), (4, .5, 77), (4.5, 1.5, 76), (6, 1, 77), (7, .5, 74), (7.5, 1.5, 72), (9, 3, 74)]
    # 0-15 mystery
    for k, c in enumerate((Dm, Bb, F, C, Dm)): ch("strings", 3 * k, 3.1, c, 42 + 3 * k); [n("harp", 3 * k + j * .5, 1.2, c[j % 4] + 12 * (1 + j // 4), 46) for j in range(6)]
    for t, d, p in theme: n("celesta", 3 + t, d + .6, p + 12, 58)
    # 15-22 gathering magic
    for k, c in enumerate((Dm, Gm, Bb, A)): ch("trem", 15 + 1.75 * k, 1.8, [x + 12 for x in c], 48 + 10 * k); ch("choir", 15 + 1.75 * k, 1.8, c[1:], 44 + 12 * k); n("bass", 15 + 1.75 * k, 1.8, c[0] - 12, 60 + 8 * k)
    for j in range(56): n("harp", 15 + j * .125, .5, (62, 65, 69, 74, 77, 81, 86, 89)[j % 8] + (0 if j < 28 else 2 * (j % 2 == 0) * 0), 40 + j)
    for j in range(20): n("timp", 20 + j * .1, .15, 38, 25 + 4 * j)
    ch("brass", 22.3, 1.5, (38, 50, 57, 62, 65), 112); n("timp", 22.3, 2, 38, 120); n("taiko", 22.3, 2, 40, 120); ch("choir", 22.3, 2.6, (62, 65, 69, 74), 100)
    # 24-45 frozen wonder
    for k, c in enumerate((Dm, Bb, F, C, Dm, Bb, F)): t = 25 + 3 * k; ch("choir", t, 3.1, [x + 12 for x in c[1:]], 34 + (k > 1) * 10); (k > 0) and ch("strings", t, 3.1, [x + 12 for x in c], 30 + 3 * k); [n("harp", t + j * .375, 1.5, c[j % 4] + 24, 36 + (k > 1) * 8) for j in range(8)]
    for t, d, p in theme: n("celesta", 30 + t, d + 1., p + 12, 54); n("flute", 33 + t, d, p + 0, 62) if 33 + t < 45 else None
    # 45-60 delight
    for k in range(5):
        c = (F, C, Dm, Bb, F)[k]; t = 45 + 3 * k; [n("pizz", t + j * .375, .3, c[(0, 2, 1, 3, 2, 3, 1, 2)[j]] + 12, 66 + 10 * (j % 4 == 0)) for j in range(8)]; ch("strings", t, 3.1, [x + 12 for x in c], 48 + 7 * k); n("bass", t, 1.4, c[0], 60); n("bass", t + 1.5, 1.4, c[0], 54)
    for t, d, p in ((0, .75, 81), (.75, .75, 84), (1.5, 1.5, 86), (3, .75, 84), (3.75, .75, 81), (4.5, 1.5, 79), (6, .75, 77), (6.75, .75, 81), (7.5, 1.5, 84), (9, 1.5, 86), (10.5, 1.4, 89), (12, 2.8, 84)): n("flute", 45 + t, d, p, 74); n("violin", 45 + t, d, p - 12, 60 + 1.5 * t)
    for t, d, p in ((54, 1.5, 65), (55.5, 1.5, 69), (57, 3, 72)): n("horn", t, d, p, 84)
    ch("choir", 55, 4.8, (65, 69, 72, 77), 66); n("timp", 57, 2, 41, 90)
    # 60-74 danger
    t = 60.2; k = 0
    while t < 73.95:
        st = .30 - .10 * (t - 60) / 14; p = (38, 38, 41, 38, 39, 38, 43, 41)[k % 8]; v = 52 + 4 * (t - 60); n("cello", t, st, p + 12, v); n("bass", t, st, p, v - 6); (k % 4 == 0) and n("taiko", t, .5, 38, v - 4); (t > 67) and n("cello", t, st, p + 19, v - 10); t += st; k += 1
    for t0, c in ((63.5, (50, 56, 62, 65)), (67, (50, 57, 63, 66)), (70, (51, 58, 63, 69)), (72, (52, 58, 64, 70))): ch("trem", t0, 3. if t0 < 70 else 2., [x + 12 for x in c], 62 + 3 * (t0 - 63)); ch("brass", t0, .9, c, 70 + 4 * (t0 - 63))
    ch("brass", 74.0, .5, (38, 50, 56, 62, 68), 118); n("timp", 74.0, 1.5, 38, 122); n("taiko", 74., 1.5, 38, 122)
    # 75-90 the warning
    n("bass", 75.5, 14, 26, 60); ch("choir", 76, 7, (62, 65, 68), 34); ch("trem", 79.5, 6, (74, 77, 80), 30)
    for t, d, p in ((79.8, 2, 57), (81.8, 1.2, 56), (83, 2.4, 53), (85.6, 1.4, 50), (87, 1.4, 53), (88.4, 1.6, 57)): n("cello", t, d, p, 76)
    for t, c in ((85.5, Dm), (87.5, Bb), (88.8, A)): ch("strings", t, 2., c, 44); n("piano", t, 2, c[0], 50); n("piano", t + .5, 1.5, c[2] + 12, 46)
    # 90-105 heroic
    for k, c in enumerate((Dm, Bb, F, C, Dm)):
        t = 90 + 3 * k; v = 80 + 6 * k; ch("strings", t, 3.05, [x + 12 for x in c], v); ch("trem", t, 3.05, [x + 24 for x in c[1:]], v - 18); ch("brass", t, 2.9, c, v - 14); ch("choir", t, 3.05, [x + 12 for x in c[1:]], v - 6); n("bass", t, 3, c[0] - 12, v)
        [n("cello", t + j * .25, .24, c[j % 3] + 0, v - 8) for j in range(12)]; [n("taiko", t + q, .4, 38, v + 4) for q in (0, .75, 1.5, 2., 2.5)]; n("timp", t, 1.5, c[0], v + 8)
    for t, d, p in theme: n("horn", 90 + t, d, p - 12, 108); n("violin", 90 + t, d, p, 92); n("horn", 90 + t, d, p - 24, 88)
    for t, d, p in ((102, 1, 81), (103, .4, 86)): n("violin", t, d, p, 105); n("horn", t, d, p - 12, 110)
    ch("choir", 103.35, 1.6, (62, 69, 74, 77), 110); n("timp", 103.35, 2, 38, 118); n("taiko", 103.35, 2, 38, 118)
    # 105-120 emotional resolution in F major
    for k, (t, d, c) in enumerate(((106, 2.5, F), (108.5, 2.5, C), (111, 2, Bb), (113, 2, F), (115, 1.6, (43, 50, 55, 58)), (116.6, 1.2, C), (117.8, 2.2, F))):
        ch("strings", t, d + .1, [x + 12 for x in c], 46 + 4 * k); n("bass", t, d, c[0] - (12 if c[0] > 44 else 0), 46 + 3 * k); [n("piano", t + j * d / 5, 1.8, (c[0], c[1] + 12, c[2] + 12, c[3] + 12, c[2] + 24)[j], 56) for j in range(5)]
    for t, d, p in ((106, 1.2, 81), (107.2, .6, 84), (107.8, 1.4, 86), (109.2, .8, 84), (110, 1., 79), (111, 1, 81), (112, 1, 77), (113, 1.5, 81), (114.5, .5, 84), (115, 1.6, 86), (116.6, 1.2, 88), (117.8, 2.2, 89)): n("piano", t, d + .6, p, 70); (t >= 113) and n("violin", t, d, p, 60 + 4 * (t - 113))
    ch("choir", 115, 4.9, (65, 69, 72), 52); ch("horn", 117.8, 2.1, (53, 60, 65), 66); n("timp", 117.8, 2, 41, 70); [n("celesta", 118 + j * .16, 1.5, (77, 81, 84, 89, 93, 96)[j], 50) for j in range(6)]
    for i in ("trem", "choir"): swell(i, 15, 22, 60, 127)
    for i in ("strings", "choir", "trem", "brass"): swell(i, 90, 102, 88, 127)
    ev.sort(key=lambda e: e[0]); last = 0
    for t, m in ev: k = int(round(t * 960)); m = m.copy(time=max(0, k - last)); last = max(last, k); tr.append(m)
    mid.save(path)


# ------------------------------------------------------------------ synthesis helpers
T_ = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
    return x
def noise(d): return rng.standard_normal(int(d * SR))
class Bus:
    def __init__(s): s.x = np.zeros((N + 8 * SR, 2))
    def add(s, t, a, g=1., pan=0.):
        i = int(t * SR); a = np.asarray(a); a = np.stack([a * min(1, 1 - pan), a * min(1, 1 + pan)], 1) if a.ndim == 1 else a; j = min(len(s.x), i + len(a)); s.x[i:j] += a[:j - i] * g
def reverb(x, sec=2.2, wet=.25, hi=6000): t = T_(sec); ir = np.stack([filt(rng.standard_normal(len(t)), 200, hi) * np.exp(-t * 6.5 / sec) for _ in "LR"], 1); ir /= np.sqrt((ir ** 2).sum(0)); return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def tick(f=2600, d=.05): t = T_(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + .5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 260) + .4 * filt(noise(d), 3000) * np.exp(-t * 420)) * .6
def bell(f, d=2.5): t = T_(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 1.8), (2.76, .5, 3), (5.4, .25, 5), (8.93, .12, 8)))
def boom(d=3.5): t = T_(d); f = 34 + 70 * np.exp(-t * 7); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5) + .6 * filt(noise(d), None, 380) * np.exp(-t * 3.5) * 1.6
def whoosh(d, up=True): t = T_(d) / d; n = noise(d); e = np.sin(np.pi * t ** (1.8 if up else .5)) ** 2; a = filt(n, 300, 1400); b = filt(n, 1500, 7000); k = t if up else 1 - t; return (a * (1 - k) + b * k * .7) * e
def shimmer(d, n=70, lo=1800, hi=6500):
    o = np.zeros((int((d + 2) * SR), 2))
    for _ in range(n): b = bell(rng.uniform(lo, hi), .9) * rng.uniform(.15, .6); i = int(rng.random() ** .8 * d * SR); p = rng.uniform(-.8, .8); o[i:i + len(b)] += np.stack([b * (1 - p) / 2, b * (1 + p) / 2], 1)
    return o * .16
def step(hard=1.): t = T_(.16); return (filt(noise(.16), 120, 900) * np.exp(-t * 45) + .35 * filt(noise(.16), 1800, 5000) * np.exp(-t * 90) + .5 * np.sin(2 * np.pi * 85 * t) * np.exp(-t * 40)) * .5 * hard
def heartbeat(): t = T_(.5); s = lambda q: np.where(t > q, np.sin(2 * np.pi * 52 * (t - q)) * np.exp(-np.maximum(t - q, 0) * 22), 0); return s(0) + .7 * s(.17)
def env(t, *k): return np.interp(t, [a for a, _ in k], [b for _, b in k])


def city_bed(d):
    """Traffic rumble, distant horns, sparrows, bicycle bells, murmuring crowd."""
    t = T_(d); L = []
    for c in range(2):
        r = filt(noise(d), 45, 260) * .55 * (1 + .4 * np.sin(2 * np.pi * .11 * t + c)); m = filt(noise(d), 350, 1100) * .10 * (1 + .6 * np.sin(2 * np.pi * .7 * t + c * 2) * np.sin(2 * np.pi * 2.3 * t)); L.append(r + m)
    o = np.stack(L, 1)
    def put(a, x, g): i = int(x * SR); j = min(len(o), i + len(a)); p = rng.uniform(-.8, .8); o[i:j] += (np.stack([a * (1 - p) / 2, a * (1 + p) / 2], 1) * g)[:j - i]
    for _ in range(int(d * 1.3)):
        q = T_(.13); f = rng.uniform(3200, 5200); a = np.concatenate([np.sin(2 * np.pi * np.cumsum(f + 900 * np.sin(2 * np.pi * rng.uniform(9, 22) * q)) / SR) * np.sin(np.pi * q / .13) for _ in range(rng.integers(1, 5))]); put(a, rng.uniform(0, d - .7), .10)
    for _ in range(max(1, int(d / 5))): q = T_(rng.uniform(.18, .45)); f = rng.choice([392, 440, 494]); a = filt(np.sign(np.sin(2 * np.pi * f * q)) + np.sign(np.sin(2 * np.pi * f * 1.26 * q)), 300, 1500) * np.minimum(1, np.minimum(q * 60, (q[-1] - q) * 40)); put(a, rng.uniform(.3, d - .8), .055)
    for _ in range(max(1, int(d / 7))): x = rng.uniform(0, d - 1.4); [put(bell(2350, .6), x + k * .13, .06) for k in range(4)]
    return o


def tape_stop(x, dur):
    """Audio grinding to a halt, as if time itself is braking."""
    n = int(dur * SR); k = np.arange(n) / n; pos = np.cumsum((1 - k) ** 1.6); pos = pos[pos < len(x) - 1]; return np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1) * np.linspace(1, .5, len(pos))[:, None]


def effects():
    A, F = Bus(), Bus(); edge = lambda x, a=.3, b=.3: x * np.minimum(1, np.minimum(np.arange(len(x)) / (a * SR), (len(x) - 1 - np.arange(len(x))) / (b * SR)))[:, None]
    A.add(0, edge(city_bed(5.4), 1., .5), .9); inn = city_bed(17); inn = np.stack([filt(inn[:, c], None, 380) for c in (0, 1)], 1); A.add(5.1, edge(inn, .4, .2), .40)
    bed = city_bed(4.); A.add(22., edge(bed[:int(2.0 * SR)], .1, .005), .95); A.add(24., tape_stop(bed[int(1.2 * SR):], 1.4), .95)
    bed = city_bed(14.4); A.add(60.15, edge(bed[:int(13.85 * SR)], .25, .005), .85); A.add(74., tape_stop(bed[int(11 * SR):], 1.2), .9); A.add(105.0, edge(city_bed(15), .25, 1.2), .75)
    fr = np.stack([filt(noise(1), 100, 200)] * 2, 1) * 0
    for a, b, g in ((25., 60., .05), (74.8, 104.9, .06)):                      # the sound of nothing: airy high drone
        t = T_(b - a); s = [sum(np.sin(2 * np.pi * f * (1 + .0008 * c) * t + c) * (1 + .5 * np.sin(2 * np.pi * r * t + c)) for f, r in ((587.3, .07), (880, .11), (1174.7, .05), (73.4, .09))) for c in (0, 1)]; A.add(a, edge(np.stack(s, 1), 2., .4), g)
    for t in np.arange(5.4, 21.6, .5): F.add(t, tick(2500 if int(t * 2) % 2 else 2050), .20 + .16 * max(0, t - 9) / 4, .3 * (-1) ** int(t * 2))      # shop clocks
    for k in range(60): F.add(5.3 + rng.random() * 16, tick(rng.uniform(1500, 4200)), .05, rng.uniform(-.9, .9))
    t = 18.6
    while t < 22: F.add(t, tick(3000), .45); t += max(.045, .30 - .085 * (t - 18.6))
    for t0 in (13.4, 20.2): pass
    d = 1.25; F.add(5.35, bell(1760, 1.6), .10, .5); F.add(5.5, bell(2217, 1.4), .08, .5)                                                               # shop door bell
    [F.add(5.4 + .64 * k, step(.7), .28) for k in range(4)]; [F.add(.35 + .50 * k, step(), .20, .3) for k in range(9)]; [F.add(26.3 + .76 * k, step(), .30) for k in range(2)]; [F.add(45.1 + .5 * k, reverb(np.pad(np.stack([step()] * 2, 1), ((0, SR), (0, 0))), 1.6, .5), .34) for k in range(11)]
    F.add(9.6, shimmer(2.2, 26), .8); F.add(15.5, shimmer(6.2, 170), 1.0); F.add(18.6, whoosh(3.5), .20); F.add(15.6, whoosh(2.), .10)
    F.add(22.32, boom(4.), 1.15); F.add(22.32, whoosh(2.2, False), .42); F.add(22.4, shimmer(3., 90), 1.); F.add(24.0, bell(294, 3.5), .35); F.add(24.0, bell(147, 4), .4)
    F.add(35., shimmer(4.6, 24, 1200, 3200), .7); [F.add(x, np.sin(2 * np.pi * np.cumsum(np.linspace(900, 1900, int(.07 * SR))) / SR) * np.exp(-T_(.07) * 45), .22, rng.uniform(-.6, .6)) for x in (35.7, 36.6, 37.1, 38.3, 39.2)]
    F.add(52.55, np.sin(2 * np.pi * np.cumsum(np.linspace(700, 2100, int(.10 * SR))) / SR) * np.exp(-T_(.10) * 35), .5); F.add(52.55, shimmer(1.8, 60), 1.); F.add(56.0, whoosh(1.6), .22); F.add(56.2, shimmer(3.6, 110), .8)
    [F.add(59.35 + .11 * k, tick(3300 - 160 * k), .5) for k in range(6)]; F.add(59.7, whoosh(.6), .4); F.add(60.1, boom(1.6), .4)                          # power slipping
    [F.add(60.5 + .26 * k, step(.6), .30, -.4) for k in range(12)]; [F.add(x, np.sin(2 * np.pi * (150 + 90 * np.exp(-T_(.14) * 30)) * T_(.14)) * np.exp(-T_(.14) * 26), .45, -.1) for x in (60.7, 61.45, 62.15, 62.9)]
    F.add(63.95, boom(1.4), .32); t = T_(7.05); ap = env(t, (0, .10), (3, .35), (7, 1.)); f0 = 46 + 6 * np.sin(2 * np.pi * .8 * t) + 10 * t / 7; saw = sum(np.sin(2 * np.pi * np.cumsum(f0 * h) / SR + h) / h for h in range(1, 14)); eng = filt(saw * (1 + .4 * np.sin(2 * np.pi * np.cumsum(f0 / 2) / SR)) + filt(noise(7.05), 60, 500) * .8, None, 900); F.add(67.0, eng[:len(t)] * ap, .38)    # truck
    for x, dd, g in ((67.9, .55, .22), (69.0, .9, .36), (70.6, 1.3, .55), (72.6, 1.38, .62)): q = T_(dd); h = sum(np.tanh(3 * np.sin(2 * np.pi * f * q)) for f in (311, 370, 466)); F.add(x, filt(h, 250, 2600) * np.minimum(1, np.minimum(q * 50, (dd - q) * 50)), g * .5)
    q = T_(.95); F.add(73.05, filt(np.sin(2 * np.pi * np.cumsum(1500 + 220 * np.sin(2 * np.pi * 31 * q) + 130 * rng.standard_normal(len(q)).cumsum() / 200) / SR) + .6 * noise(.95), 900, 4200) * np.minimum(1, q * 8), .22)
    [F.add(72.05 + .2 * k, step(), .4) for k in range(3)]; F.add(74.0, boom(3.5), 1.1); F.add(74.0, whoosh(1.6, False), .45); F.add(74.05, shimmer(2.2, 60), .9); F.add(74.1, bell(220, 3), .35)
    for x in np.arange(75.6, 90, .92): F.add(x, heartbeat(), .62 if x > 79 else .42)
    for x in np.arange(79.5, 85.5, .5): F.add(x, tick(1500, .06), .30)
    F.add(80.35, bell(185, 4.5), .55); F.add(80.35, bell(196, 4.5), .30); F.add(80.4, whoosh(1.), .25); F.add(89.1, whoosh(.95), .30)
    [F.add(90.1 + .53 * k, reverb(np.pad(np.stack([step(1.4)] * 2, 1), ((0, SR), (0, 0))), 1.4, .5), .5) for k in range(10)]; F.add(90, whoosh(5.), .16); F.add(95.4, whoosh(1.6), .32); F.add(95.6, shimmer(4., 150), .9); F.add(96.9, boom(3.5), .95); F.add(96.9, whoosh(2., False), .35)
    F.add(99.5, whoosh(4.), .22); F.add(103.35, boom(3.), .9); F.add(103.35, shimmer(3.2, 200), 1.25); F.add(103.35, bell(587, 4), .3); F.add(104.1, whoosh(.95), .45)
    t = T_(2.8); dop = env(t, (0, 60), (.35, 58), (.9, 44), (2.8, 38)); saw = sum(np.sin(2 * np.pi * np.cumsum(dop * h) / SR) / h for h in range(1, 14)); F.add(105.05, filt(saw + filt(noise(2.8), 80, 1600)[:len(saw)], None, 1500) * env(t, (0, .7), (.3, 1.), (1., .45), (2.8, 0)), .42, -.2); F.add(105.05, whoosh(1.5, False), .45)
    F.add(112.0, shimmer(3.4, 60, 1500, 4800), .75); F.add(114.9, bell(1397, 3), .10); [F.add(116.15 + .52 * k, step(.7), .12) for k in range(7)]
    return A.x, reverb(F.x, 2., .16)


def main():
    os.makedirs(B, exist_ok=True); score(f"{B}/score.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", str(SR), "-F", f"{B}/score.wav", "-o", "synth.reverb.room-size=0.8", "-o", "synth.reverb.level=0.7", SF2, f"{B}/score.mid"], check=True, stdout=subprocess.DEVNULL)
    m, _ = sf.read(f"{B}/score.wav"); mus = np.zeros((N + 8 * SR, 2)); k = min(len(m), len(mus)); mus[:k] = m[:k]; mus /= np.percentile(np.abs(mus), 99.9); amb, fx = effects(); vo = np.zeros_like(mus); duck = np.ones(len(mus)); t = np.arange(len(mus)) / SR
    for i, t0, who, *_ in LINES:
        a, sr = sf.read(f"{B}/voice/{i}.wav"); a = resample(a, int(len(a) * SR / sr)); a = filt(a, 90); a = a + .35 * filt(a, 2200, 6000); a = a / (np.sqrt((a ** 2).mean()) + 1e-9) * .17; a = np.where(np.abs(a) > .6, np.sign(a) * (.6 + .3 * np.tanh((np.abs(a) - .6) / .3)), a);      # presence lift, level match, soft peak limit only
        s = np.zeros((len(a) + 2 * SR, 2)); s[:len(a)] = a[:, None]
        if who == "watch": low = np.interp(np.arange(len(a)), np.arange(len(a)) + 60 * np.sin(np.arange(len(a)) / SR * 5), a); s[:len(a), 0] += .25 * low; s[960:960 + len(a), 1] += .25 * a; s = reverb(s, 2.6, .26, 3500)
        elif who == "aarav_vo": s = reverb(s, 1.8, .16)
        else: s = reverb(s, 1.1 if t0 < 45 else 1.6, .07 if t0 < 90 else .06)
        j = int(t0 * SR); vo[j:j + len(s)] += s[:len(vo) - j]; duck = np.minimum(duck, np.interp(t, [t0 - .25, t0, t0 + len(a) / SR, t0 + len(a) / SR + .6], [1, .13, .13, 1]))
    fade = np.interp(t, [0, .6, 118.9, 120], [0, 1, 1, 0])[:, None]; mix = (mus * .50 * duck[:, None] + amb * .30 * (.3 + .7 * duck[:, None]) + fx * .42 * (.08 + .92 * duck[:, None]) + vo * 1.4) * fade; mix = mix[:N]; mix = np.tanh(mix / np.percentile(np.abs(mix), 99.95) * .95); sf.write(f"{B}/mix_raw.wav", mix * .9, SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{B}/mix_raw.wav", "-af", "loudnorm=I=-15:TP=-1.2:LRA=13", "-ar", str(SR), f"{B}/mix.wav"], check=True)


if __name__ == "__main__": main()
