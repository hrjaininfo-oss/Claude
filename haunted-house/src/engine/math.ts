import gsap from "gsap";

export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const ramp = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const smooth = (k: number) => k * k * (3 - 2 * k);
export const rad = (deg: number) => (deg * Math.PI) / 180;

/** Any GSAP ease by name, e.g. "back.out(1.6)". GSAP is evaluated per frame, never on a clock, so renders are repeatable. */
export const ease = (name: string, k: number) => gsap.parseEase(name)(clamp(k));

/** Repeatable pseudo-random number in 0..1 */
export const rand = (seed: number) => {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
/** Smooth noise in -1..1 */
export const noise = (t: number, seed = 0) => {
  const i = Math.floor(t);
  return lerp(rand(i + seed * 57), rand(i + 1 + seed * 57), smooth(t - i)) * 2 - 1;
};

export type P = { x: number; y: number };
export const f1 = (n: number) => Math.round(n * 10) / 10;

/** Joins numeric fields of two objects; other fields switch half way. */
export const mix = <T extends object>(a: T, b: T, k: number): T => {
  const out: Record<string, unknown> = {};
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const x = (a as Record<string, unknown>)[key];
    const y = (b as Record<string, unknown>)[key];
    if (typeof x === "number" && typeof y === "number") out[key] = lerp(x, y, k);
    else if (x && y && typeof x === "object" && typeof y === "object") out[key] = mix(x, y, k);
    else out[key] = k < 0.5 ? x : y;
  }
  return out as T;
};

/** Value of a list of keys at time t. Every key eases in from whatever was showing when it started. */
export const track = <T extends object>(
  keys: { at: number; value: T; blend?: number; ease?: string }[],
  t: number,
  blend = 0.3,
  easeName = "back.out(1.3)",
): T => {
  let cur = keys[0].value;
  for (let i = 1; i < keys.length && keys[i].at <= t; i++) {
    const until = i + 1 < keys.length && keys[i + 1].at <= t ? keys[i + 1].at : t;
    const d = keys[i].blend ?? blend;
    cur = mix(cur, keys[i].value, d <= 0 ? 1 : ease(keys[i].ease ?? easeName, (until - keys[i].at) / d));
  }
  return cur;
};
