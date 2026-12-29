# Asset list

All paths are inside `assets/`. Everything is built by the scripts in `blender/` and can be regenerated.

## Models

| File | What it is | Used in | Triangles | Size |
|---|---|---|---|---|
| `aarav.glb` | Aarav (hero), also the double, the reflection and the patient | All parts | 316,744 | 19.7 MB |
| `doctor.glb` | Doctor: grey hair, glasses, stethoscope, white coat | Part 3 | 395,016 | 21.7 MB |
| `nurse.glb` | Nurse | Part 3 | 289,960 | 17.9 MB |
| `mother.glb` | Mother (inside the photograph) | Part 3 | 294,312 | 18.0 MB |
| `child.glb` | Aarav as a child (inside the photograph) | Part 3 | 316,024 | 19.8 MB |
| `bedroom.glb` | Bedroom and corridor | All parts | 142,020 | 4.7 MB |
| `hospital.glb` | Hospital ward | Part 3 (mirror and final act) | 88,956 | 2.9 MB |
| `exterior.glb` | House, garden, street lamp, foliage | Parts 1–2 | 51,830 | 2.1 MB |
| `props.glb` | Phone and photograph | All parts | 474 | 0.0 MB |

### Characters

- Shared base: 53-bone skeleton, facial shapes for speech and emotion, separate eyes, teeth, tongue, lashes, brows and strand-card hair.
- Aarav’s wardrobe is fixed: dark teal knit sweater, charcoal trousers, bare feet. As the patient he wears the hospital gown colours.

### Bedroom set (separately animated parts)

Door leaf with two knobs, curtains, ceiling fan, bulb, wall clock hands, digital clock, mirror, rain-streaked window. Static: bed, nightstand, water glass, shelf and books, rug, switchboard, boards, cracked plaster.

### Hospital set

Bed, IV stand with animated drip, patient monitor, ceiling panels, curtain, door, window.

### Exterior set

Two-storey house with lit window, street lamp, wet path, two tree types, bushes, grass.

## Texture sets (colour, normal, roughness)

`brick`, `concrete`, `doorpaint`, `fabric`, `floor`, `knit`, `metal`, `plaster`, `rug`, `soil`, `tile`, `wood`: procedural, in `assets/tex/`.

`skin_aarav`, `skin_doctor`, `skin_nurse`, `skin_mother`, `skin_child`: photographic skin colour and fine relief, prepared by `blender/build_skin_tex.py` from the CC0 MakeHuman skins.

## Baked light maps

`bedroom_lm_moon`, `bedroom_lm_lamp`, `bedroom_lm_corr`, `hospital_lm_ceil`, `hospital_lm_dawn`, `exterior_lm_street`.

## Screens (drawn live)

Incoming call (AARAV, DOCTOR), active call timer, unknown-number message, “SENT: TOMORROW – 12:07 AM” message, video player, digital clock, patient monitor, back of the photograph.

## Sound

- `assets/voice/`: 50 Hindi dialogue and narration lines, plus `lines.json` with timing and lip-sync.
- `assets/mix_1..3.m4a`: final mixes.
- `audio/sfx.py`: about 45 synthesised effects; `audio/mix.py`: rain, room tone and score.

## Third-party components and licences

| Component | Use | Licence |
|---|---|---|
| MakeHuman / MPFB base mesh and targets | Human body and face shapes | CC0 |
| MakeHuman skins (from the npm package `ara3d-data`) | Photographic skin textures | CC0 |
| three.js | WebGL library | MIT |
| Blender (`bpy`) | Modelling and light baking (tool only) | GPL |
| Kokoro-82M | Reference voices (tool only) | Apache-2.0 |
| Chatterbox Multilingual, Hindi model | Voice performance (tool only). Its output carries an inaudible AI-audio watermark | MIT |
| Noto Sans Devanagari | Captions and titles | OFL |
