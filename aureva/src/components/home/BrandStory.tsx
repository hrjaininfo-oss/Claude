"use client";
import { Fragment, useRef } from "react";
import { RevealImage } from "@/components/motion/RevealImage";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { TextLink } from "@/components/ui/Button";
import { gsap, MOTION_OK, SplitText, useGSAP } from "@/lib/gsap";

const principles = [
  { title: "Craftsmanship", text: "Patterns are drawn by hand, cut in small runs, and fitted on real bodies until nothing pulls." },
  { title: "Quality", text: "We choose cloth by weight and hand: wool that holds a line, silk that falls, linen that relaxes with you." },
  { title: "Design", text: "Every seam earns its place. If a detail does not change how a garment moves, it is left out." },
];

export function BrandStory() {
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_OK, () => {
        const split = SplitText.create(".story-philosophy", { type: "words" });
        gsap.fromTo(split.words, { opacity: 0.16 }, { opacity: 1, stagger: 0.05, ease: "none", scrollTrigger: { trigger: ".story-philosophy", start: "top 82%", end: "bottom 48%", scrub: true } });
        return () => split.revert();
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  return (
    <section ref={root} className="overflow-hidden bg-linen">
      <div className="gutter pt-(--section)">
        <SplitReveal className="display-xl max-w-[16ch]">Crafted for the extraordinary.</SplitReveal>
        <div className="mt-14 grid items-start gap-x-6 gap-y-14 lg:mt-24 lg:grid-cols-12">
          <RevealImage image="hands" alt="A tailor’s hands chalking a line across heavy ivory wool" sizes="(min-width: 1024px) 40vw, 100vw" parallax={9} from="left" className="aspect-3/4 lg:col-span-5" />
          <div className="lg:col-span-6 lg:col-start-7 lg:pt-[12vw]">
            <p className="story-philosophy display-md">
              We believe elegance is a private decision. It begins with cloth, is settled in the cut, and only becomes complete on the person who wears it. So we make fewer things, and we make them slowly.
            </p>
            <FadeUp className="mt-12">
              <dl className="divide-y divide-ink/15 border-y border-ink/15">
                {principles.map((p) => (
                  <div key={p.title} className="grid gap-1 py-6 sm:grid-cols-[11rem_1fr]">
                    <dt className="font-medium">{p.title}</dt>
                    <dd className="text-stone">{p.text}</dd>
                  </div>
                ))}
              </dl>
              <TextLink href="/about" className="mt-8 inline-block">
                Read our story
              </TextLink>
            </FadeUp>
          </div>
        </div>
      </div>
      <div className="marquee-wrap mt-24 pb-14 lg:mt-36 lg:pb-20" aria-hidden="true">
        <div className="marquee flex w-max">
          {[0, 1].map((half) => (
            <Fragment key={half}>
              {[0, 1].map((i) => (
                <span key={i} className="font-display px-[2vw] text-[clamp(4rem,11vw,11rem)] leading-none tracking-[-0.02em] whitespace-nowrap text-gold uppercase">
                  Wear your own elegance.
                </span>
              ))}
            </Fragment>
          ))}
        </div>
      </div>
    </section>
  );
}
