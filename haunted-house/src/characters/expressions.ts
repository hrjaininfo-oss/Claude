/** Expression library. Every face is a set of numbers, so any two faces blend smoothly. */
export type Face = {
  brow: number; // height, -1 low .. 1 high
  browTilt: number; // -1 angry .. 1 worried
  browSkew: number; // one raised eyebrow
  eye: number; // 0 closed .. 1 normal .. 1.35 wide
  squint: number; // lower lid 0..1
  pupil: number; // size
  smile: number; // -1 .. 1
  open: number; // mouth opening when silent
  width: number; // mouth width
  teeth: number; // clenched teeth when silent
  sweat: number;
  pale: number; // colour drains from the face
  tremble: number;
};
const base: Face = { brow: 0, browTilt: 0, browSkew: 0, eye: 1, squint: 0, pupil: 1, smile: 0.3, open: 0, width: 1, teeth: 0, sweat: 0, pale: 0, tremble: 0 };
const f = (p: Partial<Face>): Face => ({ ...base, ...p });

export const FACES = {
  neutral: f({}),
  happy: f({ brow: 0.35, smile: 0.9, squint: 0.35, width: 1.15 }),
  laugh: f({ brow: 0.6, smile: 1, squint: 0.75, eye: 0.6, teeth: 0.38, open: 0.6, width: 1.25 }),
  smug: f({ brow: 0.15, browSkew: 0.9, smile: 0.75, eye: 0.72, squint: 0.2, width: 1.1 }),
  curious: f({ brow: 0.5, browSkew: 0.4, eye: 1.1, smile: 0.05 }),
  determined: f({ brow: -0.45, browTilt: -0.45, eye: 0.9, squint: 0.2, smile: -0.05 }),
  angry: f({ brow: -0.7, browTilt: -1, eye: 0.85, squint: 0.35, smile: -0.7, teeth: 0.5 }),
  sad: f({ brow: 0.1, browTilt: 1, eye: 0.75, smile: -0.8, width: 0.85 }),
  worried: f({ brow: 0.3, browTilt: 0.8, eye: 1.08, pupil: 0.88, smile: -0.4, width: 0.88, sweat: 0.5 }),
  surprised: f({ brow: 1, eye: 1.32, pupil: 0.75, open: 0.55, width: 0.65, smile: 0 }),
  scared: f({ brow: 0.8, browTilt: 0.85, eye: 1.25, pupil: 0.65, smile: -0.55, open: 0.16, teeth: 0.8, sweat: 0.8, pale: 0.4, tremble: 0.5 }),
  terrified: f({ brow: 1.1, browTilt: 1, eye: 1.4, pupil: 0.42, smile: -0.5, open: 0.8, width: 0.95, sweat: 1, pale: 0.8, tremble: 1 }),
};
export type FaceName = keyof typeof FACES;
