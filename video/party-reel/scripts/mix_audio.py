"""Build public/mix.wav: a beat-matched DJ mix of the party's own sound, plus light sound design."""
import json, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(f"{ROOT}/src/edl.json")); SR = 48000
OUT = os.environ.get("MIX_OUT", f"{ROOT}/public/mix.wav")
bt = lambda b: E["drop"] + b * E["beat"]
TOTAL = bt(E["endBeat"]); N = int(TOTAL * SR); rng = np.random.default_rng(7)
def load(f, a, b, tempo=1):
    r = subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",f"{ROOT}/footage/{f}","-vn","-af",f"rubberband=tempo={tempo}" if tempo != 1 else "anull","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(float)
def filt(x, fc, kind): return sosfilt(butter(4, fc, kind, fs=SR, output="sos"), x, axis=0)
def rms(x): return np.sqrt((x**2).mean())
def put(m, x, t):
    i = int(t * SR); x = x[: len(m) - i]; m[i:i+len(x)] += x
def env(n, pts):
    return np.interp(np.arange(n) / SR, *zip(*pts))[:, None]

# --- songs: 8520 runs up to its drop, then a beat-matched blend into 8514 for the second drop
# the second song is nudged <1% so its drop lands exactly on beat 48
CUT_A, CUT_B, X, TEMPO = 20.24, 16.21, E["beat"] * 2, 1.0077          # same kick in both songs; two-beat crossfade
A = load("IMG_8520.mp4", 0, CUT_A + X / 2); B = load("IMG_8514.mp4", CUT_B - X / 2, 31.5, TEMPO)
B *= rms(A[int(10*SR):]) / rms(B[: int(8*SR)])
# muffled "party next door" filter that opens up towards the drop
n = int((E["drop"] - .05) * SR); tt = np.arange(n) / SR
cuts = [500, 900, 1800, 4000, 9000]; pos = np.interp(tt, [0, bt(-10), bt(-6), bt(-2), bt(-1)], [0, 1, 2.4, 3.6, 5])
layers = [filt(A[:n], c, "low") for c in cuts] + [A[:n]]
w = np.stack([np.clip(1 - np.abs(pos - k), 0, 1) for k in range(6)])
intro = sum(w[k][:, None] * layers[k] for k in range(6)) * env(n, [(0, .62), (bt(-10), .7), (bt(-2), .85), (bt(-.2), 1), (20, 1)])
A[:n] = intro
k = int(X * SR); th = np.linspace(0, np.pi / 2, k)[:, None]
A[-k:] *= np.cos(th); B[:k] *= np.sin(th)
m = np.zeros((N, 2)); put(m, A, 0); put(m, B, CUT_A - X / 2)
# reverb tail instead of a hard stop
end = CUT_A + (31.45 - CUT_B) / TEMPO; i1 = int(end * SR); i0 = i1 - int(1.6 * SR)
L = int(2.2 * SR); ir = rng.normal(size=(L, 2)) * np.exp(-np.arange(L) / SR * 3.2)[:, None]; ir = filt(ir, 5000, "low"); ir /= np.sqrt((ir**2).sum(0))
send = np.zeros_like(m); send[i0:i1] = m[i0:i1] * np.linspace(0, 1, i1 - i0)[:, None]
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
m[i0:i1] *= np.linspace(1, 0, i1 - i0)[:, None] ** .7; m[i1:] = 0; m += wet * .55

# --- garden ambience under the dinner shots
g = load("IMG_8505.mp4", 1.1, 6.3); g = filt(g, 150, "high"); g *= .045 / rms(g)
put(m, g * env(len(g), [(0, 0), (.25, 1), (3.8, 1), (4.9, 0)]), 0)

# --- sound design: risers into each drop, soft whooshes on whips, sub impact on drops
ref = rms(m[int(10*SR):int(20*SR)])
def noise(d): return rng.normal(size=(int(d * SR), 2))
def riser(t, d):
    x = noise(d); u = np.linspace(0, 1, len(x))[:, None]
    x = filt(x, 800, "high") * (1 - u) * .3 + filt(x, 3000, "high") * u
    put(m, x * u**2.5 * ref * .55, t - d)
def whoosh(t, d=.42):
    x = filt(filt(noise(d), 3500, "low"), 350, "high"); u = np.linspace(0, 1, len(x))[:, None]
    put(m, x * np.sin(np.pi * u)**3 * ref * .8, t - d / 2)
def impact(t):
    q = np.arange(int(.9 * SR)) / SR; f = 42 + 70 * np.exp(-q * 18)
    put(m, (np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-q * 5))[:, None] * np.ones((1, 2)) * ref * 1.3, t)
riser(bt(0), 1.3); riser(bt(48), 1.7); impact(bt(0)); impact(bt(48))
for s in E["shots"]:
    if s["t"].startswith("whip"): whoosh(bt(s["from"]))
m *= env(N, [(0, 0), (.15, 1), (TOTAL - .5, 1), (TOTAL, 0)])
m /= np.abs(m).max() * 1.05
wavfile.write(f"{ROOT}/work/mix_raw.wav", SR, m.astype(np.float32))
# master: gentle glue compression, then measured (two-pass) loudness to -14 LUFS
pre = "highpass=f=28,acompressor=threshold=-12dB:ratio=1.6:attack=20:release=200,alimiter=limit=0.7:level=false"
x = ["ffmpeg", "-hide_banner", "-y", "-i", f"{ROOT}/work/mix_raw.wav", "-af"]
log = subprocess.run(x + [pre + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(log[log.rindex("{"):log.rindex("}") + 1]); gain = -14 - float(j["input_i"])
subprocess.run(x + [pre + f",volume={gain:.2f}dB,alimiter=limit=0.82:level=false", "-ar", str(SR), "-c:a", "pcm_s16le", OUT], capture_output=True, check=True)
print("mix", round(TOTAL, 2), "s, gain", round(gain, 2), "dB")
