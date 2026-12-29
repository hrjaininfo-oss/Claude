"use client";
import Image from "next/image";
import { useRef } from "react";
import { cx } from "@/lib/format";
import { gsap, MOTION_OK, useGSAP } from "@/lib/gsap";
import { media, type MediaKey } from "@/lib/media";

interface Props {
  image: MediaKey;
  alt: string;
  sizes: string;
  className?: string;
  focus?: string;
  /** Travel of the photograph inside its frame, as a percentage of its height */
  parallax?: number;
  /** Edge the mask opens from */
  from?: "bottom" | "left" | "right";
  preload?: boolean;
}

const HIDDEN = {
  bottom: "inset(100% 0% 0% 0%)",
  left: "inset(0% 100% 0% 0%)",
  right: "inset(0% 0% 0% 100%)",
};

/** A photograph that is unmasked on arrival, then drifts inside its frame while scrolling. */
export function RevealImage({ image, alt, sizes, className, focus = "50% 50%", parallax = 0, from = "bottom", preload }: Props) {
  const frame = useRef<HTMLDivElement>(null);
  const inner = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_OK, () => {
        gsap
          .timeline({ scrollTrigger: { trigger: frame.current, start: "top 84%", once: true } })
          .fromTo(
            frame.current!.firstElementChild,
            { clipPath: HIDDEN[from], visibility: "visible" },
            { clipPath: "inset(0% 0% 0% 0%)", duration: 1.5, ease: "expo.inOut", clearProps: "clipPath" },
          )
          .fromTo(inner.current!.firstElementChild, { scale: 1.22 }, { scale: 1, duration: 1.9, ease: "expo.out" }, 0.25);
        if (parallax) {
          gsap.fromTo(
            inner.current,
            { yPercent: -parallax },
            { yPercent: parallax, ease: "none", scrollTrigger: { trigger: frame.current, start: "top bottom", end: "bottom top", scrub: true } },
          );
        }
      });
      return () => mm.revert();
    },
    { scope: frame },
  );

  return (
    <div ref={frame} className={cx("relative", className)}>
      <div className="absolute inset-0 overflow-hidden" data-reveal="">
        <div ref={inner} className="absolute inset-x-0" style={{ top: `-${parallax}%`, bottom: `-${parallax}%` }}>
          <Image
            src={media[image]}
            alt={alt}
            fill
            sizes={sizes}
            placeholder="blur"
            preload={preload}
            className="object-cover"
            style={{ objectPosition: focus }}
          />
        </div>
      </div>
    </div>
  );
}
