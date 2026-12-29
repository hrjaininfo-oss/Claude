"use client";
import Image from "next/image";
import { useRef } from "react";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { DESKTOP, gsap, MOTION_OK, useGSAP } from "@/lib/gsap";
import { media } from "@/lib/media";

/**
 * Two portraits fill the frame, then part. They end facing one another across the headline.
 * Below 1024px, or with reduced motion, the same content reads as a simple sequence.
 */
export function Attitude() {
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(`${DESKTOP} and ${MOTION_OK}`, () => {
        gsap
          .timeline({ scrollTrigger: { trigger: root.current, start: "top top", end: "+=130%", scrub: 0.8, pin: true, anticipatePin: 1 } })
          .fromTo(".half-l", { xPercent: 0 }, { xPercent: -47, ease: "power1.inOut", duration: 1 }, 0)
          .fromTo(".half-r", { xPercent: 0 }, { xPercent: 47, ease: "power1.inOut", duration: 1 }, 0)
          .fromTo(".half img", { scale: 1.18 }, { scale: 1, ease: "power1.inOut", duration: 1 }, 0)
          .fromTo(".attitude-line > span", { yPercent: 115 }, { yPercent: 0, stagger: 0.12, ease: "power3.out", duration: 0.55 }, 0.38)
          .fromTo(".attitude-copy", { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.35 }, 0.85)
          .to({}, { duration: 0.22 });
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  const copy =
    "At AUREVA, fashion is more than what you wear. It is an expression of individuality, confidence, and timeless sophistication.";

  return (
    <section ref={root} className="relative overflow-hidden bg-ink text-ivory lg:h-svh lg:min-h-150" aria-label="Style is an attitude">
      {/* Desktop */}
      <div className="hidden h-full lg:block">
        <div className="absolute inset-0 z-0 flex flex-col items-center justify-center text-center">
          <h2 className="font-display text-[clamp(3.5rem,7vw,8.5rem)] leading-[0.95] tracking-[-0.02em] uppercase">
            {["Style", "is an", "attitude."].map((l) => (
              <span key={l} className="attitude-line block overflow-hidden">
                <span className="block">{l} </span>
              </span>
            ))}
          </h2>
          <p className="attitude-copy mt-10 max-w-[25rem] text-ivory/85">{copy}</p>
        </div>
        <div className="half half-l absolute inset-y-0 left-0 z-10 w-1/2 overflow-hidden motion-reduce:w-[27%]">
          <Image src={media.editorialHer} alt="Woman in profile wearing a black high-collared coat, half in shadow" fill sizes="50vw" quality={85} placeholder="blur" className="object-cover object-[50%_30%]" />
        </div>
        <div className="half half-r absolute inset-y-0 right-0 z-10 w-1/2 overflow-hidden motion-reduce:w-[27%]">
          <Image src={media.editorialHim} alt="Man in profile wearing an ivory double-breasted blazer, half in shadow" fill sizes="50vw" quality={85} placeholder="blur" className="object-cover object-[50%_30%]" />
        </div>
      </div>

      {/* Mobile and tablet */}
      <div className="lg:hidden">
        <div className="relative aspect-4/5 w-full">
          <Image src={media.editorialHer} alt="Woman in profile wearing a black high-collared coat, half in shadow" fill sizes="100vw" className="object-cover object-[50%_25%]" />
        </div>
        <div className="gutter py-20">
          <SplitReveal className="display-xl">Style is an attitude.</SplitReveal>
          <p className="lede mt-7 max-w-lg text-ivory/85">{copy}</p>
        </div>
        <div className="relative ml-auto aspect-4/5 w-4/5">
          <Image src={media.editorialHim} alt="Man in profile wearing an ivory double-breasted blazer, half in shadow" fill sizes="80vw" className="object-cover object-[50%_25%]" />
        </div>
      </div>
    </section>
  );
}
