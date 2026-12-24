import { clamp, lerp } from "./math";

/** Multiplies a colour by the light of the scene. */
export const tint = (hex: string, [r, g, b]: number[]) => {
  const h = hex.length === 4 ? hex.replace(/#(.)(.)(.)/, "#$1$1$2$2$3$3") : hex;
  const v = (i: number, k: number) => Math.round(clamp(parseInt(h.slice(i, i + 2), 16) * k, 0, 255));
  return `rgb(${v(1, r)},${v(3, g)},${v(5, b)})`;
};
export const mixLight = (a: number[], b: number[], k: number) => a.map((v, i) => lerp(v, b[i], k));
export const NIGHT = [0.74, 0.78, 1.02];
export const FLASH = [1.12, 1.2, 1.4];
