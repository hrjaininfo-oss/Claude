import {AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {LEN, Shot, beat, edl, preroll, shots} from './timeline';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const whip = Easing.bezier(0.7, 0, 0.2, 1);
const out = Easing.out(Easing.cubic);

const Clip: React.FC<{s: Shot; lead: number}> = ({s, lead}) => (
  <OffthreadVideo muted src={staticFile(`clips/${s.id}.mp4`)} trimBefore={Math.max(0, preroll(s) - lead)}
    style={{width: '100%', height: '100%', objectFit: 'cover'}} />
);

/** Small zoom kick on every beat while the music is at full energy. */
const pulse = (f: number) => {
  const b = (f / edl.fps - edl.drop) / edl.beat;
  const live = (b >= 0 && b < 44) || (b >= 48 && b < 54);
  return live ? 0.016 * Math.exp(-(b - Math.floor(b)) * 5) : 0;
};

const Full: React.FC<{s: Shot; i: number; next?: Shot; lead: number}> = ({s, i, next, lead}) => {
  const f = useCurrentFrame(); // 0 = first visible frame, `lead` = the cut itself
  const abs = f - lead + beat(s.from);
  const dur = beat(s.to) - beat(s.from);
  const inLen = LEN[s.t], outLen = next ? LEN[next.t] : 0;
  const pIn = inLen ? interpolate(f, [0, inLen], [0, 1], clamp) : 1;
  const outAt = lead + dur - outLen / 2;
  const pOut = outLen ? interpolate(f, [outAt, outAt + outLen], [0, 1], clamp) : 0;

  // slow push in / pull out, alternating so consecutive shots breathe
  const drift = interpolate(f - lead, [0, dur], i % 2 ? [1.05, 1.01] : [1.01, 1.05]);
  let scale = drift + pulse(abs), x = 0, blurX = 0, blur = 0, opacity = 1;

  if (s.t === 'cut') scale += 0.05 * (1 - interpolate(f, [0, 9], [0, 1], {...clamp, easing: out}));
  if (s.t === 'flash') scale += 0.16 * (1 - interpolate(f, [0, 16], [0, 1], {...clamp, easing: out}));
  if (s.t === 'fade') opacity = Easing.inOut(Easing.quad)(pIn);

  const slide = (p: number, from: number, to: number) => {
    const e = whip(p), v = whip(Math.min(1, p + 0.04)) - whip(Math.max(0, p - 0.04));
    x += from + (to - from) * e; blurX = Math.max(blurX, v * 130); scale += 0.06 * Math.sin(Math.PI * p);
  };
  if (s.t === 'whipL' && pIn < 1) slide(pIn, 94, 0);
  if (s.t === 'whipR' && pIn < 1) slide(pIn, -94, 0);
  if (next?.t === 'whipL' && pOut > 0) slide(pOut, 0, -94);
  if (next?.t === 'whipR' && pOut > 0) slide(pOut, 0, 94);
  if (s.t === 'zoom' && pIn < 1) { opacity = interpolate(pIn, [0.3, 0.7], [0, 1], clamp); scale += 0.3 * (1 - out(pIn)); blur = 14 * (1 - pIn); }
  if (next?.t === 'zoom' && pOut > 0) { scale += 0.35 * pOut * pOut; blur = Math.max(blur, 14 * pOut); }
  // the run-up to the first drop accelerates into the lens
  if (s.id === 'rush') { const p = interpolate(f - lead, [0, dur], [0, 1], clamp); scale += 0.35 * p ** 3; blurX = Math.max(blurX, 14 * p); }

  const id = `mb-${s.id}`;
  const filter = blurX > 0.5 ? `url(#${id})` : blur > 0.3 ? `blur(${blur}px)` : undefined;
  return (
    <AbsoluteFill style={{opacity}}>
      {blurX > 0.5 ? <svg width="0" height="0" style={{position: 'absolute'}}><filter id={id} x="-10%" width="120%" y="0" height="100%"><feGaussianBlur stdDeviation={`${blurX} 0`} /></filter></svg> : null}
      <AbsoluteFill style={{transform: `translateX(${x}%) scale(${scale})`, filter}}><Clip s={s} lead={lead} /></AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Three landscape angles that lock into place half a beat apart. */
const Stack: React.FC<{items: Shot[]}> = ({items}) => {
  const f = useCurrentFrame();
  const start = beat(items[0].from);
  return (
    <AbsoluteFill>
      {items.map((s, i) => {
        const at = beat(s.from + i / 2) - start; // half-beat stagger
        const p = interpolate(f, [at - 5, at + 7], [i === 0 ? 0.45 : 0, 1], {...clamp, easing: Easing.out(Easing.exp)});
        return (
          <div key={s.id} style={{position: 'absolute', left: 0, top: i * 640, width: 1080, height: 640, overflow: 'hidden', transform: `translateX(${(i % 2 ? 104 : -104) * (1 - p)}%)`, borderTop: i ? '6px solid #0b0a10' : undefined, boxSizing: 'border-box'}}>
            <div style={{width: '100%', height: '100%', transform: `scale(${1.03 + f * 0.0006 + pulse(f + start)})`}}><Clip s={s} lead={0} /></div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const Shots: React.FC = () => {
  const stack = shots.filter((s) => s.t === 'stack');
  const line = shots.filter((s) => s.t !== 'stack');
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {line.map((s, i) => {
        const after = line[i + 1];
        const next = after && after.from === s.to ? after : undefined;
        const lead = Math.min(LEN[s.t] / 2, beat(s.from));
        // hold under the stack while its panels slide in
        const tail = next ? LEN[next.t] / 2 : after && stack.length ? 22 : 0;
        return (
          <Sequence key={s.id} from={beat(s.from) - lead} durationInFrames={beat(s.to) - beat(s.from) + lead + tail} premountFor={10}>
            <Full s={s} i={i} next={next} lead={lead} />
          </Sequence>
        );
      })}
      {stack.length ? <Sequence from={beat(stack[0].from)} durationInFrames={beat(stack[0].to) - beat(stack[0].from) + 5}><Stack items={stack} /></Sequence> : null}
    </AbsoluteFill>
  );
};
