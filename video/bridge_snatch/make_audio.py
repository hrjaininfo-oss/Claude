"""Synthesises the soundtrack for the bridge-snatch short (no external samples).

Usage: python3 make_audio.py <events.json> <out.wav>
events.json is written by render.js (footstep times in video seconds).
"""
import json
import sys
import wave

import numpy as np

SR = 44100
DUR = 18.0
N = int(SR * DUR)
rng = np.random.default_rng(3)
t = np.arange(N) / SR


def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X = np.fft.rfft(x)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def env(a, b, fade=0.3):
    """0..1 window that is on between a and b (seconds) with soft edges."""
    up = np.clip((t - a) / fade, 0, 1)
    down = np.clip((b - t) / fade, 0, 1)
    return np.minimum(up, down)


def place(buf, clip, at, gain=1.0):
    i = int(at * SR)
    if i >= N:
        return
    j = min(N, i + len(clip))
    buf[i:j] += clip[: j - i] * gain


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


events = json.load(open(sys.argv[1]))
out = sys.argv[2]
mix = np.zeros(N)

# Ambience: wind and distant traffic, plus slow water swell.
wind = norm(band(rng.standard_normal(N), 80, 900)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
rumble = norm(band(rng.standard_normal(N), 30, 160))
mix += 0.10 * wind + 0.12 * rumble

# Footsteps.
def step(gain_hi):
    n = int(0.09 * SR)
    tt = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 55)
    scuff = band(rng.standard_normal(n), 900, 5000) * np.exp(-tt * 70)
    return thump + gain_hi * norm(scuff) * 0.5

for e in events:
    v = e["v"]
    slow = 7.0 < v < 9.9
    if e["who"] == "man":
        g = 0.32 if e["speed"] < 2 else 0.42
    else:
        if 4.0 <= v < 9.9:
            g = 0.16 + 0.22 * min(1.0, e["speed"] / 4.5)
        elif v >= 9.9:
            g = max(0.04, 0.3 - 0.02 * e.get("dist", 0))
        else:
            g = 0.06
    clip = step(1.0)
    if slow:  # stretched, deeper steps in slow motion
        clip = np.interp(np.arange(len(clip) * 2) / 2, np.arange(len(clip)), clip)
    place(mix, clip, v, g)

# Tension drone that builds as the thief closes in.
drone = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t) + 0.3 * np.sin(2 * np.pi * 110.5 * t))
build = np.clip((t - 4.0) / 4.6, 0, 1) ** 1.6 * env(4.0, 8.9, 0.05)
mix += 0.22 * drone * build

# Heartbeat in the approach / slow motion.
def beat():
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    b = np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 18)
    return b + 0.7 * np.roll(b, int(0.16 * SR)) * (np.arange(n) > 0.16 * SR)

for k, v in enumerate(np.arange(6.2, 8.8, 0.62)):
    place(mix, beat(), v, 0.35 + 0.08 * k)

# Whoosh into the grab, then the impact hit.
wl = int(0.55 * SR)
wt = np.arange(wl) / SR
whoosh = band(rng.standard_normal(wl), 300, 3000) * np.sin(np.pi * wt / wt[-1]) ** 2
place(mix, norm(whoosh), 8.25, 0.35)
hl = int(2.2 * SR)
ht = np.arange(hl) / SR
hit = np.sin(2 * np.pi * (60 - 22 * ht) * ht) * np.exp(-ht * 2.2) + 0.5 * norm(band(rng.standard_normal(hl), 40, 2500)) * np.exp(-ht * 9)
place(mix, hit, 8.82, 0.95)

# Chase percussion.
def tom(f):
    n = int(0.25 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt)) * np.exp(-tt * 16)

bt = 60 / 150
for k, v in enumerate(np.arange(9.95, 13.6, bt / 2)):
    place(mix, tom(70 if k % 4 in (0, 3) else 105), v, 0.38 if k % 2 == 0 else 0.22)

# Closing pad (A minor), soft.
pad = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(110, 0.5), (130.8, 0.35), (164.8, 0.35), (220, 0.2)])
pad *= 1 + 0.15 * np.sin(2 * np.pi * 0.5 * t)
mix += 0.16 * pad * env(13.6, 18.0, 1.2)

# Master: fade in/out, normalise, slight stereo width.
master = np.clip(t / 0.6, 0, 1) * np.clip((DUR - t) / 0.8, 0, 1)
mix = norm(mix * master) * 0.89
left = mix
right = np.roll(mix, int(0.0007 * SR)) * 0.97 + 0.03 * mix
pcm = (np.stack([left, right], 1) * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", out)
