# Animato Studio

2D animation production with Remotion, React and TypeScript. First film: *The Haunted House*.

## Start

Needs Node.js 20.19+, 22.13+ or 24+.

```console
cd haunted-house
npm install
npm run dev       # preview in Remotion Studio, http://localhost:3000
npm run render    # writes out/main.mp4 (1920x1080, 24 fps, 30 s, H.264)
npm run voice -- test-scene         # Hindi voices + lip-sync (needs: pip install kokoro-onnx onnx soundfile)
npm run render:scene -- test-scene  # one scene, mastered sound, to renders/test-scene.mp4 (needs ffmpeg)
npm run still     # writes one frame to out/main.png
npm run verify    # checks package versions, lint and types
```

The first render downloads a headless Chrome. To use an installed one, set `REMOTION_BROWSER` to its path.

## Files

| Path | Purpose |
| --- | --- |
| `src/index.ts` | Remotion entry point |
| `src/Root.tsx` | Registers the compositions |
| `src/Composition.tsx` | Basic `Main` composition |
| `src/config.ts` | Resolution, frame rate, duration |
| `src/preview/PreviewPlayer.tsx` | Embeddable player for a web page |
| `scenes/<id>/scene.json` | One scene as data: dialogue, acting, camera, effects, sound. Edit this to change a scene |
| `scenes/voices.json` | Voice, speed and pitch of each character |
| `src/characters` | Character library: designs, poses, expressions, mouth shapes, walk and run |
| `src/backgrounds` | Background library |
| `src/engine`, `src/scenes` | Camera, light, fog, sound mix and the scene player |
| `tools` | Voice + lip-sync, sound library (`npm run sfx`, needs numpy, scipy, soundfile) and scene renderer |
| `renders` | Finished scenes |

After changing dialogue text, run `npm run voice -- <scene>` again so the voice and lips match.
In Studio, open **Scenes** for the film and **Characters** for each model sheet.

Remotion is free for individuals and companies of up to 3 people; larger companies need a [licence](https://www.remotion.dev/docs/license).
