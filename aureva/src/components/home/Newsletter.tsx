import { LivingMonogram } from "@/components/brand/LivingMonogram";
import { NewsletterForm } from "@/components/layout/NewsletterForm";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";

export function Newsletter() {
  return (
    <section className="relative overflow-hidden text-ivory">
      <div className="aura" aria-hidden="true" />
      <div className="gutter section-y relative grid items-center gap-x-6 gap-y-6 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <SplitReveal className="display-lg">Be part of the AUREVA world.</SplitReveal>
          <FadeUp className="mt-8 max-w-xl">
            <p className="lede text-ivory/85">Discover new collections, exclusive releases, and the latest expressions of style.</p>
            <div className="mt-8">
              <NewsletterForm large />
            </div>
          </FadeUp>
        </div>
        <LivingMonogram className="relative h-72 max-lg:order-first lg:col-span-5 lg:h-[34rem]" />
      </div>
    </section>
  );
}
