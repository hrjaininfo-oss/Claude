import raw from './edl.json';

export type Transition = 'none' | 'cut' | 'fade' | 'whipL' | 'whipR' | 'zoom' | 'flash' | 'stack';
export type Shot = {id: string; in: number; from: number; to: number; t: Transition; speed?: number; wide?: boolean};

export const edl = raw;
export const shots = raw.shots as unknown as Shot[];
/** Beat number -> frame. Beat 0 is the first drop, beat 48 the second. */
export const beat = (b: number) => Math.max(0, Math.round((edl.drop + b * edl.beat) * edl.fps));
export const TOTAL = Math.floor((edl.drop + edl.endBeat * edl.beat) * edl.fps);
/** Transition lengths in frames, centred on the cut. */
export const LEN: Record<Transition, number> = {none: 0, cut: 0, fade: 14, whipL: 12, whipR: 12, zoom: 10, flash: 0, stack: 0};
/** Frames of pre-roll that prep_clips.py put in front of the in-point. */
export const preroll = (s: Shot) => Math.round(Math.min(edl.handle, s.in / (s.speed ?? 1)) * edl.fps);
