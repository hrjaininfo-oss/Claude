import type { FaceName } from "../characters/expressions";
import type { PoseName } from "../characters/poses";

export type CharacterId = "rahul" | "aman" | "sameer";
export type Speaker = CharacterId | "narrator";

export type CharacterTrack = {
  id: CharacterId;
  x: number;
  y: number;
  scale: number;
  moves: { from: number; to: number; x: number; gait: "walk" | "run" }[];
  facing: { at: number; dir: 1 | -1 }[];
  poses: { at: number; pose: PoseName; blend?: number }[];
  /** look: where the pupils point (-1..1). turn: head turn, -1 back .. 1 forward */
  faces: { at: number; face: FaceName; look?: [number, number]; turn?: number; blend?: number }[];
  jumps?: { at: number; dur: number; height: number }[];
  torch?: boolean;
};

export type CameraKey = { at: number; x: number; y: number; zoom: number; ease?: string; cut?: boolean };

export type Scene = {
  id: string;
  title: string;
  durationSec: number;
  background: string;
  music: { file: string; volume: number };
  camera: CameraKey[];
  shake: { at: number; dur: number; amount: number }[];
  /** Named effect curves read by the background and lighting (door, ghost, flash ...) */
  effects: Record<string, [number, number][]>;
  characters: CharacterTrack[];
  dialogue: { id: string; by: Speaker; at: number; text: string }[];
  footsteps: number;
  sfx: { file: string; at: number; volume: number; dur?: number }[];
};

export type LipLine = { duration: number; visemes: [string, number, number][]; energy: number[] };
export type LipSync = Record<string, LipLine>;
