"use client";
import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";

if (typeof window !== "undefined") gsap.registerPlugin(useGSAP, ScrollTrigger, SplitText);

export const MOTION_OK = "(prefers-reduced-motion: no-preference)";
export const DESKTOP = "(min-width: 1024px)";

/** Milliseconds from navigation start until the intro curtain has cleared enough to reveal the page. */
export function introDelay() {
  if (typeof window === "undefined" || document.documentElement.dataset.intro !== "on") return 0;
  return Math.max(0, 2350 - performance.now()) / 1000;
}

export { gsap, ScrollTrigger, SplitText, useGSAP };
