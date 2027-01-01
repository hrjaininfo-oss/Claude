import {AbsoluteFill, Easing, Sequence, interpolate, useCurrentFrame} from 'remotion';
import {beat, TOTAL} from './timeline';

const INK = '#FFF8EA', GOLD = '#FFC857';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.out(Easing.exp);

/** One line of type that rises out of a mask, and drops back into it on the way out. */
const Line: React.FC<{at: number; end?: number; size: number; color?: string; children: string}> = ({at, end, size, color = INK, children}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at - 2, at + 11], [0, 1], {...clamp, easing: ease});
  const q = end === undefined ? 0 : interpolate(f, [end - 9, end], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  return (
    <div style={{overflow: 'hidden', padding: '0.04em 0.12em', margin: '-0.02em -0.12em'}}>
      <div style={{fontFamily: 'Anton', fontSize: size, lineHeight: 1.16, color, letterSpacing: '0.01em', whiteSpace: 'nowrap', transform: `translateY(${(1 - p) * 110 - q * 110}%)`}}>{children}</div>
    </div>
  );
};

const Shade: React.FC<{len: number; side: 'top' | 'bottom'; max: number}> = ({len, side, max}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 10, len - 10, len], [0, max, max, 0], clamp);
  return <AbsoluteFill style={{opacity: o, background: `linear-gradient(to ${side}, transparent 52%, rgba(8,6,14,0.9) 96%)`}} />;
};

const Chapter: React.FC<{text: string; len: number}> = ({text, len}) => {
  const f = useCurrentFrame();
  const w = interpolate(f, [4, 18, len - 9, len], [0, 120, 120, 0], {...clamp, easing: Easing.inOut(Easing.cubic)});
  return (
    <AbsoluteFill>
      <Shade len={len} side="top" max={0.7} />
      <div style={{position: 'absolute', left: 84, top: 160}}>
        <div style={{width: w, height: 8, background: GOLD, marginBottom: 20}} />
        <Line at={6} end={len} size={116}>{text}</Line>
      </div>
    </AbsoluteFill>
  );
};

const Big: React.FC<{len: number; top: number; lines: {t: string; at: number; size: number; gold?: boolean}[]}> = ({len, top, lines}) => (
  <AbsoluteFill>
    <Shade len={len} side="top" max={0.8} />
    <div style={{position: 'absolute', top, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      {lines.map((l) => <Line key={l.t} at={l.at} end={len} size={l.size} color={l.gold ? GOLD : INK}>{l.t}</Line>)}
    </div>
  </AbsoluteFill>
);

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const step = beat(55) - beat(54);
  const o = interpolate(f, [0, 14], [0, 0.62], clamp);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: '#0a0712', opacity: o}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', paddingBottom: 120}}>
        <Line at={4} size={170}>DANCE</Line>
        <Line at={step} size={170}>LAUGHTER</Line>
        <Line at={step * 2} size={170} color={GOLD}>MEMORIES</Line>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const At: React.FC<{a: number; b: number; children: (len: number) => React.ReactNode}> = ({a, b, children}) => {
  const from = beat(a), len = beat(b) - from;
  return <Sequence from={from} durationInFrames={len}>{children(len)}</Sequence>;
};

export const Titles: React.FC = () => (
  <>
    <At a={-20} b={-10.4}>{(n) => <Chapter text="GOOD FOOD" len={n} />}</At>
    <At a={-9.4} b={-2.2}>{(n) => <Chapter text="GREAT FRIENDS" len={n} />}</At>
    <At a={0} b={4}>{(n) => <Big len={n} top={250} lines={[{t: 'THE PARTY', at: 0, size: 212}, {t: 'IS ON!', at: beat(1) - beat(0), size: 212, gold: true}]} />}</At>
    <At a={44.5} b={48}>{(n) => <Big len={n} top={270} lines={[{t: 'ONE MORE', at: 2, size: 190}, {t: 'TIME', at: beat(46) - beat(44.5), size: 190, gold: true}]} />}</At>
    <Sequence from={beat(54)} durationInFrames={TOTAL - beat(54)}><EndCard /></Sequence>
  </>
);
