import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { ProductCard } from "@/components/product/ProductCard";
import { TextLink } from "@/components/ui/Button";
import { getProduct } from "@/lib/products";

const picks = ["halden-cashmere-knit", "lido-linen-shirt", "arc-leather-tote", "oriel-pleated-trouser", "rhone-merino-polo", "ellis-wide-trouser"];

export function BestSellers() {
  return (
    <section className="gutter section-y">
      <div className="grid gap-x-6 gap-y-14 lg:grid-cols-12">
        <div className="lg:col-span-3">
          <div className="lg:sticky lg:top-32">
            <SplitReveal className="display-lg">Best sellers</SplitReveal>
            <FadeUp className="mt-6">
              <p className="max-w-xs text-stone">The six pieces that leave the rail first, and come back into rotation every week after.</p>
              <TextLink href="/shop" className="mt-6 inline-block">
                Shop everything
              </TextLink>
            </FadeUp>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-x-4 gap-y-14 md:grid-cols-3 lg:col-span-9 lg:gap-x-6 lg:gap-y-20">
          {picks.map((slug, i) => (
            <FadeUp key={slug} delay={(i % 3) * 0.08}>
              <ProductCard product={getProduct(slug)!} mode="full" sizes="(min-width: 1024px) 24vw, (min-width: 768px) 32vw, 46vw" />
            </FadeUp>
          ))}
        </div>
      </div>
    </section>
  );
}
