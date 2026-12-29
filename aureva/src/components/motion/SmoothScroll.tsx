"use client";
import Lenis from "lenis";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import { gsap, MOTION_OK, ScrollTrigger } from "@/lib/gsap";
import { useUI } from "@/store/ui";

/** One rAF loop: GSAP's ticker drives Lenis, Lenis drives ScrollTrigger. */
export function SmoothScroll() {
  const lenis = useRef<Lenis | null>(null);
  const pathname = usePathname();
  const locked = useUI((s) => s.panel !== null);

  useEffect(() => {
    const mm = gsap.matchMedia();
    mm.add(MOTION_OK, () => {
      const instance = new Lenis({ lerp: 0.1, wheelMultiplier: 0.95, anchors: true });
      lenis.current = instance;
      const tick = (time: number) => instance.raf(time * 1000);
      instance.on("scroll", ScrollTrigger.update);
      gsap.ticker.add(tick);
      gsap.ticker.lagSmoothing(0);
      return () => {
        gsap.ticker.remove(tick);
        instance.destroy();
        lenis.current = null;
      };
    });
    document.fonts?.ready.then(() => ScrollTrigger.refresh());
    return () => mm.revert();
  }, []);

  // Next has already moved the page; let Lenis agree with it instead of easing back.
  useEffect(() => {
    lenis.current?.resize();
    if (!window.location.hash) lenis.current?.scrollTo(window.scrollY, { immediate: true, force: true });
    const id = requestAnimationFrame(() => ScrollTrigger.refresh());
    return () => cancelAnimationFrame(id);
  }, [pathname]);

  useEffect(() => {
    if (locked) lenis.current?.stop();
    else lenis.current?.start();
    document.body.style.overflow = locked ? "hidden" : "";
  }, [locked]);

  return null;
}
