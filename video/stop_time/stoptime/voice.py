"""Hindi voice-over (offline Kokoro neural TTS) + viseme extraction for lip-sync.

Usage: python -m stoptime.voice   -> build/voice/<id>.wav and build/voice/visemes.json
"""
import json
import os
import urllib.request
import numpy as np
import soundfile as sf
from scipy.signal import stft, resample
from .script import LINES, VOICES, FPS

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(HERE, "build", "voice")
MODELS = os.environ.get("KOKORO_DIR", os.path.join(HERE, "build", "models")); URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


def visemes(a, sr):
    """Per-frame mouth shapes from loudness and vowel colour (low / mid / high band balance)."""
    f, t, Z = stft(a, sr, nperseg=1024, noverlap=768); P = np.abs(Z) ** 2; band = lambda lo, hi: P[(f >= lo) & (f < hi)].sum(0) + 1e-9
    rms = np.sqrt(band(120, 4000)); rms = np.clip(rms / np.percentile(rms, 95), 0, 1) ** .7; f1hi, f1lo, f2hi = band(550, 1100), band(200, 550), band(1700, 3200); aa = f1hi / (f1hi + f1lo); ee = f2hi / (f2hi + .35 * f1hi); out = []
    for k in range(int(len(a) / sr * FPS) + 1):
        m = np.abs(t - k / FPS) < .035; r = float(rms[m].mean()) if m.any() else 0.; A = float(aa[m].mean()) if m.any() else 0; E = float(ee[m].mean()) if m.any() else 0
        v = [r * min(1, .25 + 1.3 * A), r * min(1, 1.3 * E) * (1 - A), r * max(0, 1 - A * 1.4) * max(0, 1 - 1.5 * E)]; out.append(v)
    o = np.array(out); return (np.pad(o, ((1, 1), (0, 0)))[:-2] * .25 + o * .5 + np.pad(o, ((1, 1), (0, 0)))[2:] * .25).round(3).tolist()


def main():
    from kokoro_onnx import Kokoro
    os.makedirs(OUT, exist_ok=True); os.makedirs(MODELS, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not os.path.exists(f"{MODELS}/{f}"): urllib.request.urlretrieve(URL + f, f"{MODELS}/{f}")
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin"); vis = {}
    for i, t0, who, hi, en in LINES:
        v, sp, st = VOICES[who]; r = 2 ** (st / 12); a, sr = k.create(hi, voice=v, speed=sp / r, lang="hi"); a = resample(a, int(len(a) / r)).astype(np.float32); nz = np.where(np.abs(a) > .015)[0]; a = a[max(0, nz[0] - 500):nz[-1] + 1800]; a /= np.abs(a).max() + 1e-6
        sf.write(f"{OUT}/{i}.wav", a * .9, sr); vis[i] = dict(start=t0, who=who, dur=len(a) / sr, frames=visemes(a, sr)); print(i, t0, "->", round(t0 + len(a) / sr, 2), en)
    json.dump(vis, open(f"{OUT}/visemes.json", "w"))


if __name__ == "__main__": main()
