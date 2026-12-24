# Animato Studio

2D animation production with Remotion, React and TypeScript. First film: *The Haunted House*.

## Start

Needs Node.js 20.19+, 22.13+ or 24+.

```console
cd haunted-house
npm install
npm run dev       # preview in Remotion Studio, http://localhost:3000
npm run render    # writes out/main.mp4 (1920x1080, 24 fps, 30 s, H.264)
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
| `src/characters`, `src/engine`, `scenes`, `tools`, `public/audio` | Animation work in progress, not connected yet |

Remotion is free for individuals and companies of up to 3 people; larger companies need a [licence](https://www.remotion.dev/docs/license).
