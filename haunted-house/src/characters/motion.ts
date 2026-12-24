import { clamp, lerp, noise, rand, rad, smooth, track } from "../engine/math";
import type { CharacterTrack, LipSync, Scene } from "../engine/types";
import { FACES, type Face } from "./expressions";
import { mouthAt, type Mouth } from "./mouth";
import { POSES, type Pose } from "./poses";

/** Gait definitions, in rig units. Distance per cycle = stride / stance, so planted feet never slide. */
export const GAITS = {
  walk: { stride: 146, stance: 0.6, lift: 26, arm: 27, elbow: 10, bob: 5, hipDrop: 5, lean: 3 },
  run: { stride: 176, stance: 0.35, lift: 74, arm: 58, elbow: 78, bob: 13, hipDrop: 20, lean: 15 },
};
export type GaitName = keyof typeof GAITS;
const cycle = (g: GaitName) => GAITS[g].stride / GAITS[g].stance;

export type Locomotion = { x: number; w: number; gait: GaitName; phase: number };

/** Position + step phase. Speed ramps up and down at both ends of a move. */
export const locomotion = (c: CharacterTrack, t: number): Locomotion => {
  let x = c.x;
  let last: Locomotion = { x, w: 0, gait: "walk", phase: 0 };
  for (const m of c.moves) {
    if (t < m.from) break;
    const d = m.to - m.from;
    const r = Math.min(0.35, d / 3);
    const u = clamp(t - m.from, 0, d);
    const vp = 1 / (d - r);
    const s = u < r ? (vp * u * u) / (2 * r) : u > d - r ? 1 - (vp * (d - u) ** 2) / (2 * r) : vp * (u - r / 2);
    const dist = (Math.abs(m.x - x) * s) / c.scale;
    last = { x: lerp(x, m.x, s), w: clamp(Math.min(u, d - u) / r), gait: m.gait, phase: dist / cycle(m.gait) + 0.12 };
    x = m.x;
  }
  return last;
};

/** Every moment a shoe touches the ground: used for footstep sounds and dust. */
export const footfalls = (c: CharacterTrack, end: number) => {
  const out: { at: number; x: number; gait: GaitName }[] = [];
  let prev = locomotion(c, 0);
  for (let t = 1 / 96; t < end; t += 1 / 96) {
    const n = locomotion(c, t);
    if (n.w > 0.3 && n.phase > prev.phase && Math.floor(n.phase * 2) > Math.floor(prev.phase * 2)) out.push({ at: t, x: n.x, gait: n.gait });
    prev = n;
  }
  return out;
};

export type Foot = { x: number; y: number; angle: number };
export const footAt = (phase: number, gait: GaitName): Foot => {
  const g = GAITS[gait];
  const p = phase - Math.floor(phase);
  const push = gait === "run" ? 48 : 34;
  if (p < g.stance) {
    const k = p / g.stance;
    const off = smooth(clamp((k - 0.62) / 0.38));
    return { x: g.stride * (0.5 - k), y: -off * push * 0.62, angle: k < 0.18 ? lerp(-16, 0, k / 0.18) : off * push };
  }
  const k = (p - g.stance) / (1 - g.stance);
  return {
    x: g.stride * (-0.5 + smooth(k)),
    y: -Math.sin(Math.PI * k) * g.lift - (1 - smooth(clamp(k * 2.2))) * push * 0.62,
    angle: lerp(push + (gait === "run" ? 22 : 6), -16, smooth(k)),
  };
};

export type RigState = {
  pose: Pose; face: Face; mouth: Mouth; look: [number, number]; turn: number; lid: number;
  loco: Locomotion; time: number; jump: number; tuck: number; dir: number; torch: boolean; talk: number;
};

export const blink = (t: number, seed: number) => {
  const slot = 2.3;
  const i = Math.floor(t / slot);
  const at = i * slot + 0.3 + rand(i + seed * 31) * 1.7;
  const double = rand(i * 3 + seed) > 0.75 ? 0.22 : -9;
  const one = (a: number) => clamp(1 - Math.abs(t - a - 0.06) / 0.075);
  return Math.max(one(at), one(at + double));
};

export const restMouth = (f: Face): Mouth => ({ open: f.open, width: f.width, round: 0, teeth: f.teeth, tongue: 0.4 });

/** Complete state of one character at time t. */
export const stateAt = (scene: Scene, lips: LipSync, c: CharacterTrack, t: number, seed: number): RigState => {
  const loco = locomotion(c, t);
  const pose = track(c.poses.map((p) => ({ at: p.at, value: POSES[p.pose], blend: p.blend })), t, 0.34);
  const f = track(
    c.faces.map((k) => ({ at: k.at, blend: k.blend, value: { face: FACES[k.face], lx: k.look?.[0] ?? 0.3, ly: k.look?.[1] ?? 0, turn: k.turn ?? 0.5 } })),
    t, 0.2, "power2.out",
  );

  let mouth = restMouth(f.face);
  let talk = 0;
  for (const d of scene.dialogue) {
    if (d.by !== c.id || !lips[d.id]) continue;
    const m = mouthAt(lips[d.id], t - d.at);
    if (!m) continue;
    talk = m.energy;
    mouth = { ...m, open: m.open + f.face.open * 0.18, width: m.width * lerp(1, f.face.width, 0.5) };
  }

  // jump: squash down, fly, land with a squash
  let jump = 0;
  let tuck = 0;
  let squash = 0;
  for (const j of c.jumps ?? []) {
    const k = (t - j.at) / j.dur;
    if (k > 0 && k < 1) { jump = 4 * j.height * k * (1 - k); tuck = Math.sin(Math.PI * k); }
    squash += 0.55 * Math.max(clamp(1 - Math.abs(t - j.at + 0.02) / 0.09), clamp(1 - Math.abs(t - j.at - j.dur - 0.05) / 0.13));
  }

  // turning round: a quick flip that eases through the middle
  let dir: number = c.facing[0].dir;
  for (const k of c.facing.slice(1)) if (t >= k.at) dir = lerp(dir, k.dir, smooth(clamp((t - k.at) / 0.16)));
  if (Math.abs(dir) < 0.62) dir = dir < 0 ? -0.62 : 0.62;

  return {
    pose: { ...pose, crouch: pose.crouch + squash }, face: f.face, mouth, look: [f.lx, f.ly], turn: f.turn, lid: f.face.eye > 1.3 ? 0 : blink(t, seed),
    loco, time: t + seed * 1.7, jump, tuck, dir, torch: !!c.torch, talk,
  };
};

export const polar = (deg: number, len: number) => ({ x: Math.sin(rad(deg)) * len, y: Math.cos(rad(deg)) * len });
export const shiver = (s: RigState, k: number) => noise(s.time * 19, k) * s.face.tremble;
