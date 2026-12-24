import React from "react";
import { clamp, f1, lerp, rad, type P } from "../engine/math";
import type { Design } from "./designs";
import { footAt, GAITS, polar, shiver, type RigState } from "./motion";
import type { Arm, HandShape } from "./poses";
import { Head } from "./Head";
import { Cel, ik, limbPath, OUTLINE, usePaint, useSafeId } from "./shapes";

const THIGH = 116; const SHIN = 112; const UPPER = 86; const FORE = 80; const ANKLE = 22; const SPINE = 172;

const Fingers: React.FC<{ lines: string[]; d: Design; w: number }> = ({ lines, d, w }) => {
  const { tone } = usePaint();
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      {lines.map((l, i) => <path key={i} d={l} stroke={tone(OUTLINE)} strokeWidth={w + 6} />)}
      {lines.map((l, i) => <path key={i} d={l} stroke={tone(d.skin)} strokeWidth={w} />)}
    </g>
  );
};

/** Hand library. Drawn along +x from the wrist, thumb side up. */
export const Hand: React.FC<{ shape: HandShape; d: Design }> = ({ shape, d }) => {
  const { tone } = usePaint();
  const palm = <Cel fill={d.skin} shade={d.skinShade} shift={4} line={3.5} d="M-4,-11C8,-17 24,-16 29,-8C32,2 30,12 24,15C12,19 2,15 -4,11Z" />;
  const crease = (p: string) => <path d={p} fill="none" stroke={tone(d.skinShade)} strokeWidth={2.5} strokeLinecap="round" />;
  switch (shape) {
    case "open": return <g><Fingers d={d} w={9} lines={["M24,-8L44,-17", "M27,-2L51,-4", "M26,6L48,9", "M22,11L39,20"]} />{palm}<Fingers d={d} w={9} lines={["M8,-10L18,-27"]} />{crease("M10,4Q17,-2 20,-9")}</g>;
    case "point": return <g><Fingers d={d} w={10} lines={["M22,-7L55,-8"]} />{palm}<Fingers d={d} w={8} lines={["M24,3L16,4", "M23,11L15,12"]} /><Fingers d={d} w={9} lines={["M6,-9L20,-15"]} /></g>;
    case "thumb": return <g>{palm}<Fingers d={d} w={10} lines={["M10,-8L12,-32"]} />{crease("M28,-1H16M27,7H16")}</g>;
    case "fist": return <g><Cel fill={d.skin} shade={d.skinShade} shift={4} line={3.5} d="M-4,-11C6,-18 24,-19 31,-10C35,0 33,12 27,16C16,21 2,17 -4,11Z" />{crease("M31,-3H21M31,5H21M27,12H19")}<Fingers d={d} w={9} lines={["M8,-6Q16,-9 20,-1"]} /></g>;
    default: return <g><Fingers d={d} w={9} lines={["M24,-6Q37,-4 40,6", "M25,0Q35,4 36,13", "M22,7Q30,11 30,18"]} />{palm}<Fingers d={d} w={9} lines={["M8,-9Q18,-16 27,-11"]} /></g>;
  }
};

const Torch: React.FC<{ beam: boolean }> = ({ beam }) => {
  const id = useSafeId();
  const { tone, flat } = usePaint();
  return (
    <g>
      {beam && !flat && <g>
        <defs>
          <linearGradient id={id} x1="0" x2="1"><stop offset="0" stopColor="#fff3c0" stopOpacity=".62" /><stop offset=".35" stopColor="#ffe9a0" stopOpacity=".2" /><stop offset="1" stopColor="#ffe9a0" stopOpacity="0" /></linearGradient>
          <radialGradient id={id + "g"}><stop offset="0" stopColor="#fffbe0" stopOpacity=".95" /><stop offset=".3" stopColor="#ffe9a0" stopOpacity=".4" /><stop offset="1" stopColor="#ffe9a0" stopOpacity="0" /></radialGradient>
        </defs>
        <path d="M66,-13L900,-190Q940,0 900,190L66,13Z" fill={`url(#${id})`} />
        <path d="M66,-9L700,-90Q730,0 700,90L66,9Z" fill={`url(#${id})`} opacity={0.7} />
        <circle cx={70} r={56} fill={`url(#${id}g)`} />
      </g>}
      <Cel fill="#4d5366" shade="#2a2d3b" shift={3} line={3.5} d="M-16,-8H44L52,-14H66V14H52L44,8H-16Z" />
      {!flat && <path d="M66,-12Q72,0 66,12Z" fill={tone("#fff6cf")} />}
    </g>
  );
};

const Shoe: React.FC<{ at: P; angle: number; d: Design }> = ({ at, angle, d }) => {
  const { tone, flat } = usePaint();
  return (
    <g transform={`translate(${f1(at.x)} ${f1(at.y)}) rotate(${f1(angle)})`}>
      <Cel fill={d.shoe} shade={d.shoeShade} shift={5} d="M-19,-15H15C20,-6 48,-4 53,12V21H-22C-25,8 -22,-4 -19,-15Z" />
      {!flat && <>
        <path d="M-23,17H54V22H-23Z" fill={tone(d.sole)} stroke={tone(OUTLINE)} strokeWidth={3} strokeLinejoin="round" />
        <path d="M14,-8L22,-13M21,-4L29,-9" stroke={tone(d.sole)} strokeWidth={3.5} strokeLinecap="round" />
      </>}
    </g>
  );
};

const Outfit: React.FC<{ d: Design; flap: number }> = ({ d, flap }) => {
  const { tone, flat } = usePaint();
  const b = d.build;
  const w = (n: number) => f1(n * b);
  const body = `M${w(-50)},-160C${w(-40)},-178 -22,-184 0,-184C22,-184 ${w(40)},-178 ${w(48)},-158C${w(56)},-120 ${w(50)},-60 ${w(48)},14Q0,26 ${w(-47)},14C${w(-52)},-60 ${w(-58)},-120 ${w(-50)},-160Z`;
  if (flat) return <path d={body} />;
  const line = (p: string, c = d.topDark, sw = 3.5) => <path d={p} fill="none" stroke={tone(c)} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" />;
  if (d.outfit === "jacket") {
    return (
      <g>
        <Cel d={body} fill={d.inner} shade={d.innerShade} shift={8}>{line("M6,-150Q12,-90 8,0M22,-60Q18,-40 20,-10", d.innerShade)}</Cel>
        <path d="M-16,-184Q6,-160 28,-183" fill="none" stroke={tone(d.innerShade)} strokeWidth={6} />
        <Cel fill={d.top} shade={d.topShade} shift={8} d={`M${w(-50)},-160C${w(-40)},-178 -26,-186 -14,-184C-10,-120 -12,-60 ${f1(-10 - flap)},20Q${f1(-34 - flap * 0.5)},27 ${f1(-51 * b - flap * 0.4)},18C${w(-54)},-60 ${w(-58)},-120 ${w(-50)},-160Z`}>
          {line("M-46,-34L-26,-30V-8")}{line(`M-54,8Q-30,16 ${-6 - flap},10`, d.topDark, 5)}
        </Cel>
        <Cel fill={d.top} shade={d.topShade} shift={6} d={`M${w(48)},-158C${w(40)},-178 34,-186 26,-184C28,-120 34,-60 ${f1(32 + flap)},20Q${f1(42 + flap)},24 ${f1(51 * b + flap * 0.4)},18C${w(52)},-60 ${w(56)},-120 ${w(48)},-158Z`} />
        <Cel fill={d.topShade} shade={d.topDark} shift={3} line={3.5} d="M-14,-190C-26,-184 -32,-176 -30,-164L-12,-138C-10,-156 -8,-172 -4,-180Z" />
        <Cel fill={d.topShade} shade={d.topDark} shift={3} line={3.5} d="M24,-190C36,-184 40,-174 38,-164L26,-138C26,-156 24,-170 20,-180Z" />
        {line(`M-13,-130Q-12,-60 ${-12 - flap},14`, "#cfd6e6", 2.5)}
      </g>
    );
  }
  if (d.outfit === "shirt") {
    return (
      <g>
        <Cel d={body} fill={d.top} shade={d.topShade} shift={9}>
          <path d="M-12,-190H26L10,-150Z" fill={tone(d.skinShade)} />
          {line("M10,-150Q14,-70 9,24")}{line("M-46,-52Q-30,-44 -14,-50M44,-46Q36,-38 28,-40")}
          <path d="M24,-124H44V-104Q34,-98 24,-104Z" fill={tone(d.topShade)} stroke={tone(d.topDark)} strokeWidth={3} />
        </Cel>
        {[-128, -98, -68, -38, -8].map((y) => <circle key={y} cx={14} cy={y} r={3.2} fill={tone("#f7d9c8")} />)}
        <Cel fill={d.top} shade={d.topShade} shift={3} line={3.5} d="M-16,-190C-28,-182 -30,-172 -26,-160L-8,-146L10,-152Z" />
        <Cel fill={d.top} shade={d.topShade} shift={3} line={3.5} d="M26,-190C38,-182 40,-172 36,-162L22,-146L10,-152Z" />
      </g>
    );
  }
  return (
    <g>
      <Cel d={body} fill={d.top} shade={d.topShade} shift={9}>
        <path d="M-60,2Q0,16 60,2V40H-60Z" fill={tone(d.topShade)} />{line("M-60,0Q0,14 60,0")}
        <path d="M-26,-62Q8,-54 40,-62L46,-14Q8,-4 -34,-14Z" fill={tone(d.topShade)} stroke={tone(d.topDark)} strokeWidth={3.5} strokeLinejoin="round" />
      </Cel>
      <Cel fill={d.top} shade={d.topShade} shift={5} d="M-44,-172C-40,-198 -20,-204 4,-200C30,-204 46,-194 46,-172C34,-150 20,-146 6,-146C-14,-146 -34,-154 -44,-172Z">
        <path d="M-24,-184C-10,-166 22,-166 34,-184V-210H-24Z" fill={tone(d.topDark)} />
      </Cel>
      <g transform={`rotate(${f1(flap * 1.2)} -6 -150)`}>{line("M-8,-150Q-10,-128 -6,-108", d.inner, 4)}<circle cx={-6} cy={-106} r={4} fill={tone(d.inner)} /></g>
      <g transform={`rotate(${f1(flap)} 20 -150)`}>{line("M20,-150Q22,-130 19,-114", d.inner, 4)}<circle cx={19} cy={-112} r={4} fill={tone(d.inner)} /></g>
    </g>
  );
};

const ArmPart: React.FC<{ shoulder: P; arm: Arm; d: Design; far: boolean; torch: boolean; s: RigState }> = ({ shoulder, arm, d, far, torch, s }) => {
  const { tone, flat } = usePaint();
  const e0 = polar(arm.shoulder, UPPER);
  const elbow = { x: shoulder.x + e0.x, y: shoulder.y + e0.y };
  const fa = arm.shoulder + arm.elbow;
  const w0 = polar(fa, FORE);
  const wrist = { x: elbow.x + w0.x + shiver(s, far ? 1 : 2) * 3, y: elbow.y + w0.y + shiver(s, far ? 3 : 4) * 3 };
  const b = d.build;
  const top = far ? d.topShade : d.top; const topS = far ? d.topDark : d.topShade;
  const rolled = d.outfit === "shirt";
  const cut = 0.36;
  const cuff = { x: lerp(elbow.x, wrist.x, cut), y: lerp(elbow.y, wrist.y, cut) };
  const angle = 90 - fa;
  return (
    <g>
      {torch && <g transform={`translate(${f1(wrist.x)} ${f1(wrist.y)}) rotate(${f1(angle + arm.wrist + 2)}) translate(12 0)`}><Torch beam /></g>}
      <g transform={`translate(${f1(wrist.x)} ${f1(wrist.y)}) rotate(${f1(angle + arm.wrist)})`}><Hand shape={arm.hand} d={d} /></g>
      {rolled ? (
        <>
          <Cel fill={d.skin} shade={d.skinShade} shift={6} under d={limbPath(elbow, { x: lerp(elbow.x, wrist.x, 0.5), y: lerp(elbow.y, wrist.y, 0.5) }, wrist, 16 * b, 15 * b, 11.5 * b)} />
          <Cel fill={top} shade={topS} shift={7} under d={limbPath(shoulder, elbow, cuff, 25 * b, 20 * b, 18.5 * b)} />
        </>
      ) : (
        <>
          <Cel fill={top} shade={topS} shift={7} under d={limbPath(shoulder, elbow, wrist, 25 * b, 19 * b, 16 * b)} />
          {!flat && <path transform={`translate(${f1(wrist.x)} ${f1(wrist.y)}) rotate(${f1(angle)})`} d={`M-10,${-16 * b}Q-5,0 -10,${16 * b}`} fill="none" stroke={tone(topS)} strokeWidth={5} />}
        </>
      )}
      {!flat && Math.abs(arm.elbow) > 45 && <path transform={`translate(${f1(elbow.x)} ${f1(elbow.y)}) rotate(${f1(90 - arm.shoulder - arm.elbow / 2)})`} d={arm.elbow > 0 ? "M-4,-12L4,-2M4,-14L10,-6" : "M-4,12L4,2M4,14L10,6"} stroke={tone(topS)} strokeWidth={3.5} strokeLinecap="round" />}
    </g>
  );
};

/** The full body. Origin is the ground point between the feet; y goes up as negative numbers. */
export const Rig: React.FC<{ s: RigState; d: Design }> = ({ s, d }) => {
  const { loco, pose, face } = s;
  const g = GAITS[loco.gait]; const w = loco.w;
  const breath = Math.sin(s.time * (face.tremble > 0.3 ? 9 : 2.1));
  const shift = Math.sin(s.time * 0.9) * 3 * (1 - w);
  const cyc = 2 * Math.PI * loco.phase;

  // hips: two bounces for every full step cycle
  const bob = loco.gait === "walk" ? -Math.cos(2 * cyc) * -g.bob : Math.cos(2 * cyc - 1.2) * g.bob;
  const hip: P = { x: shift, y: -(THIGH + SHIN + ANKLE - 2) + w * (g.hipDrop + bob) + pose.crouch * 62 + breath * 1.2 - s.jump };
  const lean = pose.lean + w * (g.lean - pose.lean * 0.5) + breath * 0.5 + (w * Math.sin(2 * cyc)) * 1.2;

  const foot = (near: boolean) => {
    const m = footAt(loco.phase + (near ? 0 : 0.5), loco.gait);
    const sx = (near ? -1 : 1) * pose.stance * 0.5 - 2;
    const lift = s.jump + s.tuck * (near ? 26 : 12);
    return { at: { x: lerp(sx, m.x, w), y: -ANKLE + m.y * w - lift }, angle: m.angle * w + s.tuck * (near ? 34 : 18) };
  };
  const nearFoot = foot(true); const farFoot = foot(false);
  const hips = { near: { x: hip.x - 17, y: hip.y }, far: { x: hip.x + 15, y: hip.y } };
  const leg = (h: P, f: { at: P }) => ({ knee: ik(h, f.at, THIGH, SHIN), ankle: f.at });
  const nl = leg(hips.near, nearFoot); const fl = leg(hips.far, farFoot);

  const spin = (p: P): P => { const a = rad(lean); return { x: hip.x + p.x * Math.cos(a) - p.y * Math.sin(a), y: hip.y + p.x * Math.sin(a) + p.y * Math.cos(a) }; };
  const twist = w * Math.cos(cyc) * 5;
  const lift = breath * 1.6 + pose.crouch * 6;
  const shN = spin({ x: -41 * d.build - twist, y: -SPINE + 26 - lift }); const shF = spin({ x: 38 * d.build - twist, y: -SPINE + 24 - lift });
  const neck = spin({ x: 6, y: -SPINE - 4 });

  // arms: pose blended with the counter-swing of the walk
  const swing = pose.swing * w;
  const gest = Math.sin(s.time * 11) * pose.wave * clamp(0.25 + s.talk * 1.2);
  const mk = (a: Arm, sign: number): Arm => ({
    ...a,
    shoulder: lerp(a.shoulder, sign * Math.cos(cyc) * g.arm * (s.torch && sign < 0 ? 0.45 : 1) + 2, swing) + (1 - swing) * breath * 1.2 - lean * 0.35 + (1 - swing) * w * Math.sin(2 * cyc) * 2,
    elbow: lerp(a.elbow, g.elbow + (sign * Math.cos(cyc) > 0 ? 16 : 0) * Math.abs(Math.cos(cyc)), swing),
    hand: swing > 0.5 && loco.gait === "run" ? "fist" : a.hand,
  });
  const nearArm = mk(pose.near, -1); if (s.torch) nearArm.hand = "fist"; const farArm = mk(pose.far, 1);
  farArm.elbow += gest; farArm.wrist += gest * 0.5;

  const headTilt = lean * 0.25 + pose.head + Math.sin(s.time * 1.3) * 1.2 - s.talk * 4.5 + w * Math.sin(2 * cyc + 0.6) * 1.8;
  const headAt = { x: neck.x + 3 + shiver(s, 7) * 2, y: neck.y - 66 + lift * 0.8 + pose.crouch * 10 - s.talk * 2 };
  const sway = -w * (loco.gait === "run" ? 6 : 1.5) + Math.sin(2 * cyc) * w * 2.4 + Math.sin(s.time * 2.3) * 1.3;
  const flap = w * Math.sin(2 * cyc) * 5 + Math.sin(s.time * 1.9) * 1.5 + s.tuck * 8;

  const legShape = (h: P, l: { knee: P; ankle: P }) => limbPath(h, l.knee, { x: l.ankle.x, y: l.ankle.y - 6 }, 28 * d.build, 21 * d.build, 18);
  return (
    <g transform={`scale(${d.height})`}>
      <ArmPart shoulder={shF} arm={farArm} d={d} far torch={false} s={s} />
      <Shoe at={fl.ankle} angle={farFoot.angle} d={d} />
      <Cel fill={d.legsShade} shade={d.legsShade} under d={legShape(hips.far, fl)} />
      <Cel fill={d.legs} shade={d.legsShade} shift={6} d={`M${f1(hip.x - 44 * d.build)},${f1(hip.y - 22)}H${f1(hip.x + 42 * d.build)}L${f1(hip.x + 41 * d.build)},${f1(hip.y + 8)}Q${f1(hip.x + 2)},${f1(hip.y + 44)} ${f1(hip.x - 43 * d.build)},${f1(hip.y + 8)}Z`} />
      <Shoe at={nl.ankle} angle={nearFoot.angle} d={d} />
      <Cel fill={d.legs} shade={d.legsShade} shift={8} under d={legShape(hips.near, nl)} />
      <Cel fill={d.skin} shade={d.skinShade} shift={-6} d={`M${f1(neck.x - 21)},${f1(neck.y + 16)}L${f1(neck.x - 19)},${f1(headAt.y + 40)}H${f1(neck.x + 21)}L${f1(neck.x + 23)},${f1(neck.y + 16)}Q${f1(neck.x)},${f1(neck.y + 34)} ${f1(neck.x - 21)},${f1(neck.y + 16)}Z`} />
      <g transform={`translate(${f1(hip.x)} ${f1(hip.y)}) rotate(${f1(lean)}) scale(1 ${f1(1000 * (1 + breath * 0.006)) / 1000})`}><Outfit d={d} flap={flap} /></g>
      <g transform={`translate(${f1(headAt.x)} ${f1(headAt.y)}) rotate(${f1(headTilt)}) scale(1.14)`}><Head s={s} d={d} sway={sway} turn={s.turn} /></g>
      <ArmPart shoulder={shN} arm={nearArm} d={d} far={false} torch={s.torch} s={s} />
    </g>
  );
};
