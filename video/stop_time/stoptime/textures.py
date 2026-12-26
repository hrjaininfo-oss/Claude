"""Procedural tileable PBR texture sets (albedo, roughness, normal, AO, height)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "build", "textures")
FONTS = os.path.join(HERE, "fonts")
N = 1024


def fnoise(seed, beta=1.6, lo=1, hi=400, aniso=(1, 1)):
    """Tileable spectral noise, normalised to 0..1."""
    r = np.random.default_rng(seed)
    fx = np.fft.fftfreq(N) * N * aniso[0]; fy = np.fft.fftfreq(N) * N * aniso[1]
    k = np.hypot(*np.meshgrid(fx, fy)); amp = np.where((k >= lo) & (k <= hi), np.maximum(k, 1) ** -beta, 0)
    n = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * amp).real
    a, b = np.percentile(n, [1, 99]); return np.clip((n - a) / (b - a), 0, 1)


def wrapblur(a, s): return gf(a, s, mode="wrap")


def grid(nx, ny, gap, offset=0.5, seed=0, soft=2.0):
    """Brick / paver layout -> (height mask 0..1, per-cell random)."""
    y, x = np.mgrid[0:N, 0:N] / N; r = np.random.default_rng(seed)
    row = np.floor(y * ny).astype(int); xs = x * nx + (row % 2) * offset
    col = np.floor(xs).astype(int) % nx; fx = xs % 1; fy = (y * ny) % 1
    d = np.minimum(np.minimum(fx, 1 - fx) / nx, np.minimum(fy, 1 - fy) / ny)
    return np.clip((d - gap) / (soft / N * 2), 0, 1), r.random((ny, nx))[row, col]


def save_set(name, albedo, rough, height, strength=4.0):
    os.makedirs(OUT, exist_ok=True)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nrm = np.stack([-gx * nz, gy * nz, nz], -1) * 0.5 + 0.5
    ao = np.clip(1 - 2.2 * np.maximum(wrapblur(height, 9) - height, 0), 0.25, 1)
    for k, a in dict(albedo=albedo, rough=rough, normal=nrm, ao=ao, height=height).items():
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{OUT}/{name}_{k}.png")


def build_sets():
    if os.path.exists(f"{OUT}/leafy_height.png"): return
    f1, f2, f3 = fnoise(1, 1.5), fnoise(2, 0.6, 30, 500), fnoise(3, 2.2, 1, 40)
    # asphalt: fine aggregate + stains + hairline cracks
    crack = np.clip(1 - np.abs(fnoise(4, 1.9, 2, 200) - 0.5) * 90, 0, 1) * (f3 > .62)
    a = 0.62 + .26 * (f2 - .5) + .22 * (f3 - .5) - .3 * crack
    save_set("asphalt", a, .72 + .25 * f2 - .22 * (f3 > .7) * (f3 - .7) * 3, f2 * .5 + f3 * .2 - crack * .6, 2.2)
    # sidewalk pavers
    m, r = grid(4, 4, .006, 0.5, 5); h = m * (.75 + .15 * r) + .1 * f2
    save_set("pavers", (.62 + .3 * r) * (.55 + .45 * m) + .16 * (f1 - .5), .85 - .15 * m, h, 5)
    # painted plaster with weathering streaks
    streak = fnoise(6, 1.3, 2, 300, (.06, 1))
    save_set("plaster", .86 + .14 * f1 - .20 * np.clip(streak - .62, 0, 1) * f3 * 2, .78 + .2 * f2, .35 * f1 + .25 * f2 + .2 * f3, 2.2)
    m, r = grid(8, 20, .0035, .5, 7); h = m * (.8 + .2 * r) + .15 * f2
    save_set("brick", (.6 + .4 * r) * (.5 + .5 * m) + .2 * (f1 - .5), .9 - .1 * m, h, 5)
    # wood grain along X, planks
    g = fnoise(8, 1.2, 1, 500, (1, .05)); m, r = grid(1, 6, .002, 0, 9)
    save_set("wood", (.55 + .4 * g) * (.8 + .3 * r) * (.4 + .6 * m), .42 + .35 * (1 - g), g * .5 + m * .5, 3)
    # knit fabric and denim twill
    y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi
    k = (np.abs(np.sin(x * 32 + .9 * np.sin(y * 64))) ** .7) * (.75 + .25 * np.sin(y * 64))
    save_set("knit", .93 + .035 * k + .08 * (f1 - .5), .9 - .05 * k, k * .8 + f2 * .2, 2)
    t = .5 + .5 * np.sin((x + y) * 90)
    save_set("denim", .62 + .22 * t * f2 + .34 * f1, .86 - .1 * t, t * .5 + f2 * .5, 1.5)
    save_set("metal", .9 + .1 * f1, .24 + .22 * f1 * f3 + .1 * f2, .5 * f1, .8)
    pore = np.clip((wrapblur(np.random.default_rng(77).random((N, N)), 2.2) - .5) * 9 + .5, 0, 1)
    save_set("skin", .93 + .07 * f1 - .02 * (1 - pore), .70 + .10 * pore + .12 * f1, pore * .10 + .3 * f1, 1.2)
    save_set("leafy", .55 + .45 * f1, .55 + .3 * f2, f1, 3)


def font(n, s): return ImageFont.truetype(f"{FONTS}/{n}.ttf", s)


SIGNS = [("प्राचीन घड़ियाँ", "ANTIQUE WATCHES", "#2b1a12", "#f0c25a"), ("शर्मा मिष्ठान्न", "SWEETS & SNACKS", "#8e1f2d", "#ffe9b8"),
         ("राजू किराना स्टोर", "GENERAL STORE", "#14506a", "#fff3d6"), ("चाय अड्डा", "CHAI ADDA", "#b5521b", "#fff0cf"),
         ("ज्ञान पुस्तक भंडार", "BOOKS", "#1f5a3c", "#ffe08a"), ("मोहन टेलर्स", "SINCE 1962", "#4a2a63", "#ffd9ec"),
         ("फूलों की दुकान", "FLOWERS", "#2f6d5a", "#ffd0c2"), ("न्यू स्टार मोबाइल", "MOBILE POINT", "#16305e", "#ffd34d")]


def build_signs():
    os.makedirs(OUT, exist_ok=True)
    for i, (h, e, bg, fg) in enumerate(SIGNS):
        im = Image.new("RGB", (1024, 224), bg); d = ImageDraw.Draw(im)
        d.rectangle([12, 12, 1011, 211], outline=fg, width=5); d.rectangle([22, 22, 1001, 201], outline=fg, width=1)
        d.text((512, 92), h, font=font("RozhaOne_400Regular", 104), fill=fg, anchor="mm")
        d.text((512, 176), e, font=font("Cinzel_700Bold", 34), fill=fg, anchor="mm")
        im.save(f"{OUT}/sign_{i}.png")
    # Watch / clock dial
    S = 1024; im = Image.new("RGB", (S, S), "#f6ead0"); d = ImageDraw.Draw(im); c = S / 2
    for r, w in ((500, 10), (470, 3), (330, 3)): d.ellipse([c - r, c - r, c + r, c + r], outline="#3a2412", width=w)
    for k in range(60):
        a = k * np.pi / 30; r1 = 446 if k % 5 else 432; s, co = np.sin(a), -np.cos(a)
        d.line([c + s * r1, c + co * r1, c + s * 468, c + co * 468], fill="#3a2412", width=4 if k % 5 else 11)
    for k, t in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
        a = k * np.pi / 6; g = Image.new("L", (260, 130)); ImageDraw.Draw(g).text((130, 65), t, font=font("Cinzel_700Bold", 82), fill=255, anchor="mm")
        g = g.rotate(-np.degrees(a), expand=True, resample=Image.BICUBIC)
        im.paste("#2a190c", (int(c + np.sin(a) * 382 - g.width / 2), int(c - np.cos(a) * 382 - g.height / 2)), g)
    im.save(f"{OUT}/dial.png")
    # Warning text shown on the watch glass (emission mask)
    im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im)
    for y, t, s in ((c - 112, "ONE", 150), (c + 4, "CHANCE", 142), (c + 124, "LEFT", 150)):
        d.text((c, y), t, font=font("Cinzel_700Bold", s), fill=255, anchor="mm")
    for r in (452, 436): d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=6)
    im.save(f"{OUT}/warning.png")
    # Truck front plate
    im = Image.new("RGB", (1024, 160), "#f2b81f"); d = ImageDraw.Draw(im)
    d.text((512, 84), "शुभ यात्रा", font=font("RozhaOne_400Regular", 112), fill="#a11313", anchor="mm"); im.save(f"{OUT}/truck.png")


def build_all(): build_sets(); build_signs()


if __name__ == "__main__": build_all()
