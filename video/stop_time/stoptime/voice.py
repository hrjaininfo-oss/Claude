"""Hindi voice-over -> trimmed takes + viseme extraction for lip-sync.

The acted takes in voice_takes/*.flac were made by tools/record_voices.py. To use a human
actor, replace those files (same names, d1..d10) and rerun this step, stoptime.audio and
the talking shots.

Usage: python -m stoptime.voice   -> build/voice/<id>.wav and build/voice/visemes.json
"""
import json
import os
import numpy as np
import soundfile as sf
from scipy.signal import stft, resample_poly
from .script import LINES, FPS

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(HERE, "build", "voice")
TAKES = os.path.join(HERE, "voice_takes"); SR = 24000


def visemes(a, sr):
    """Per-frame mouth shapes from loudness and vowel colour (low / mid / high band balance)."""
    f, t, Z = stft(a, sr, nperseg=1024, noverlap=768); P = np.abs(Z) ** 2; band = lambda lo, hi: P[(f >= lo) & (f < hi)].sum(0) + 1e-9
    rms = np.sqrt(band(120, 4000)); rms = np.clip(rms / np.percentile(rms, 95), 0, 1) ** .7; f1hi, f1lo, f2hi = band(550, 1100), band(200, 550), band(1700, 3200); aa = f1hi / (f1hi + f1lo); ee = f2hi / (f2hi + .35 * f1hi); out = []
    for k in range(int(len(a) / sr * FPS) + 1):
        m = np.abs(t - k / FPS) < .035; r = float(rms[m].mean()) if m.any() else 0.; A = float(aa[m].mean()) if m.any() else 0; E = float(ee[m].mean()) if m.any() else 0
        v = [r * min(1, .25 + 1.3 * A), r * min(1, 1.3 * E) * (1 - A), r * max(0, 1 - A * 1.4) * max(0, 1 - 1.5 * E)]; out.append(v)
    o = np.array(out); return (np.pad(o, ((1, 1), (0, 0)))[:-2] * .25 + o * .5 + np.pad(o, ((1, 1), (0, 0)))[2:] * .25).round(3).tolist()


def main():
    os.makedirs(OUT, exist_ok=True); vis = {}
    for i, t0, who, hi, en in LINES:
        a, sr = sf.read(f"{TAKES}/{i}.flac"); a = resample_poly(a if a.ndim == 1 else a.mean(1), SR, sr).astype(np.float32); a /= np.abs(a).max() + 1e-6; nz = np.where(np.abs(a) > .02)[0]; a = a[max(0, nz[0] - 500):nz[-1] + 1800].copy(); a[-600:] *= np.linspace(1, 0, 600)
        sf.write(f"{OUT}/{i}.wav", a * .9, SR); vis[i] = dict(start=t0, who=who, dur=len(a) / SR, frames=visemes(a, SR)); print(i, t0, "->", round(t0 + len(a) / SR, 2), en)
    json.dump(vis, open(f"{OUT}/visemes.json", "w"))


if __name__ == "__main__": main()
