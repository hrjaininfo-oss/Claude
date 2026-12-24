import React from "react";
import { clamp, f1, noise } from "../engine/math";
import type { Design } from "./designs";
import type { RigState } from "./motion";
import { Cel, OUTLINE, usePaint, useSafeId } from "./shapes";

const Eye: React.FC<{ x: number; sx: number; s: RigState; d: Design; far: boolean }> = ({ x, sx, s, d, far }) => {
  const id = useSafeId();
  const { tone } = usePaint();
  const f = s.face;
  const open = clamp(f.eye * (1 - s.lid * 1.05), 0, 1.4);
  const w = 17; const low = 13 * (1 - f.squint * 0.75);
  const top = low * 0.9 - (low * 0.9 + 25) * Math.min(open, 1.4) * (open < 0.02 ? 0 : 1);
  const lid = `M${-w},1C${-w * 0.92},${f1(top)} ${w * 0.92},${f1(top)} ${w},1`;
  const shape = `${lid}C${w * 0.85},${f1(low + 2)} ${-w * 0.85},${f1(low + 2)} ${-w},1Z`;
  const px = clamp(s.look[0] + shiver(s, 5), -1.1, 1.1) * 6.5;
  const py = s.look[1] * 6 - 3;
  const r = 9.5 * (0.45 + 0.55 * f.pupil);
  return (
    <g transform={`translate(${f1(x)} -4) scale(${sx} 1)`}>
      <clipPath id={id}><path d={shape} /></clipPath>
      <path d={shape} fill={tone("#fbfaf6")} />
      <g clipPath={`url(#${id})`}>
        <path d={shape} fill={tone("#b9bdd6")} transform="translate(0 -21)" opacity={0.75} />
        <circle cx={px} cy={py} r={r} fill={tone(d.iris)} />
        <circle cx={px} cy={py} r={r * 0.58} fill="#0a0709" />
        <circle cx={px - 3.2} cy={py - 3.6} r={3.1} fill="#fff" />
        <circle cx={px + 3} cy={py + 3} r={1.4} fill="#fff" opacity={0.8} />
      </g>
      <path d={lid} fill="none" stroke={tone(OUTLINE)} strokeWidth={5} strokeLinecap="round" />
      <path d={`M${-w + 5},${f1(low * 0.75)}Q0,${f1(low + 3)} ${w - 5},${f1(low * 0.75)}`} fill="none" stroke={tone(d.skinShade)} strokeWidth={2.5} strokeLinecap="round" />
      {open > 0.5 && <path d={`M${-w + 3},${f1(top * 0.62 - 9)}Q0,${f1(top * 0.8 - 10)} ${w - 3},${f1(top * 0.62 - 9)}`} fill="none" stroke={tone(d.skinShade)} strokeWidth={2.5} strokeLinecap="round" opacity={far ? 0.6 : 0.8} />}
    </g>
  );
};
const shiver = (s: RigState, k: number) => noise(s.time * 15, k) * 0.35 * s.face.tremble;

const MouthShape: React.FC<{ x: number; y: number; s: RigState; d: Design; turn: number }> = ({ x, y, s, d, turn }) => {
  const id = useSafeId();
  const { tone } = usePaint();
  const m = s.mouth; const f = s.face;
  const w = 23 * m.width * (1 - Math.abs(turn) * 0.12);
  const o = m.open * 29;
  const c = f.smile * 9 * (1 - m.round * 0.8);
  const corner = -c * 0.55;
  const skew = f.browSkew * 3;
  if (o < 2.2) {
    return (
      <g transform={`translate(${f1(x)} ${f1(y)})`}>
        <path d={`M${f1(-w)},${f1(corner + skew)}Q0,${f1(c * 1.25)} ${f1(w)},${f1(corner - skew)}`} fill="none" stroke={tone("#5c2420")} strokeWidth={4.5} strokeLinecap="round" />
        <path d={`M${-w * 0.35},${f1(c + 11)}Q0,${f1(c + 14)} ${w * 0.35},${f1(c + 11)}`} fill="none" stroke={tone(d.skinShade)} strokeWidth={3} strokeLinecap="round" />
      </g>
    );
  }
  const up = c * 0.8 - o * 0.3 - m.round * 4;
  const lo = c * 0.9 + o * 1.12;
  const shape = `M${f1(-w)},${f1(corner + skew)}C${f1(-w * 0.55)},${f1(up)} ${f1(w * 0.55)},${f1(up)} ${f1(w)},${f1(corner - skew)}C${f1(w * 0.95)},${f1(lo)} ${f1(-w * 0.95)},${f1(lo)} ${f1(-w)},${f1(corner + skew)}Z`;
  const mid = (up + lo) / 2;
  const teeth = Math.min(10, o * 0.55) * clamp(m.teeth * 1.6);
  return (
    <g transform={`translate(${f1(x)} ${f1(y)})`}>
      <clipPath id={id}><path d={shape} /></clipPath>
      <path d={shape} fill={tone("#4a1018")} />
      <g clipPath={`url(#${id})`}>
        <ellipse cx={2} cy={f1(lo * 0.86 - m.tongue * o * 0.22)} rx={w * 0.66} ry={Math.max(3, o * 0.36)} fill={tone("#d9606a")} />
        {teeth > 0.6 && <path d={`M${-w},${f1(up - 10)}H${f1(w)}V${f1(up * 0.5 + corner * 0.4 + teeth)}Q0,${f1(up * 0.6 + teeth + 4)} ${f1(-w)},${f1(up * 0.5 + corner * 0.4 + teeth)}Z`} fill={tone("#fffdf5")} />}
        {f.teeth > 0.4 && s.talk === 0 && <>
          <rect x={-w} y={f1(mid - 14)} width={w * 2} height={30} fill={tone("#fffdf5")} opacity={clamp(f.teeth * 1.4 - f.open)} />
          <path d={`M${-w},${f1(mid)}H${w}M${-w * 0.4},${mid - 12}V${mid + 12}M0,${mid - 12}V${mid + 12}M${w * 0.4},${mid - 12}V${mid + 12}`} stroke={tone("#8c8fa3")} strokeWidth={2} opacity={clamp(f.teeth * 1.4 - f.open)} />
        </>}
      </g>
      <path d={shape} fill="none" stroke={tone("#4b1a1c")} strokeWidth={4} strokeLinejoin="round" />
    </g>
  );
};

const CURLS = [[-60, -34, 19], [-66, -62, 20], [-48, -88, 23], [-18, -104, 25], [16, -106, 24], [46, -92, 23], [65, -64, 20], [62, -36, 16]];
const FRINGE = [[-44, -60, 19], [-16, -66, 20], [14, -64, 19], [40, -58, 17]];

const HairFront: React.FC<{ d: Design; sway: number; turn: number }> = ({ d, sway, turn }) => {
  const { tone, flat } = usePaint();
  const x = turn * 7;
  if (d.hairStyle === "curly") {
    const all = [...CURLS, ...FRINGE.map(([a, b, r]) => [a + x, b, r])];
    const move = (i: number) => `translate(${f1(sway * (0.6 + (i % 3) * 0.35))} ${f1(Math.abs(sway) * 0.3 * (i % 2))})`;
    return (
      <g>
        {all.map(([a, b, r], i) => <circle key={i} cx={a} cy={b} r={r} transform={move(i)} fill={tone(OUTLINE)} stroke={tone(OUTLINE)} strokeWidth={8} />)}
        <path d="M-60,-40C-58,-96 58,-100 60,-40C40,-64 -40,-64 -60,-40Z" fill={tone(d.hair)} />
        {all.map(([a, b, r], i) => <circle key={i} cx={a} cy={b} r={r} transform={move(i)} fill={tone(d.hair)} />)}
        {!flat && all.map(([a, b, r], i) => (
          <g key={i} transform={move(i)} fill="none" strokeLinecap="round">
            <path d={`M${a - r * 0.6},${b + r * 0.45}A${r * 0.75},${r * 0.75} 0 0 0 ${a + r * 0.7},${b + r * 0.2}`} stroke={tone(d.hairShade)} strokeWidth={4} />
            <path d={`M${a - r * 0.55},${b - r * 0.15}A${r * 0.6},${r * 0.6} 0 0 1 ${a + r * 0.1},${b - r * 0.58}`} stroke={tone(d.hairLight)} strokeWidth={4} />
          </g>
        ))}
      </g>
    );
  }
  if (d.hairStyle === "crop") {
    return (
      <g>
        <Cel fill={d.hair} shade={d.hairShade} shift={6} d={`M-65,-2C-70,-30 -68,-66 -44,-86L-40,-94L-28,-93L-20,-101L-6,-98L4,-104L18,-98L30,-100L40,-90C62,-76 69,-40 65,-4C60,-14 59,-28 ${56 + x * 0.3},-44C${44 + x},-60 ${30 + x},-56 ${18 + x},-60C${-4 + x},-64 ${-26 + x},-60 ${-42 + x},-55C-54,-46 -56,-20 -58,-2Z`} />
        {!flat && <path d="M-46,-72Q-30,-88 -8,-88M4,-90Q18,-91 28,-84" fill="none" stroke={tone(d.hairLight)} strokeWidth={5} strokeLinecap="round" />}
      </g>
    );
  }
  const q = sway * 1.6;
  return (
    <g>
      <Cel fill={d.hair} shade={d.hairShade} shift={7} d={`M-64,2C-74,-34 -74,-78 -44,-100L${-50 + q},-112L${-26 + q},-110C${-10 + q},-124 ${12 + q},-130 ${34 + q},-128L${28 + q},-120C${62 + q},-122 ${84 + q},-100 ${80 + q * 0.6},-74C78,-52 70,-30 65,0C62,-18 62,-34 ${56 + x * 0.4},-46C${30 + x},-44 ${6 + x},-52 ${-12 + x},-66C${-18 + x},-54 ${-32 + x},-48 ${-46 + x * 0.5},-46C-56,-32 -56,-14 -58,2Z`} />
      {!flat && <g fill="none" strokeLinecap="round">
        <path d={`M${-34 + q},-92C${-10 + q},-110 ${24 + q},-114 ${48 + q},-104`} stroke={tone(d.hairLight)} strokeWidth={6} />
        <path d={`M${-10 + x},-68C${2 + q},-84 ${26 + q},-92 ${52 + q},-86M${10 + x},-56C${26 + q},-68 ${44 + q},-74 ${66 + q},-70`} stroke={tone("#0a0910")} strokeWidth={3} />
      </g>}
    </g>
  );
};

/** Head in its own coordinates: origin at the centre of the skull, facing the viewer; `turn` rotates it by parallax. */
export const Head: React.FC<{ s: RigState; d: Design; sway: number; turn: number }> = ({ s, d, sway, turn }) => {
  const { tone, flat } = usePaint();
  const f = s.face;
  const fx = turn * 19;
  const jaw = d.jaw; const chin = 82 + d.chin + s.mouth.open * 7;
  const cx = turn * 9;
  const face = `M-61,-28C-66,-96 66,-98 63,-26C65,8 ${60 + jaw * 0.6},36 ${40 + cx + jaw},${f1(chin - 20)}C${26 + cx + jaw * 0.6},${f1(chin - 3)} ${14 + cx},${f1(chin)} ${cx},${f1(chin)}C${-14 + cx - jaw * 0.6},${f1(chin)} ${-32 + cx - jaw},${f1(chin - 8)} ${-46 + cx * 0.6 - jaw * 0.7},${f1(chin - 32)}C-58,30 -62,2 -61,-28Z`;
  const ear = (side: number) => {
    const hide = side * turn > 0 ? side * turn : 0;
    return (
      <g transform={`translate(${side * (62 - hide * 12) - turn * 5} 6) scale(${side} 1)`}>
        <Cel fill={d.skin} shade={d.skinShade} shift={3} d="M-6,-16C8,-26 20,-14 16,2C14,14 6,22 -6,18Z" />
        {!flat && <path d="M2,-10C10,-10 10,2 3,8" fill="none" stroke={tone(d.skinShade)} strokeWidth={3} strokeLinecap="round" />}
      </g>
    );
  };
  const brow = (side: number) => {
    const sk = side > 0 ? f.browSkew : -f.browSkew * 0.35;
    const y = -35 - f.brow * 9 - sk * 9;
    const rot = side * (f.browTilt * 17) + side * -sk * 6;
    const w = 19 * (side * turn > 0 ? 1 - Math.abs(turn) * 0.18 : 1);
    return (
      <path key={side} transform={`translate(${f1(fx + side * 27 - turn * 2)} ${f1(y)}) rotate(${f1(rot)}) scale(${side} 1)`} d={`M${-w},${-d.browW * 0.35}C${-w * 0.4},${-d.browW * 0.9} ${w * 0.5},${-d.browW * 0.8} ${w + 3},${d.browW * 0.75}C${w * 0.5},${d.browW * 0.05} ${-w * 0.3},${d.browW * 0.2} ${-w},${d.browW * 0.5}Z`}
        fill={tone(d.hairShade)} stroke={tone(d.hairShade)} strokeWidth={3} strokeLinejoin="round" />
    );
  };
  if (flat) return <g>{ear(-1)}{ear(1)}<path d={face} /><HairFront d={d} sway={sway} turn={turn} /></g>;
  const hairShadowId = `hs${d.seed}`;
  return (
    <g>
      {ear(-1)}{ear(1)}
      <Cel d={face} fill={d.skin} shade={d.skinShade} shift={10}>
        {f.pale > 0.02 && <path d={face} fill={tone("#b9c6dc")} opacity={f.pale * 0.3} />}
        <g id={hairShadowId} transform="translate(3 13)" opacity={0.42}>
          <path d={`M-70,-20V-110H75V-20L${58 + turn * 4},-46C${30 + turn * 7},-50 ${-20 + turn * 7},-56 ${-46 + turn * 5},-50C-56,-34 -56,-14 -58,0Z`} fill={tone(d.skinShade)} />
        </g>
        {d.stubble && <path d={`M-60,16C-48,34 ${-34 + fx},30 ${-24 + fx},30C${-10 + fx},22 ${12 + fx},22 ${26 + fx},30C${36 + fx},30 58,30 64,12V100H-60Z`} fill={tone(d.hair)} opacity={0.17} />}
        <ellipse cx={fx - 36} cy={27} rx={13} ry={8} fill={tone(d.blush)} opacity={0.32 * (1 - f.pale) + Math.max(0, f.smile) * 0.15} />
        <ellipse cx={fx + 37} cy={27} rx={11} ry={8} fill={tone(d.blush)} opacity={0.32 * (1 - f.pale) + Math.max(0, f.smile) * 0.15} />
      </Cel>
      <Eye x={fx - 27} sx={1 - Math.max(0, -turn) * 0.16} s={s} d={d} far={turn < 0} />
      <Eye x={fx + 27 - turn * 3} sx={1 - Math.max(0, turn) * 0.16} s={s} d={d} far={turn > 0} />
      {/* nose */}
      <path d={`M${f1(fx * 1.45 + turn * 2 - 1)},8C${f1(fx * 1.45 + turn * 11)},18 ${f1(fx * 1.45 + turn * 13)},24 ${f1(fx * 1.45 + turn * 7)},27Q${f1(fx * 1.45 - 1)},30 ${f1(fx * 1.45 - 7)},26`} fill="none" stroke={tone(d.skinShade)} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round" />
      <MouthShape x={fx * 1.12} y={50 + d.chin * 0.5} s={s} d={d} turn={turn} />
      <HairFront d={d} sway={sway} turn={turn} />
      {brow(-1)}{brow(1)}
      {f.sweat > 0.05 && [0, 1].map((i) => {
        const k = (s.time * 0.7 + i * 0.5) % 1;
        return <path key={i} transform={`translate(${i ? 54 + turn * 2 : -50} ${f1(-26 + k * 52)}) scale(${0.9 + i * 0.2})`} opacity={f.sweat * clamp(k * 6) * clamp((1 - k) * 4)} d="M0,-9C5,-2 6,1 6,4A6,6 0 0 1 -6,4C-6,1 -5,-2 0,-9Z" fill={tone("#bfe6ff")} stroke={tone("#4f86ad")} strokeWidth={2} />;
      })}
    </g>
  );
};
