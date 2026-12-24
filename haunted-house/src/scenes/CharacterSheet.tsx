import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { DESIGNS } from "../characters/designs";
import { FACES, type FaceName } from "../characters/expressions";
import { Head } from "../characters/Head";
import { MOUTHS } from "../characters/mouth";
import { blink, restMouth, type Locomotion, type RigState } from "../characters/motion";
import { POSES, type PoseName } from "../characters/poses";
import { Rig } from "../characters/Rig";
import type { CharacterId } from "../engine/types";

export type SheetProps = { character: CharacterId };

const still: Locomotion = { x: 0, w: 0, gait: "walk", phase: 0 };
const state = (time: number, o: { face?: FaceName; pose?: PoseName; mouth?: string; loco?: Locomotion; turn?: number; jump?: number }): RigState => ({
  pose: POSES[o.pose ?? "idle"], face: FACES[o.face ?? "neutral"], mouth: o.mouth ? MOUTHS[o.mouth] : restMouth(FACES[o.face ?? "neutral"]),
  look: [0.3, 0], turn: o.turn ?? 0.5, lid: blink(time, 1), loco: o.loco ?? still, time, jump: o.jump ?? 0, tuck: (o.jump ?? 0) / 80, dir: 1, torch: false, talk: 0,
});

/** Asset library page: poses, walk, run, expressions and mouth shapes of one character, all moving. */
export const CharacterSheet: React.FC<SheetProps> = ({ character }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const d = DESIGNS[character];
  const label = (x: number, y: number, s: string) => <text x={x} y={y} textAnchor="middle" fontSize={20} fill="#4b4a63" fontFamily="sans-serif">{s}</text>;
  const bodies: [string, RigState][] = [
    ["walk", state(t, { pose: "walk", loco: { x: 0, w: 1, gait: "walk", phase: t * 1.1 } })],
    ["run", state(t, { pose: "run", face: "scared", loco: { x: 0, w: 1, gait: "run", phase: t * 1.8 } })],
    ["jump", state(t, { pose: "jumpScare", face: "terrified", jump: 80 * Math.max(0, Math.sin(t * 5)) })],
    ...(["idle", "torchPoint", "handsOnHips", "shrug", "dismiss", "think", "huddle", "pointScared", "recoil"] as PoseName[]).map((p): [string, RigState] => [p, state(t, { pose: p })]),
  ];
  return (
    <AbsoluteFill style={{ background: "#e6e3ee" }}>
      <svg viewBox="0 0 1920 1080">
        {bodies.map(([n, s], i) => (
          <g key={n}><g transform={`translate(${95 + i * 157} 420) scale(.52)`}><Rig s={s} d={d} /></g>{label(95 + i * 157, 462, n)}</g>
        ))}
        {(Object.keys(FACES) as FaceName[]).map((n, i) => (
          <g key={n}><g transform={`translate(${105 + i * 155} 610) scale(.68)`}><Head s={state(t, { face: n })} d={d} sway={0} turn={0.5} /></g>{label(105 + i * 155, 702, n)}</g>
        ))}
        {Object.keys(MOUTHS).map((n, i) => (
          <g key={n}><g transform={`translate(${105 + i * 170} 830) scale(.68)`}><Head s={state(t, { mouth: n })} d={d} sway={0} turn={0.5} /></g>{label(105 + i * 170, 922, n)}</g>
        ))}
        {[-1, -0.5, 0, 0.5, 1].map((turn, i) => <g key={turn} transform={`translate(${105 + i * 120} 1010) scale(.45)`}><Head s={state(t, { turn })} d={d} sway={0} turn={turn} /></g>)}
        <text x={1820} y={1040} textAnchor="end" fontSize={44} fontWeight={800} fill={d.topShade} fontFamily="sans-serif">{character.toUpperCase()}</text>
      </svg>
    </AbsoluteFill>
  );
};
