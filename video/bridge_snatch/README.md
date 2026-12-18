# Bridge Snatch: 3D short (18 s, 1280x720, 30 fps)

A man walks across a suspension bridge at sunset, looking at his phone. A hooded thief comes up behind him, takes his wallet and phone (shown in slow motion), and runs off. The man chases him, then stops with his hands on his head. The film ends on a safety message.

Files:
- `bridge_snatch.mp4`: the finished video, with a synthesised soundtrack
- `scene.html`: the Three.js scene (characters, bridge, timing, camera shots, captions)
- `render.js`: renders the scene frame by frame in headless Chromium
- `make_audio.py`: builds the soundtrack (ambience, footsteps, tension, impact, chase drums)

To rebuild:
```
npm i three@0.170.0            # in any folder
THREE_JS=<that folder>/node_modules/three/build/three.module.js node render.js frames 30
python3 make_audio.py frames/events.json audio.wav
ffmpeg -framerate 30 -i frames/f_%05d.png -i audio.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest bridge_snatch.mp4
```
