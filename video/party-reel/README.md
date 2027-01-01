# Party reel (Remotion + FFmpeg)

Beat-synced 1080x1920 reel. Footage and renders are git-ignored because they show private individuals.

1. Put the clips in `footage/` (`IMG_8505/8509/8511/8514/8520/8521.mp4`, `Reel_2_Party_Moments.mov`).
2. `npm ci` and `pip install numpy scipy`; FFmpeg needs `vidstab` and `rubberband`.
3. `npm run build` writes `out/Party_Reel_HD.mp4` and `out/Party_Reel_WhatsApp.mp4`.

- `src/edl.json`: the edit. Shot order, in-points, length in beats, transition, grade.
- `src/Titles.tsx`: on-screen text.
- `scripts/`: stabilise, cut and grade, audio mix.

After changing `edl.json`, run `npm run build` again, or `npm run studio` to preview in the browser.
