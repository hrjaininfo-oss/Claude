import type { Metadata } from "next";
import Image from "next/image";
import { RevealImage } from "@/components/motion/RevealImage";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { ButtonLink } from "@/components/ui/Button";
import { media } from "@/lib/media";

export const metadata: Metadata = {
  title: "About Us",
  description: "AUREVA makes fewer things, slowly. Read how the house thinks about cloth, cut and the person wearing them.",
};

export default function AboutPage() {
  return (
    <>
      <section className="relative h-svh min-h-150 overflow-hidden bg-ink text-ivory">
        <Image src={media.atelier} alt="A plaster-walled atelier with a dress form, cutting table and a rail of coats" fill preload fetchPriority="high" quality={85} sizes="(max-aspect-ratio: 16/9) 178vh, 100vw" placeholder="blur" className="object-cover object-[45%_50%]" />
        <div className="absolute inset-0 bg-linear-to-t from-ink/80 via-ink/25 to-ink/40" />
        <div className="gutter absolute inset-x-0 bottom-0 pb-12 lg:pb-16">
          <SplitReveal as="h1" onLoad className="display-hero max-w-[7em]">
            Fewer things, made slowly
          </SplitReveal>
        </div>
      </section>

      <section className="gutter section-y grid gap-x-6 gap-y-10 lg:grid-cols-12">
        <SplitReveal className="display-lg lg:col-span-6">Elegance is a private decision</SplitReveal>
        <FadeUp className="space-y-5 lg:col-span-5 lg:col-start-8 lg:pt-3">
          <p className="lede">
            AUREVA began with a simple irritation: clothes that ask to be noticed before the person wearing them. We wanted the opposite. A coat that changes how you stand. Trousers that change how you cross a room.
          </p>
          <p className="text-stone">
            So we work in a narrow palette of ivory, black, sand and champagne, and put the effort where it can be felt rather than seen: the weight of the cloth, the set of a shoulder, the last two centimetres of a hem.
          </p>
        </FadeUp>
      </section>

      <section className="gutter grid items-start gap-x-6 gap-y-14 pb-(--section) lg:grid-cols-12">
        <RevealImage image="cloth" alt="Ivory knit and champagne silk lying in deep folds" sizes="(min-width: 1024px) 58vw, 100vw" parallax={8} from="left" className="aspect-4/3 lg:col-span-7" />
        <FadeUp className="lg:col-span-4 lg:col-start-9 lg:pt-24">
          <h2 className="display-md">Cloth first</h2>
          <p className="mt-4 text-stone">Every piece starts at the swatch table. We drape before we draw, because wool, silk and linen each have an opinion about what they want to become.</p>
        </FadeUp>
        <FadeUp className="lg:col-span-4 lg:col-start-2 lg:pt-40">
          <h2 className="display-md">Then the cut</h2>
          <p className="mt-4 text-stone">Patterns are drawn by hand and corrected on the body, over as many fittings as it takes. The aim is a garment you stop thinking about once it is on.</p>
        </FadeUp>
        <RevealImage image="hands" alt="A tailor marking heavy ivory wool with chalk" sizes="(min-width: 1024px) 40vw, 100vw" parallax={8} from="right" className="aspect-3/4 lg:col-span-5 lg:col-start-8 lg:mt-16" />
      </section>

      <section className="relative overflow-hidden text-ivory">
        <div className="aura" aria-hidden="true" />
        <div className="gutter section-y relative flex flex-col items-start gap-10">
          <SplitReveal className="display-xl max-w-[13ch]">Wear your own elegance.</SplitReveal>
          <ButtonLink href="/collections" variant="light">
            Explore the collections
          </ButtonLink>
        </div>
      </section>
    </>
  );
}
