import type React from "react";
import { HaveliBack, HaveliFront, HaveliGround, type BackgroundProps } from "./HaveliNight";

/** Background library. Ground is drawn inside the character layer's SVG. */
export const BACKGROUNDS: Record<string, { Back: React.FC<BackgroundProps>; Ground: React.FC<BackgroundProps>; Front: React.FC<BackgroundProps> }> = {
  "haveli-night": { Back: HaveliBack, Ground: HaveliGround, Front: HaveliFront },
};
