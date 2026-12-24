import { clamp, lerp } from "../engine/math";
import type { LipLine } from "../engine/types";

/** Mouth-shape library. The letters are the visemes written by tools/voice.py. */
export type Mouth = { open: number; width: number; round: number; teeth: number; tongue: number };
const m = (open: number, width: number, round = 0, teeth = 0, tongue = 0): Mouth => ({ open, width, round, teeth, tongue });

export const MOUTHS: Record<string, Mouth> = {
  X: m(0, 1), // rest
  M: m(0, 0.9), // म प ब भ
  F: m(0.16, 0.95, 0, 1), // व फ
  A: m(1, 1.02, 0, 0.5, 0.35), // आ अ
  E: m(0.56, 1.16, 0, 0.7, 0.3), // ए ऐ
  I: m(0.32, 1.26, 0, 1), // इ ई य
  O: m(0.74, 0.7, 0.8, 0.1), // ओ औ
  U: m(0.4, 0.5, 1), // उ ऊ
  S: m(0.22, 1.1, 0, 1), // स श च ज
  L: m(0.42, 1, 0, 0.6, 1), // त द न ल र
  K: m(0.36, 1, 0, 0.4, 0.2), // क ग ह
};

const shapeAt = (line: LipLine, t: number) => {
  const i = line.visemes.findIndex(([, a, b]) => t >= a && t < b);
  if (i < 0) return "X";
  const [v, a, b] = line.visemes[i];
  // the tiny gaps between words do not close the mouth
  return v === "X" && b - a < 0.13 && i > 0 ? line.visemes[i - 1][0] : v;
};

/** Mouth at time t (seconds into the line). Returns null when the line is not being spoken. */
export const mouthAt = (line: LipLine, t: number): (Mouth & { energy: number }) | null => {
  if (t < -0.06 || t > line.duration + 0.08) return null;
  const energy = line.energy[clamp(Math.round(t * 48), 0, line.energy.length - 1)] ?? 0;
  const out = { open: 0, width: 0, round: 0, teeth: 0, tongue: 0 };
  // lips move slightly ahead of the sound; neighbours are blended so shapes flow into each other
  for (const [dt, w] of [[-0.02, 0.2], [0.015, 0.55], [0.05, 0.25]]) {
    const s = MOUTHS[shapeAt(line, t + dt)];
    for (const k of Object.keys(out) as (keyof Mouth)[]) out[k] += s[k] * w;
  }
  out.open *= lerp(0.62, 1.12, clamp(energy));
  if (shapeAt(line, t + 0.015) === "M") out.open *= 0.12;
  return { ...out, energy };
};
