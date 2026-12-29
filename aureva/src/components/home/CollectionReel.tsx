"use client";
import Image from "next/image";
import Link from "next/link";
import { useRef } from "react";
import { cx } from "@/lib/format";
import { DESKTOP, gsap, MOTION_OK, useGSAP } from "@/lib/gsap";
import { collections, productMedia } from "@/lib/products";

/** Three full-width photographs that travel sideways on desktop and stack like cards on touch. */
export function CollectionReel() {
  const root = useRef<HTMLElement>(null);
  const track = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(`${DESKTOP} and ${MOTION_OK}`, () => {
        const distance = () => track.current!.scrollWidth - window.innerWidth;
        const slide = gsap.to(track.current, {
          x: () => -distance(),
          ease: "none",
          scrollTrigger: { trigger: root.current, start: "top top", end: () => `+=${distance() * 1.05}`, scrub: 0.8, pin: true, anticipatePin: 1, invalidateOnRefresh: true },
        });
        gsap.utils.toArray<HTMLElement>(".reel-panel").forEach((panel, i) => {
          gsap.fromTo(
            panel.querySelector(".reel-photo"),
            { xPercent: i ? -9 : 0 },
            { xPercent: 9, ease: "none", scrollTrigger: { trigger: panel, containerAnimation: slide, start: "left right", end: "right left", scrub: true } },
          );
          if (i)
            gsap.from(panel.querySelectorAll(".reel-rise > *"), {
              yPercent: 110,
              duration: 1.1,
              ease: "expo.out",
              stagger: 0.09,
              scrollTrigger: { trigger: panel, containerAnimation: slide, start: "left 55%", toggleActions: "play none none reverse" },
            });
        });
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  return (
    <section ref={root} aria-label="Featured collections" className="bg-ink lg:overflow-hidden">
      <div ref={track} className="lg:flex lg:w-max motion-reduce:lg:block motion-reduce:lg:w-full">
        {collections.map((c) => (
          <Link
            key={c.slug}
            href={`/collections/${c.slug}`}
            data-cursor-label="Enter"
            className={cx(
              "reel-panel group relative block h-[86svh] w-full overflow-hidden max-lg:sticky max-lg:top-0 lg:h-svh lg:min-h-150 lg:w-screen",
              c.tone === "light" ? "bg-ink text-ivory" : "bg-sand text-ink",
            )}
          >
            <div className="reel-photo absolute inset-y-0 -inset-x-0 lg:-inset-x-[9%]">
              <Image
                src={productMedia(c.image)}
                alt={c.alt}
                fill
                sizes="(max-aspect-ratio: 16/9) 160vh, 118vw"
                quality={85}
                placeholder="blur"
                className="object-cover transition-transform duration-[2s] ease-lux group-hover:scale-[1.03]"
                style={{ objectPosition: c.focus }}
              />
            </div>
            <div className={cx("absolute inset-0 lg:hidden", c.tone === "light" ? "bg-linear-to-t from-ink/85 to-transparent to-55%" : "bg-linear-to-t from-ivory/95 via-ivory/55 via-28% to-transparent to-55%")} />
            <div className="gutter absolute inset-x-0 bottom-0 pb-10 lg:inset-y-0 lg:right-auto lg:flex lg:w-[56vw] lg:flex-col lg:justify-end lg:pb-16">
              <div className="reel-rise overflow-hidden">
                <h2 className="display-xl">{c.title}</h2>
              </div>
              <div className="reel-rise overflow-hidden">
                <p className="lede mt-4 max-w-md lg:mt-6">{c.line}</p>
              </div>
              <div className="reel-rise overflow-hidden">
                <span data-active="true" className="draw-line mt-5 inline-block font-medium">
                  View the collection
                </span>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </section>
  );
}
