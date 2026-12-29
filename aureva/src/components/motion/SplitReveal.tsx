"use client";
import { useRef, type ElementType, type ReactNode } from "react";
import { gsap, introDelay, MOTION_OK, ScrollTrigger, SplitText, useGSAP } from "@/lib/gsap";

interface Props {
  as?: ElementType;
  children: ReactNode;
  className?: string;
  id?: string;
  /** "lines" lifts each line from a mask; "chars" does it letter by letter */
  by?: "lines" | "chars";
  delay?: number;
  /** Play on load, after the intro, rather than on scroll */
  onLoad?: boolean;
}

export function SplitReveal({ as: Tag = "h2", children, className, id, by = "lines", delay = 0, onLoad = false }: Props) {
  const ref = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const el = ref.current;
      if (!el) return;
      const mm = gsap.matchMedia();
      mm.add(MOTION_OK, () => {
        let done = false;
        const split = SplitText.create(el, {
          type: by === "chars" ? "lines,words,chars" : "lines",
          mask: "lines",
          autoSplit: true,
          linesClass: "split-line",
          onSplit: (self) => {
            gsap.set(el, { visibility: "visible" });
            if (done) return; // a re-split after resize keeps the text in place
            const targets = by === "chars" ? self.chars : self.lines;
            return gsap.from(targets, {
              yPercent: 112,
              duration: by === "chars" ? 1.15 : 1.25,
              ease: "expo.out",
              stagger: by === "chars" ? 0.022 : 0.1,
              delay: delay + (onLoad ? introDelay() : 0),
              onComplete: () => {
                done = true;
              },
              scrollTrigger: onLoad ? undefined : { trigger: el, start: "top 86%", once: true },
            });
          },
        });
        return () => split.revert();
      });
      return () => mm.revert();
    },
    { scope: ref },
  );

  return (
    <Tag ref={ref} id={id} className={className} data-reveal="">
      {children}
    </Tag>
  );
}

/** Quiet companion for paragraphs and small groups. */
export function FadeUp({ children, className, delay = 0, onLoad = false }: { children: ReactNode; className?: string; delay?: number; onLoad?: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_OK, () => {
        gsap.fromTo(
          ref.current,
          { autoAlpha: 0, y: 26 },
          {
            autoAlpha: 1,
            y: 0,
            duration: 1.1,
            ease: "power3.out",
            delay: delay + (onLoad ? introDelay() : 0),
            scrollTrigger: onLoad ? undefined : { trigger: ref.current, start: "top 90%", once: true },
          },
        );
      });
      return () => mm.revert();
    },
    { scope: ref },
  );
  return (
    <div ref={ref} className={className} data-reveal="">
      {children}
    </div>
  );
}

export const refreshTriggers = () => ScrollTrigger.refresh();
