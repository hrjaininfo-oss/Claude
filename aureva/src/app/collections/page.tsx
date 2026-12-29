import type { Metadata } from "next";
import Link from "next/link";
import { RevealImage } from "@/components/motion/RevealImage";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { cx } from "@/lib/format";
import { collections } from "@/lib/products";

export const metadata: Metadata = {
  title: "Collections",
  description: "The Essentials, Modern Classics and the Signature Collection. Three ways into AUREVA.",
};

export default function CollectionsPage() {
  return (
    <div className="gutter pt-36 pb-(--section) lg:pt-44">
      <SplitReveal as="h1" onLoad className="display-xl max-w-[14ch]">
        Three ways into the house
      </SplitReveal>
      <div className="mt-16 space-y-20 lg:mt-24 lg:space-y-36">
        {collections.map((c, i) => (
          <Link key={c.slug} href={`/collections/${c.slug}`} data-cursor-label="Enter" className="group grid items-end gap-x-6 gap-y-6 lg:grid-cols-12">
            <RevealImage
              image={c.image}
              alt={c.alt}
              focus={c.focus}
              parallax={6}
              from={i % 2 ? "right" : "left"}
              preload={i === 0}
              sizes="(min-width: 1024px) 66vw, 100vw"
              className={cx("aspect-4/5 sm:aspect-16/10 lg:col-span-8", i % 2 === 1 && "lg:order-last")}
            />
            <FadeUp className="lg:col-span-4">
              <h2 className="display-md">{c.title}</h2>
              <p className="mt-3 max-w-sm text-stone">{c.description}</p>
              <span data-active="true" className="draw-line mt-5 inline-block font-medium">
                View the collection
              </span>
            </FadeUp>
          </Link>
        ))}
      </div>
    </div>
  );
}
