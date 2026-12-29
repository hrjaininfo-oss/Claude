# THE LAST PHONE CALL

A Hindi psychological thriller in three connected vertical episodes (1080 × 1920, 24 fps).

| Episode | File |
|---|---|
| Part 1 – The Call From Tomorrow | `out/The_Last_Phone_Call_Part_1.mp4` |
| Part 2 – Who Else Is In The Room? | `out/The_Last_Phone_Call_Part_2.mp4` |
| Part 3 – Who Is The Real Aarav? | `out/The_Last_Phone_Call_Part_3.mp4` |
| Joined film (about 210 MB, too large for GitHub; `tools/encode.sh` makes it from the parts) | `out/The_Last_Phone_Call_Full_Film.mp4` |

Matching `.srt` files are next to each video. Hindi captions are also burned into the picture.

## Documents

1. [Production architecture](docs/01_PRODUCTION_ARCHITECTURE.md)
2. [Asset list](docs/02_ASSET_LIST.md)
3. [Storyboard and shot list](docs/03_STORYBOARD.md)

## Folders

| Folder | Contents |
|---|---|
| `production/` | Script with captions and pauses; exported timeline |
| `blender/` | Scripts that build textures, sets, characters and light maps |
| `assets/` | Models, textures, light maps, voices |
| `src/` | Renderer, materials, characters, poses, all 81 shots |
| `audio/` | Voice generation, lip-sync alignment, sound effects, score and mix |
| `tools/` | Local server, frame renderer, encoder, document generator |

## Watch it live or re-render

```bash
npm install                          # three.js
node tools/server.cjs 8080           # open http://localhost:8080 in a browser with a GPU: play, scrub, jump to a shot
node tools/render.cjs all --procs 4  # render every frame (resumes if interrupted; needs Playwright with Chromium)
python audio/mix.py                  # rebuild the three mixes (numpy, scipy, soundfile, ffmpeg)
tools/encode.sh                      # make the MP4 files
```

To change one shot, edit it in `src/shots.js`, then run `node tools/render.cjs 2 --shots 2.18 --force` and `tools/encode.sh`.
To change a line, edit `production/script.json`, then run `audio/tts.py speak <id>` and `audio/align.py <id>`.
