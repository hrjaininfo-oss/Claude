"""Film finishing in linear HDR: depth fog, bloom, ACES, grade, lens effects, grain, titles, encode.

  python -m stoptime.post [--frames DIR] [--out FILE] [--sheet PNG]
"""
import argparse
import glob
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
import OpenEXR
from PIL import Image, ImageDraw, ImageFont
from .script import SHOTS, FPS, DURATION, TITLE

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1920, 1080; cv2.setNumThreads(1)
INTERIOR = {"s02", "s03", "s04", "s05", "s06"}
EXPO = dict(s01=1.6, s02=2.1, s03=1.4, s04=2.0, s05=2.0, s06=1.3)      # exposure per shot (default 1.5)
# ACES fitted (Hill): sRGB->RRT/ODT approximation
AI = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]], np.float32); AO = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]], np.float32)


def aces(x): v = x @ AI.T; v = (v * (v + .0245786) - .000090537) / (v * (.983729 * v + .4329510) + .238081); return np.clip(v @ AO.T, 0, 1)
def sm(x, a, b): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)


def read(p):
    ch = OpenEXR.File(p, separate_channels=True).channels(); g = lambda e: next((ch[k].pixels for k in ch if k.endswith(e)), None); rgb = np.stack([g("Combined." + c) for c in "RGB"], -1).astype(np.float32); z = next((ch[k].pixels for k in ch if "Depth" in k), None); return np.nan_to_num(rgb, posinf=50.), (np.minimum(z, 1e4).astype(np.float32) if z is not None else None)


def frozen(g): return float(sm(g, 24., 24.6) * (1 - sm(g, 60.1, 60.5)) + sm(g, 74., 74.3) * (1 - sm(g, 104.9, 105.5)))


def font(n, s): return ImageFont.truetype(f"{HERE}/fonts/{n}.ttf", s)
_t = {}
def text_layer(key):
    """Pre-rendered title masks (H x W, 0..1)."""
    if key in _t: return _t[key]
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); c = W / 2
    def spaced(y, s, f, tr): w = sum(d.textlength(k, font=f) + tr for k in s) - tr; x = c - w / 2; [(d.text((x + sum(d.textlength(q, font=f) + tr for q in s[:i]), y), k, font=f, fill=255, anchor="ls")) for i, k in enumerate(s)]
    if key == "title": spaced(500, "THE BOY WHO COULD", font("Cinzel_700Bold", 62), 16); spaced(652, "STOP TIME", font("Cinzel_700Bold", 156), 22); d.line([c - 330, 700, c - 40, 700], fill=255, width=2); d.line([c + 40, 700, c + 330, 700], fill=255, width=2); d.ellipse([c - 7, 693, c + 7, 707], fill=255)
    if key == "quote": f = font("RozhaOne_400Regular", 74); d.text((c, 760), "असली ताकत दुनिया को रोकने में नहीं,", font=f, fill=255, anchor="mm"); d.text((c, 868), "किसी की जिंदगी बचाने में है।", font=f, fill=255, anchor="mm")
    _t[key] = np.asarray(im, np.float32) / 255; return _t[key]


def finish(img, z, g, sid, idx):
    """Linear HDR image -> display-referred uint8 frame."""
    h, w = img.shape[:2]; inside = sid in INTERIOR; fz = frozen(g); img = img * EXPO.get(sid, 1.75)
    if z is not None and not inside:                                        # exponential depth fog with height falloff + sun-side in-scatter
        dens = .010; y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; fog = (1 - np.exp(-np.minimum(z, 140.) * dens)) * (.45 + .55 * y); fog = np.where(z > 400, .10, fog)[..., None] * .85; xg = np.linspace(1, .55, w, dtype=np.float32)[None, :, None]; warm = np.array([1.15, .80, .52], np.float32); cool = np.array([.50, .74, 1.0], np.float32); img = img * (1 - fog) + fog * (warm * (1 - fz) + cool * fz) * xg * 1.05
    # bloom: thresholded multi-scale gaussian pyramid
    b = np.minimum(np.maximum(img - 1.15, 0), 9.); s = cv2.resize(b, (w // 2, h // 2), interpolation=cv2.INTER_AREA); acc = 0
    for k, wt in enumerate((.34, .28, .20, .12, .09)): s = cv2.GaussianBlur(s, (0, 0), 2.6 * w / 1920 + .3); acc = acc + wt * cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR); s = cv2.resize(s, (max(2, s.shape[1] // 2), max(2, s.shape[0] // 2)), interpolation=cv2.INTER_AREA)
    img = img + acc * np.array([1., .80, .58], np.float32) * .75
    # grade in linear: white balance shift while frozen, gold protected
    lum = img @ np.array([.2126, .7152, .0722], np.float32); gold = np.clip((img[..., 0] - img[..., 2] * 1.6) / (lum + .05) - .35, 0, 1)[..., None]; cold = img * np.array([.80, .97, 1.24], np.float32); cold = lum[..., None] * .22 + cold * .78; img = img * (1 - fz * (1 - .72 * gold)) + cold * fz * (1 - .72 * gold)
    x = aces(img * .92); L = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]                                          # split-tone: teal-blue shadows, golden highlights
    x = x + (1 - L) ** 3 * np.array([-.012, .002, .020], np.float32) + L ** 2 * np.array([.022, .008, -.020], np.float32) * (1 - .7 * fz); x = L + (x - L) * 1.13; x = np.clip(x, 0, 1) ** (1 / 2.2); x = np.clip(x + (x - .5) * .07 * (1 - np.abs(2 * x - 1)), 0, 1)
    x = x.astype(np.float32)
    if w != W: x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4)
    x = np.clip(x + (x - cv2.GaussianBlur(x, (0, 0), 1.1)) * .35, 0, 1)                                                              # detail
    M = lambda s_: np.float32([[s_, 0, W / 2 * (1 - s_)], [0, s_, H / 2 * (1 - s_)]]); ca = .0009 + .0022 * float(np.exp(-abs(g - 22.7) * 3) + np.exp(-abs(g - 74.2) * 3) + np.exp(-abs(g - 103.4) * 3)); x[..., 0] = cv2.warpAffine(x[..., 0], M(1 + ca), (W, H), borderMode=cv2.BORDER_REFLECT); x[..., 2] = cv2.warpAffine(x[..., 2], M(1 - ca), (W, H), borderMode=cv2.BORDER_REFLECT)
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32); x *= (1 - .30 * np.clip((xx ** 2 * .8 + yy ** 2 * .7), 0, 1.5) ** 1.5)[..., None]
    x += np.random.default_rng(idx).normal(0, .010, (H, W, 1)).astype(np.float32) * (1 - .5 * x)
    fl = float(np.exp(-((g - 22.45) / .10) ** 2) * .55 + np.exp(-((g - 74.05) / .09) ** 2) * .4 + (sm(g, 104.4, 104.95) if g < 105 else 1 - sm(g, 105., 105.5)) * .95 + sm(g, 21.7, 22.) * (g < 22) * .8 + .8 * (1 - sm(g, 22., 22.18)) * (g >= 22)); x = x * (1 - fl) + np.array([1., .95, .84], np.float32) * fl
    for key, a, bb, c, d in (("title", .9, 1.9, 3.9, 4.7), ("quote", 116.2, 117., 119.1, 119.7)):
        k = float(sm(g, a, bb) * (1 - sm(g, c, d)))
        if k > .002: m = text_layer(key); sh = cv2.GaussianBlur(m, (0, 0), 16); x = x * (1 - np.clip(sh * 1.5, 0, .74) * k)[..., None]; gl = cv2.GaussianBlur(m, (0, 0), 7) * .35; col = np.array([1., .86, .56], np.float32) if key == "title" else np.array([1., .96, .88], np.float32); x = x * (1 - m[..., None] * k) + col * (m + gl)[..., None] * k
    x = x * float(sm(g, 0, .7) * (1 - sm(g, 119.25, 119.95)))
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)


def shot_of(g): return next((s for s, a, b, _ in SHOTS if a <= g + 1e-6 < b), SHOTS[-1][0])
def load(p, i): return finish(*read(p), i / FPS, shot_of(i / FPS), i)
def job(a): return load(*a)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--frames", default=f"{HERE}/build/frames"); a.add_argument("--out", default=f"{HERE}/build/picture.mp4"); a.add_argument("--sheet"); a.add_argument("--cols", type=int, default=3); a.add_argument("--range", type=float, nargs=2, default=(0, DURATION)); a.add_argument("--crf", default="17"); a = a.parse_args(); fs = sorted(glob.glob(f"{a.frames}/f*.exr"))
    if a.sheet:
        t = []
        for p in fs: i = int(os.path.basename(p)[1:6]); im = Image.fromarray(load(p, i)).resize((640, 360), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f"{shot_of(i / FPS)} {i / FPS:.1f}s", fill="white", stroke_width=2, stroke_fill="black"); t.append(im)
        n = a.cols; S = Image.new("RGB", (640 * n, 360 * ((len(t) + n - 1) // n))); [S.paste(im, (k % n * 640, k // n * 360)) for k, im in enumerate(t)]; S.save(a.sheet); return
    idx = range(round(a.range[0] * FPS), round(a.range[1] * FPS)); miss = [i for i in idx if not os.path.exists(f"{a.frames}/f{i:05d}.exr")]
    if miss: sys.exit(f"{len(miss)} frames missing, first {miss[:5]}")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", a.crf, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for im in ex.map(job, [(f"{a.frames}/f{i:05d}.exr", i) for i in idx], chunksize=4): ff.stdin.write(im.tobytes())
    ff.stdin.close(); sys.exit(ff.wait())


if __name__ == "__main__": main()
