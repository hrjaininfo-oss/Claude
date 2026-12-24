import { ease, lerp, noise } from "./math";
import type { Scene } from "./types";

export type Cam = { x: number; y: number; zoom: number; roll: number };

/** Camera at time t. cut = jump straight to the key; otherwise glide there from the key before it. */
export const cameraAt = (scene: Scene, t: number): Cam => {
  const k = scene.camera;
  let i = 0;
  while (i + 1 < k.length && (k[i + 1].cut ? t >= k[i + 1].at : t >= k[i].at && k[i + 1].at <= t)) i++;
  const a = k[i]; const b = k[i + 1];
  const p = b && !b.cut ? ease(b.ease ?? "sine.inOut", (t - a.at) / (b.at - a.at)) : 0;
  const c = { x: lerp(a.x, b?.x ?? a.x, p), y: lerp(a.y, b?.y ?? a.y, p), zoom: lerp(a.zoom, b?.zoom ?? a.zoom, p), roll: 0 };
  // slight hand-held drift, plus hits from scene.shake
  c.x += noise(t * 0.7, 1) * 5 / c.zoom; c.y += noise(t * 0.8, 2) * 4 / c.zoom;
  for (const s of scene.shake) {
    if (t < s.at || t > s.at + s.dur) continue;
    const amp = (s.amount * (1 - (t - s.at) / s.dur) ** 2) / c.zoom;
    c.x += noise(t * 17, 3) * amp; c.y += noise(t * 19, 4) * amp; c.roll += noise(t * 13, 5) * amp * 0.04;
  }
  return c;
};

/** SVG transform for a layer. depth 1 = where the characters stand, 0 = infinitely far, >1 = in front. */
export const layer = (c: Cam, depth: number) => {
  const z = 1 + (c.zoom - 1) * depth;
  const x = 960 + (c.x - 960) * depth; const y = 540 + (c.y - 540) * depth;
  return `translate(960 540) rotate(${c.roll.toFixed(3)}) scale(${z.toFixed(4)}) translate(${(-x).toFixed(2)} ${(-y).toFixed(2)})`;
};

export const curve = (pts: [number, number][] | undefined, t: number) => {
  if (!pts?.length) return 0;
  let i = 0;
  while (i + 1 < pts.length && pts[i + 1][0] <= t) i++;
  const b = pts[i + 1];
  return b && t > pts[i][0] ? lerp(pts[i][1], b[1], (t - pts[i][0]) / (b[0] - pts[i][0])) : pts[i][1];
};
