# THE HAUNTED HOUSE (भूतिया हवेली)

A 3 min 45 s 2D animated horror short in Hindi. 1920×1080, 24 fps, stereo.
Finished film: `the_haunted_house.mp4` (Hindi and English subtitle tracks are included, off by default; also as `.srt`).

| File | What it is |
|---|---|
| `story.py` | Screenplay: 41 shots, dialogue, casting |
| `voices.py` | Hindi voice recording + phoneme-timed lip-sync (`lipsync.json`) |
| `timeline.py` | Lays shots out from the real line lengths; writes subtitles |
| `anim/` | Animation: `lib.js` (ink, cel light, fog), `chars.js` (rigged cast), `sets.js` (painted sets), `shots.js` (direction) |
| `render.js` | Renders shots; `node render.js --still out reveal:7` for one frame |
| `audio.py` | Original score, effects and voice processing, all synthesised |
| `footsteps.py` | Footsteps per surface and character, timed to the animated feet |
| `build.sh` | Rebuilds everything |

To change a line: edit `story.py`, then run `build.sh`. To change one shot: edit it in `anim/shots.js`, run
`node render.js <shot id>`, then `SKIP_VOICES=1 SKIP_RENDER=1 ./build.sh`.

To change only the sound: edit `audio.py` or `footsteps.py`, then `AUDIO_ONLY=1 SKIP_VOICES=1 SKIP_RENDER=1 ./build.sh`.

Needs: Node + Playwright (Chromium), ffmpeg, espeak-ng, `pip install numpy scipy soundfile onnx onnxruntime misaki phonemizer-fork espeakng-loader`,
and `KOKORO_DIR` pointing at the unpacked `kokoro-multi-lang-v1_0` bundle from the sherpa-onnx `tts-models` release.

Credits: voices by the Kokoro-82M model (Apache-2.0). Fonts Creepster, Rozha One, Kalam, Tiro Devanagari Hindi (SIL OFL 1.1).
