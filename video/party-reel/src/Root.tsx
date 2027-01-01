import {Composition} from 'remotion';
import {Reel} from './Reel';
import {edl, TOTAL} from './timeline';
export const Root = () => (
  <Composition id="PartyReel" component={Reel} durationInFrames={TOTAL} fps={edl.fps} width={edl.width} height={edl.height} />
);
