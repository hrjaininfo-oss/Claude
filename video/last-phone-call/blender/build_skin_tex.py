#!/usr/bin/env python3
"""Stage B1b - photographic skin maps (MakeHuman skins, CC0) prepared for relighting.
   colour: baked-in shading is flattened so the scene lights do the work; height: fine creases and pores for the bump.
   usage: build_skin_tex.py <folder with skin_*.jpg>   ->  assets/tex/skin_<who>_{c,h}.webp"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tex")
MIX = {"aarav": [("young_caucasian_male2", .55), ("middleage_asian_male", .45)], "doctor": [("old_caucasian_male", .75), ("middleage_caucasian_male", .25)], "nurse": [("young_asian_female", 1)], "mother": [("middleage_asian_female", 1)], "child": [("young_caucasian_male", 1)]}
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
for who, parts in MIX.items():
    a = sum(np.asarray(Image.open(f"{SRC}/skin_{n}.jpg").convert("RGB"), float) / 255 * w for n, w in parts); L = lin(a)
    face = L[930:1180, 1690:1980].reshape(-1, 3); ref = np.median(face, 0)                       # cheek/forehead colour of the source
    y = L @ [.2126, .7152, .0722]; low = G(y, 70); yr = ref @ [.2126, .7152, .0722]; L = L * ((yr / low) ** .62)[..., None]
    L = L / ref * .30; Image.fromarray((np.clip(srgb(np.clip(L, 0, 1)), 0, 1) * 255).round().astype(np.uint8)).save(f"{OUT}/skin_{who}_c.webp", quality=90, method=6)
    ly = np.log(y + .02); h = (ly - G(ly, 14)) * .55 + (ly - G(ly, 3.0)) * .9; h = G(h, .7); h = np.clip(.5 + h * 1.1, 0, 1)
    Image.fromarray((h * 255).round().astype(np.uint8)).save(f"{OUT}/skin_{who}_h.webp", quality=92, method=6); print(who, "ref", ref.round(3), "height sd", h.std().round(3))
