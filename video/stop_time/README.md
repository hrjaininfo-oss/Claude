# THE BOY WHO COULD STOP TIME

A 2-minute 3D animated short, generated entirely from code: no downloaded models, images or animation.
Blender (as the `bpy` Python module) renders it with the Cycles path tracer.

**Finished film:** `the_boy_who_could_stop_time.mp4` (1920×1080, 24 fps, 120 s, stereo, optional English subtitles).

## Make it again

```bash
apt-get install fluidsynth fluid-soundfont-gm ffmpeg
pip install bpy numpy scipy scikit-image opencv-python-headless OpenEXR pillow mido soundfile

python -m stoptime.voice        # 1. Hindi voices + lip-sync data from voice_takes/
./render_all.sh                 # 2. all 2,880 frames; safe to stop and restart
python -m stoptime.audio        # 3. orchestra, sound effects, final mix
python -m stoptime.post         # 4. fog, bloom, ACES, grade, titles
./package.sh                    # 5. picture + sound + subtitles -> MP4
```

`bpy` needs the Python version it was built for (5.3 needs Python 3.13).

To use human actors, replace `voice_takes/d1.flac` to `d10.flac` with recordings of the same lines, run steps 1 and 2, then delete and re-render the frames where the characters speak.

| Quality | Internal size | Samples | Use |
|---|---|---|---|
| `preview` | 640×360 | 4 | checking a pose: `python render.py s14 --quality preview --at 2.5` |
| `draft` | 960×540 | 6 | checking movement |
| `film` | 1280×720, upscaled to 1080p | 4 + denoise | **the delivered film** |
| `film1080` | 1920×1080 | 4 + denoise | native 1080p, about twice as slow |
| `ultra` | 1920×1080 | 64 + denoise | strong workstation |

`python render.py s14 --blend` saves a shot as an editable `.blend` with rig, camera, lights and keyframes.

## Where things are

| File | What it does |
|---|---|
| `stoptime/script.py` | shot list, dialogue, voices: change words and timing here |
| `stoptime/shots.py` | direction of all 29 shots: acting, camera, light, effects |
| `stoptime/character.py` | sculpting, skin weights, IK/FK rig, face; Aarav, sister, mother, father, passers-by |
| `stoptime/anim.py` | walk and run cycles, easing, blinking, lip-sync, camera |
| `stoptime/city.py`, `shop.py`, `vehicles.py`, `watch.py` | procedural sets and props |
| `stoptime/foliage.py` | instanced trees, bushes, grass, flowers, wind |
| `stoptime/vfx.py` | particles, rings, shockwave, water, birds, debris |
| `stoptime/materials.py`, `textures.py` | PBR materials and generated texture maps |
| `voice_takes/`, `tools/record_voices.py` | the ten Hindi voice takes, and how they were generated |
| `stoptime/audio.py`, `voice.py` | score, sound design, mix, Hindi speech |
| `stoptime/post.py` | film finishing |

## What each requested technique really is

| Asked for | How it is done here |
|---|---|
| Noise displacement | Multi-octave noise shapes lawns, clothing and droplets as geometry; a Displace modifier deforms the shockwave; Geometry Nodes noise moves leaves |
| Procedural modelling | Every building, road, lamp, shop and prop is generated; people and vehicles are sculpted from signed-distance fields |
| Instanced foliage | Geometry Nodes point instancing, random rotation/scale, wind, and lighter trees beyond 22 m. Instancing is in Cycles on the CPU, not a GPU |
| PBR materials | Principled BSDF with generated albedo, roughness, normal/height and AO maps, metallic and emission |
| Shadow mapping | **Not used in the film.** Cycles traces soft and contact shadows directly. `--engine EEVEE` switches to Blender's shadow-map renderer (basic path, not tuned for this film) |
| Volumetric light | Real scattering volume inside the shop. The street haze is depth-based fog added in finishing, not a volume |
| Particles | Positions computed per frame in NumPy, rendered as emissive spheres (not GPU simulated) |
| Ambient occlusion | From the ray tracer's ambient term, plus AO texture maps |
| Depth of field, motion blur | Real lens focus in every shot; motion blur on the fast-action shots only |
| Bloom, ACES, grade, vignette, chromatic aberration | `post.py`, on HDR frames; ACES is the fitted RRT/ODT curve |
| Cascaded shadow maps, vertex shaders | Real-time engine features; no equivalent needed in a path tracer |
| Lip-sync | Mouth shapes driven by loudness and vowel tone of the recorded line, not by phoneme alignment |

In `.blend` files, characters, cameras, vehicles, rings and lights are keyframed. Sparks and fountain water are computed by Python during rendering, so they stay still when you scrub in Blender.

## Credits
Voices: synthetic, generated with AI4Bharat Indic-TTS (native Hindi reference) and VoxCPM2 (Apache 2.0, acting). Instruments: FluidR3 GM soundfont (MIT). Fonts: Noto Sans Devanagari, Rozha One, Cinzel (SIL OFL).
