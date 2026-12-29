"use client";
import { Pause, Play } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Magnetic } from "@/components/motion/Magnetic";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { ButtonLink } from "@/components/ui/Button";
import { cx } from "@/lib/format";
import { gsap, introDelay, MOTION_OK, useGSAP } from "@/lib/gsap";
import { getProduct, heroLooks, productMedia } from "@/lib/products";

const HOLD = 6500;

export function Hero() {
  const root = useRef<HTMLElement>(null);
  const [active, setActive] = useState(0);
  const [playing, setPlaying] = useState(false);
  const previous = useRef(0);
  const look = heroLooks[active];
  const product = getProduct(look.product)!;

  // Arrival, scroll depth and pointer drift
  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_OK, () => {
        setPlaying(true);
        const d = introDelay();
        gsap.fromTo(".hero-stage", { scale: 1.24 }, { scale: 1, duration: 2.6, ease: "expo.out", delay: Math.max(0, d - 0.35) });
        const depth = { trigger: root.current, start: "top top", end: "bottom top", scrub: true };
        gsap.to(".hero-depth", { yPercent: 16, ease: "none", scrollTrigger: depth });
        gsap.to(".hero-copy", { yPercent: -22, ease: "none", scrollTrigger: depth });
        gsap.to(".hero-note", { yPercent: -160, ease: "none", scrollTrigger: depth });
      });
      mm.add(`(hover: hover) and (pointer: fine) and ${MOTION_OK}`, () => {
        const layers = [
          { x: gsap.quickTo(".hero-drift", "x", { duration: 1.6, ease: "power3.out" }), y: gsap.quickTo(".hero-drift", "y", { duration: 1.6, ease: "power3.out" }), by: -20 },
          { x: gsap.quickTo(".hero-note", "x", { duration: 1.9, ease: "power3.out" }), y: null, by: 30 },
        ];
        const move = (e: PointerEvent) => {
          const nx = e.clientX / window.innerWidth - 0.5;
          const ny = e.clientY / window.innerHeight - 0.5;
          for (const l of layers) {
            l.x(nx * l.by);
            l.y?.(ny * l.by);
          }
        };
        const el = root.current!;
        el.addEventListener("pointermove", move, { passive: true });
        return () => el.removeEventListener("pointermove", move);
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  // Curtain between looks, plus a slow push on whichever is showing
  useGSAP(
    () => {
      const slides = gsap.utils.toArray<HTMLElement>(".hero-slide", root.current);
      const from = previous.current;
      previous.current = active;
      const motion = window.matchMedia(MOTION_OK).matches;
      const incoming = slides[active];
      if (!motion || from === active) {
        slides.forEach((s, i) => gsap.set(s, { autoAlpha: i === active ? 1 : 0, zIndex: i === active ? 2 : 0 }));
      } else {
        slides.forEach((s, i) => gsap.set(s, { zIndex: i === active ? 3 : i === from ? 2 : 0, autoAlpha: i === active || i === from ? 1 : 0 }));
        gsap.fromTo(incoming, { clipPath: "inset(0% 0% 0% 100%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 1.6, ease: "expo.inOut" });
        gsap.fromTo(slides[from].firstElementChild, { xPercent: 0 }, { xPercent: -10, duration: 1.6, ease: "expo.inOut", clearProps: "transform" });
      }
      if (motion) gsap.fromTo(incoming.firstElementChild, { scale: 1 }, { scale: 1.07, duration: 9, ease: "none" });
    },
    { dependencies: [active], scope: root },
  );

  useEffect(() => {
    if (!playing) return;
    const id = setTimeout(
      () => setActive((i) => (i + 1) % heroLooks.length),
      HOLD + (active === 0 && previous.current === 0 ? introDelay() * 1000 : 0),
    );
    return () => clearTimeout(id);
  }, [active, playing]);

  return (
    <section ref={root} aria-label="Winter 2026 campaign" className="relative h-svh min-h-150 overflow-hidden bg-ink text-ivory">
      <div className="hero-depth absolute inset-0">
        <div className="hero-stage absolute inset-0">
          <div className="hero-drift absolute -inset-3">
            {heroLooks.map((l, i) => (
              <div key={l.image} className={cx("hero-slide absolute inset-0 overflow-hidden", i > 0 && "invisible")}>
                <div className="absolute inset-0">
                  <Image
                    src={productMedia(l.image)}
                    alt={i === active ? l.alt : ""}
                    fill
                    preload={i === 0}
                    fetchPriority={i === 0 ? "high" : "auto"}
                    loading={i === 0 ? undefined : "lazy"}
                    quality={85}
                    sizes="(max-aspect-ratio: 16/9) 178vh, 100vw"
                    placeholder="blur"
                    className="object-cover"
                    style={{ objectPosition: l.focus }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
      <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_top,rgb(17_17_17/0.78),rgb(17_17_17/0.12)_52%,rgb(17_17_17/0.42))] lg:bg-[linear-gradient(78deg,rgb(17_17_17/0.72),rgb(17_17_17/0.28)_45%,transparent_68%),linear-gradient(to_bottom,rgb(17_17_17/0.42),transparent_22%)]" />

      <FadeUp onLoad delay={0.9} className="hero-note gutter absolute top-[24%] left-0 hidden max-w-md lg:block">
        <p className="text-ivory/90">Winter 2026. Long coats, column gowns, and light that arrives late in the day.</p>
      </FadeUp>

      <div className="hero-copy gutter absolute inset-x-0 bottom-0 pb-8 lg:pb-12">
        <SplitReveal as="h1" by="chars" onLoad className="font-display text-[clamp(3.3rem,15.4vw,7rem)] leading-[0.9] tracking-[-0.025em] uppercase lg:text-[clamp(5rem,10vw,12rem)]">
          Beyond the <br />
          ordinary.
        </SplitReveal>
        <FadeUp onLoad delay={0.55} className="mt-6 flex flex-col gap-7 lg:mt-9 lg:flex-row lg:items-end lg:justify-between">
          <div className="flex flex-col items-start gap-6 lg:flex-row lg:items-center lg:gap-10">
            <p className="lede max-w-xs">Discover a new expression of modern elegance.</p>
            <Magnetic>
              <ButtonLink href="/collections" variant="light">
                Explore collection
              </ButtonLink>
            </Magnetic>
          </div>
          <div className="flex items-center gap-4">
            <button type="button" onClick={() => setPlaying((p) => !p)} aria-label={playing ? "Pause the campaign images" : "Play the campaign images"} className="-ml-3 grid size-11 place-items-center lg:ml-0">
              {playing ? <Pause strokeWidth={1.4} className="size-5" /> : <Play strokeWidth={1.4} className="size-5" />}
            </button>
            <div className="flex gap-1">
              {heroLooks.map((l, i) => (
                <button key={l.image} type="button" aria-label={`Show look ${i + 1}`} aria-current={i === active} onClick={() => setActive(i)} className="group/dot grid h-11 w-9 place-items-center">
                  <span className="relative block h-px w-full overflow-hidden bg-ivory/40">
                    <span className={cx("absolute inset-0 origin-left bg-ivory", i === active ? "scale-x-100" : "scale-x-0")} style={{ transition: i === active ? `scale ${playing ? HOLD : 300}ms linear` : "none" }} />
                  </span>
                </button>
              ))}
            </div>
            <Link href={`/product/${product.slug}`} className="draw-line whitespace-nowrap max-sm:hidden">
              {product.name}
            </Link>
          </div>
        </FadeUp>
      </div>
    </section>
  );
}
