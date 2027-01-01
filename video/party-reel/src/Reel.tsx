import {useState, useEffect} from 'react';
import {AbsoluteFill, Html5Audio, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Shots} from './Shots';
import {Titles} from './Titles';
import {beat, TOTAL} from './timeline';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const useAnton = () => {
  const [handle] = useState(() => delayRender('font'));
  useEffect(() => {
    new FontFace('Anton', `url(${staticFile('fonts/anton-latin-400-normal.woff2')})`).load()
      .then((f) => { document.fonts.add(f); continueRender(handle); });
  }, [handle]);
};

export const Reel: React.FC = () => {
  useAnton();
  const f = useCurrentFrame();
  const flash = [beat(0), beat(48)].reduce((m, b) => (f < b ? m : Math.max(m, interpolate(f, [b, b + 9], [0.75, 0], clamp))), 0);
  const black = Math.max(interpolate(f, [0, 8], [1, 0], clamp), interpolate(f, [TOTAL - 16, TOTAL - 2], [0, 1], clamp));
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Shots />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 48%, transparent 58%, rgba(0,0,0,0.38) 108%)'}} />
      <AbsoluteFill style={{background: '#FFF3DC', opacity: flash}} />
      <Titles />
      <AbsoluteFill style={{background: '#000', opacity: black}} />
      <Html5Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
