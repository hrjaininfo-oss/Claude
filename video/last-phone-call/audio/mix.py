"""Final mix: voices (processed per source), synthesised effects from the shot cue list, rain/room beds and an original score.
   usage: mix.py [1 2 3]   reads production/timeline.json, writes out/work/mix_<part>.wav (48 kHz stereo, -14 LUFS)"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
import sfx as X
from sfx import SR, n, lp, hp, bp, pan, verb, ir, fades, noise
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); TL = {p["id"]: p for p in json.load(open(f"{ROOT}/production/timeline.json"))}
ROOM, HALL, CORR, WARD = ir(.45, 4200, 1), ir(3.2, 5200, 2, .02), ir(1.7, 2600, 3, .015), ir(.8, 5200, 4)
db = lambda x: 10 ** (x / 20)
class Bus:
    def __init__(s, d): s.x = np.zeros((n(d) + SR * 8, 2))
    def add(s, a, y, g=1.):
        i = max(0, n(a)); y = y if y.ndim == 2 else np.stack([y, y], 1); s.x[i:i + len(y)] += y[:len(s.x) - i] * g
def comp(x, th=-20, ratio=3., rel=.09):
    e = np.abs(x).astype(float); a = np.exp(-1 / (.004 * SR)); b = np.exp(-1 / (rel * SR)); from scipy.signal import lfilter; e = np.sqrt(np.maximum(lfilter([1 - b], [1, -b], x ** 2), 1e-12)); g = np.minimum(1, (e / db(th)) ** (1 / ratio - 1)); return x * g
def load(i): x, sr = sf.read(f"{ROOT}/assets/voice/{i}.wav"); return resample_poly(x, SR // sr, 1)
def shift(x, r):  # resample-based pitch drop with length kept by granular overlap
    from scipy.signal import resample; m = int(len(x) / r); y = resample(x, m); g, h = 2048, 512; out = np.zeros(len(x) + g); w = np.hanning(g); nn = np.zeros(len(x) + g)
    for o in range(0, len(x) - 1, h): i = int(o * (m - g) / max(1, len(x))); s = y[i:i + g]; out[o:o + len(s)] += s * w[:len(s)]; nn[o:o + len(s)] += w[:len(s)]
    return out[:len(x)] / np.maximum(nn[:len(x)], .3)
def peak(x, f, g, q=1.):     # one bell of an equaliser, gain in dB
    from scipy.signal import lfilter; A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w); return lfilter([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A], x)
def clean(x, low=80, mud=-3.5, pres=4.5, air=2.5, ratio=3.):
    """speech chain: rumble out, boxiness down, consonants forward, even level"""
    x = hp(x, low); x = peak(x, 280, mud, .9); x = peak(x, 3100, pres, .8); x = peak(x, 6200, air, .9); return comp(x, -24, ratio)
def even(d, wet=()):         # every line lands on the same speech loudness, whatever its colour
    from scipy.ndimage import uniform_filter1d; p = uniform_filter1d(d ** 2, n(.1))[::480]; v = p[p > p.max() * .02]; g = .115 / np.sqrt(v.mean()); return g
def voice(l):
    """the words stay dry, wide-band and in the middle; each source keeps only a light tint of its own"""
    x = load(l["id"]); x = np.concatenate([x, np.zeros(n(.3))]); w = l["who"]; i = l["id"]; o = lambda d, p, *wet: [(pan(d, p), even(d))] + [(verb(q, r), g * even(d)) for q, r, g in wet]
    if w == "narrator": d = clean(x, 70); return o(d, 0, (d, HALL, .022))
    if w == "aarav": d = clean(x, 90); return o(d, 0, (d, WARD if l["set"] == "hospital" else ROOM, .07))
    if w == "future": c = clean(x, 120, -4, 5, 1.5, 4); q = bp(np.tanh(c * 1.6), 220, 6800, 2) * .8 + c * .35; q = q + .012 * bp(noise(len(x) / SR), 600, 5000)[:len(x)]; return o(q, .14, (q, ROOM, .04))
    if i == "p2_d01": c = clean(x, 80, -2, 4.5, 2); q = c + .16 * lp(shift(x, .84), 700); return o(q, -.10, (q, HALL, .05))
    if w == "double": c = clean(x, 90, -2, 4.5, 2); q = c + .14 * lp(shift(x, .86), 600); return o(q, .18, (q, CORR, .045))
    if w == "video": c = clean(x, 140, -4, 5, 1, 4); q = bp(np.tanh(c * 1.5), 180, 6500, 2) * .8 + c * .3; return o(q, 0, (q, ROOM, .05), (shift(x, .82), HALL, .015))
    if w == "mother": d = clean(x, 110, -2.5, 4, 2, 2.5); return o(d, .10, (d, HALL, .060))
    if w == "nurse": k = np.clip(np.linspace(0, 1, len(x)) * 6 + .3, 0, 1); d = clean(x, 120); q = lp(d, 1600) * (1 - k) + d * k; return o(q, -.14, (q, HALL, .045))
    if w == "doctor": d = clean(x, 80); return o(d, .07, (d, WARD, .08))
    d = clean(x); return o(d, 0)
PAN = dict(vibrate=-.2, step=0, stepOut=.42, floor=.4, knob=.35, creak=.4, knock=.42, ecg=.45, flatline=.45, thunder=-.35, bulb=.2, tick=-.3, tock=-.3, ticks=-.2, static=.3, breath=0, glass=-.2, type=.1, notify=.1, tone=.3)
GAIN = dict(vibrate=.42, hit=.75, thunder=.62, whoosh=.45, titlehit=.75, tick=.5, tock=.6, ticks=.55, sigh=.5, breath=.55, click=.5, static=.40, cloth=.40, step=.40, stepOut=.75, floor=.50, knob=.75, heart=.75, bulb=.8, riser=.42, sting=.58, drum=.85, bone=.6, thud=.9, crack=.6, glass=.6, surge=.5, flash=.7, rewind=.5, beep=.6, notify=.55, type=.5, knock=.95, vhs=.6, ecg=.55, flatline=.7, tone=.8, creak=.60, paper=.6, dissolve=.7, whiteout=.7, glitch=.45, drone=.6)
LULL = [440, 0, 523.25, 587.33, 659.26, 0, 587.33, 523.25, 440, 0, 392, 440, 349.23, 0, 0, 329.63]
def effect(k):
    if k == "stepOut": return X.step(True)
    if k == "musicbox": return X.music_box(LULL, 8.5, .44)
    if k == "musicbox2": return X.music_box(LULL[8:] + LULL[:8], 8.5, .46)
    if k == "drone": q = X.t(4.0); return fades(X.sw(41 + 3 * np.sin(q)) * .6 + lp(X.sw(np.full(len(q), 82.4)) + X.sw(np.full(len(q), 87.3)), 300) * .3, 1.0, 1.6)
    return getattr(X, k)()
# ------------------------------------------------------------------ score
def score(P):
    """slow strings, sub pulse, glass cluster and a four-note piano motif, all driven by a per-shot tension curve"""
    d = P["dur"] + 4; N = n(d); q = np.arange(N) / SR; ts, vs = [], []
    calm = {"1.04": .25, "1.05": .25, "1.08": .45, "1.13": .40, "2.06": .35, "2.17": .35, "2.18": .30, "3.08": .30, "3.09": .12, "3.10": .20, "3.11": .22, "3.12": .30, "3.13": .25, "3.14": .22, "3.15": .28, "3.20": .10, "3.21": .10, "3.22": .14, "3.23": .28}
    high = {"1.15": .85, "1.17": 1., "1.18": .8, "1.20": 1., "1.22": .95, "1.24": 1., "2.08": .8, "2.10": 1., "2.11": 1., "2.14": .95, "2.15": .15, "2.20": .7, "2.21": .85, "2.25": 1., "2.26": 1., "2.27": 1., "2.28": .3, "2.29": .6, "2.30": 1., "3.05": .85, "3.06": 1., "3.16": .7, "3.17": 1., "3.18": .6, "3.25": .7, "3.26": .8, "3.27": 1.}
    for s in P["shots"]: v = calm.get(s["id"], high.get(s["id"], .58)); ts += [s["s"] + min(.6, (s["e"] - s["s"]) * .4)]; vs += [v]
    ten = np.interp(q, ts + [P["end"], P["end"] + .3, P["dur"]], vs + [vs[-1], .35, .0]); k = n(.5); ten = np.convolve(ten[::480], np.ones(50) / 50, "same"); ten = np.interp(q, np.arange(len(ten)) * .01, ten); out = np.zeros((N, 2))
    root = 36.71; ch = [[1, 1.5, 2, 2.378], [1, 1.498, 1.888, 2.378], [.944, 1.416, 1.888, 2.245], [.891, 1.335, 1.782, 2.121]]; bar = 9.6
    for b in range(int(d / bar) + 1):
        w = np.clip(1 - np.abs(q - (b + .5) * bar) / (bar * .62), 0, 1) ** .7; idx = np.where(w > 0)[0]
        if not len(idx): continue
        i0, i1 = idx[0], idx[-1] + 1; qq, ww, tt = q[i0:i1], w[i0:i1], ten[i0:i1]
        for j, r in enumerate(ch[b % 4]):
            for c in range(2):
                f = root * 2 * r * (1 + .0018 * (c * 2 - 1) * (j + 1)); v = 1 + .0025 * np.sin(2 * np.pi * (4.3 + .3 * j) * qq + c); s = 2 * ((np.cumsum(f * v) / SR) % 1) - 1; out[i0:i1, c] += lp(s, 260 + 150 * j) * ww * (.10 + .10 * tt) * (.7 + .3 * np.sin(2 * np.pi * .13 * qq + j * 2 + c))
        for j, m in enumerate((16.0, 16.95, 22.6)):          # glass cluster, only when tension is high
            f = root * m * ch[b % 4][0]; g = np.sin(2 * np.pi * f * qq + 2 * np.sin(2 * np.pi * 5.2 * qq)) * ww * np.clip(tt - .55, 0, 1) ** 1.3 * .10; out[i0:i1] += pan(g, (-.6, .6, 0)[j], False)
    trem = np.zeros(N); bpm = 76; bt = 60 / bpm; pul = X.sw(39 + 30 * np.exp(-X.t(.5) * 24)) * X.env(.5, .004, .12); k = 0
    while k * bt < d:                                       # sub pulse follows tension
        i = n(k * bt); v = ten[min(i, N - 1)]
        if v > .45 and k % (1 if v > .75 else 2) == 0: m = min(len(pul), N - i); trem[i:i + m] += pul[:m] * (v - .3) * .55
        k += 1
    out += trem[:, None]
    motif = [(0, 293.66), (1.2, 349.23), (2.4, 329.63), (4.2, 220.0)]; pn = np.zeros((N + SR * 5, 2)); lines = P["lines"]
    for b in np.arange(1.5, P["end"] - 4, 14.4):
        for o, f in motif:
            i = n(b + o); v = ten[min(i, N - 1)]
            if v < .92: y = X.modal(3.2, [f, f * 2.001, f * 3.004, f * 4.01, f * 5.03], [1.5, .9, .55, .3, .2], [.16, .07, .035, .02, .01], .004); pn[i:i + len(y)] += pan(y, -.15, False)[:len(pn) - i] * (.8 - .3 * v)
    wet = verb(pn, HALL)[:N] * .5 + pn[:N] * .6; out = out + wet; return out + verb(out * .12, HALL)[:N]
def env_follow(x, a=.05, r=.35):
    e = np.abs(x).max(1)[::48]; y = np.zeros(len(e)); g = 0.; ka, kr = np.exp(-.001 / a), np.exp(-.001 / r)
    for i, v in enumerate(e): k = ka if v > g else kr; g = v + (g - v) * k; y[i] = g
    return np.interp(np.arange(len(x)), np.arange(len(e)) * 48, y)
def mix(pid):
    P = TL[pid]; D = P["dur"]; V, F, B = Bus(D), Bus(D), Bus(D); shots = P["shots"]
    shot = lambda t: next((s for s in shots if s["s"] <= t < s["e"]), shots[-1])
    for l in P["lines"]:
        l["set"] = shot(l["s"] + .05)["set"]
        for y, g in voice(l): V.add(l["s"], y, g)
    # beds: storm outside, muffled rain inside, room tone in the ward
    T = len(B.x) / SR; q = np.arange(len(B.x)) / SR; curve = lambda f, r=.12: np.interp(q, *zip(*[(a, f(s)) for s in shots for a in (s["s"] + .02, s["e"] - .02)] + [(P["end"] + .05, f(shots[-1]) * .4), (D, 0)]))
    out = X.rain(T, 9000, 1.4); ins = lp(X.rain(T, 2600, .8), 1500) * 1.5 + X.rain(T, 6000, .7) * .16; ward = np.stack([lp(noise(T), 220) * .10 + X.sw(np.full(n(T), 100.)) * .006] * 2, 1)
    dim = {"2.15": .25, "3.09": .3, "2.28": .5, "3.10": .55, "3.11": .55, "3.14": .5, "3.15": .5, "3.17": .3, "3.18": .35}
    B.x += out[:len(B.x)] * curve(lambda s: .62 if s["set"] == "exterior" else 0)[:, None] + ins[:len(B.x)] * curve(lambda s: .50 * dim.get(s["id"], 1) if s["set"] == "bedroom" else 0)[:, None] + ward[:len(B.x)] * curve(lambda s: .8 if s["set"] == "hospital" else 0)[:, None]
    sil = np.ones(len(B.x)); hb = []
    for s in shots:
        for c in s["sfx"]:
            a, k, g = c[0], c[1], c[2] if len(c) > 2 else 1
            if k == "silence": i, j = n(a), n(a + 1.6); sil[i:j] = np.minimum(sil[i:j], .12); m = min(n(1.2), len(sil) - j); sil[j:j + m] = np.minimum(sil[j:j + m], np.linspace(.12, 1, m)); continue
            y = effect(k) * GAIN.get(k, .6) * g; p = PAN.get(k, 0)
            if k in ("stepOut", "knock", "floor") and k != "floor": y = lp(y, 1500) * 1.25
            if k == "knock" and any(l["s"] < a < l["e"] for l in P["lines"]): y = y * .5
            F.add(a, pan(y, p)); wet = dict(stepOut=.35, knock=.30, creak=.30, hit=.16, titlehit=.25, sting=.28, drum=.22, thunder=.18, musicbox=.5, musicbox2=.45, notify=.12, bone=.2, whiteout=.4, dissolve=.3, ecg=.10, knob=.2).get(k, .07); F.add(a, verb(y, CORR if k in ("stepOut", "knock", "knob") else HALL), wet)
    M = np.zeros_like(V.x); sc = score(P); m = min(len(M), len(sc)); M[:m] = sc[:m]; q = np.zeros(len(V.x))
    for l in P["lines"]: q[max(0, n(l["s"] - .18)):n(l["e"] + .10)] = 1
    from scipy.ndimage import uniform_filter1d; talk = np.clip(uniform_filter1d(uniform_filter1d(q, n(.22)), n(.12)), 0, 1)      # beds step back just before a line starts and return after it
    dB, dM, dF = 10 ** (-9.5 * talk / 20), 10 ** (-10.5 * talk / 20), 10 ** (-8.0 * talk / 20)
    low = lp(M[:, 0], 900), lp(M[:, 1], 900); M = np.stack([low[c] * (1 - .0) + (M[:, c] - low[c]) * (1 - .55 * talk) for c in (0, 1)], 1)      # and the music leaves the consonant range free
    y = V.x * 1.75 + F.x * .60 * dF[:, None] + (B.x * 3.0 * dB[:, None] + M * .50 * dM[:, None]) * sil[:, None]; y = hp(y, 24)[:n(D)]; y[-n(.35):] *= np.linspace(1, 0, n(.35))[:, None]
    y = np.tanh(y * 1.1) / 1.1; os.makedirs(f"{ROOT}/out/work", exist_ok=True); raw = f"{ROOT}/out/work/raw_{pid}.wav"; sf.write(raw, y * .7, SR, subtype="FLOAT")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    gain = -14 - float(j["input_i"]); fin = f"{ROOT}/out/work/mix_{pid}.wav"      # fixed gain + true-peak limiter keeps the quiet passages quiet
    for _ in range(2):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=false,aresample=48000", fin], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", fin, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; k = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); gain += -14 - float(k["input_i"])
    lv = lambda a: round(20 * np.log10(np.sqrt((a[:n(D)] ** 2).mean()) + 1e-9), 1); print("part", pid, "dur", round(D, 2), "rms voice/fx/bed/music", lv(V.x * 1.75), lv(F.x * .6), lv(B.x * 3 * dB[:, None]), lv(M * .5), "in LUFS", j["input_i"], "out LUFS", k["input_i"], "TP", k["input_tp"], "LRA", k["input_lra"])
for p in [int(a) for a in sys.argv[1:]] or [1, 2, 3]: mix(p)
