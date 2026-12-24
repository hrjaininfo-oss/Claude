/**
 * Pose library. Angles are degrees for a character facing right:
 * shoulder 0 = arm hanging, 90 = straight ahead, 180 = up, negative = behind. elbow adds to it.
 */
export type HandShape = "relaxed" | "fist" | "open" | "point" | "thumb";
export type Arm = { shoulder: number; elbow: number; wrist: number; hand: HandShape };
export type Pose = {
  near: Arm;
  far: Arm;
  lean: number;
  head: number; // head tilt
  crouch: number; // 0..1
  stance: number; // distance between feet
  /** 0 = arms hold the pose while walking, 1 = arms swing with the steps */
  swing: number;
  /** gesture rhythm: far forearm waves this many degrees */
  wave: number;
};
const arm = (shoulder: number, elbow: number, hand: HandShape = "relaxed", wrist = 0): Arm => ({ shoulder, elbow, wrist, hand });
const p = (o: Partial<Pose>): Pose => ({ near: arm(-8, 14), far: arm(10, 16), lean: 0, head: 0, crouch: 0, stance: 46, swing: 1, wave: 0, ...o });

export const POSES = {
  idle: p({}),
  walk: p({ lean: 3 }),
  run: p({ lean: 15, near: arm(0, 88, "fist"), far: arm(0, 88, "fist") }),
  torch: p({ near: arm(14, 66, "fist"), swing: 0.18 }),
  torchPoint: p({ near: arm(20, 64, "fist"), far: arm(97, 10, "point"), lean: 4, stance: 64, swing: 0 }),
  handsOnHips: p({ near: arm(-52, 104, "fist", 20), far: arm(38, -96, "fist", -20), lean: -5, stance: 74, swing: 0 }),
  shrug: p({ near: arm(-28, -88, "open", -24), far: arm(30, 88, "open", 24), lean: -4, head: -7, stance: 66, swing: 0 }),
  dismiss: p({ near: arm(-50, 102, "fist", 20), far: arm(58, 72, "open", 10), lean: -5, head: -4, stance: 72, swing: 0, wave: 24 }),
  explain: p({ near: arm(22, 74, "open"), far: arm(34, 66, "open"), swing: 0, wave: 10 }),
  think: p({ near: arm(26, 60, "relaxed"), far: arm(28, 132, "fist"), head: 6, swing: 0 }),
  huddle: p({ near: arm(20, 122, "fist"), far: arm(26, 118, "fist"), lean: -6, crouch: 0.32, stance: 36, swing: 0 }),
  pointScared: p({ near: arm(16, 128, "fist"), far: arm(108, 8, "point"), lean: -9, crouch: 0.22, stance: 58, swing: 0 }),
  recoil: p({ near: arm(34, 84, "open", -30), far: arm(66, 58, "open", -40), lean: -15, head: -6, crouch: 0.25, stance: 84, swing: 0 }),
  jumpScare: p({ near: arm(-104, -34, "open"), far: arm(112, 32, "open"), lean: -8, head: -8, stance: 74, swing: 0 }),
  cheer: p({ near: arm(-150, -16, "fist"), far: arm(152, 14, "fist"), head: -5, stance: 66, swing: 0 }),
};
export type PoseName = keyof typeof POSES;
