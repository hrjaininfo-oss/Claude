import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { ProductCard } from "@/components/product/ProductCard";
import { TextLink } from "@/components/ui/Button";
import { newArrivals } from "@/lib/products";

export function NewExpression() {
  return (
    <section className="gutter section-y">
      <div className="mb-14 flex flex-col gap-8 lg:mb-20 lg:flex-row lg:items-end lg:justify-between">
        <SplitReveal className="display-xl lg:max-w-[60vw]">The new expression</SplitReveal>
        <FadeUp className="shrink-0 pb-2">
          <TextLink href="/new-arrivals">See all new arrivals</TextLink>
        </FadeUp>
      </div>
      {/* Alternate cards sit lower, like prints pinned to a studio wall */}
      <div className="grid grid-cols-2 gap-x-4 gap-y-12 lg:grid-cols-4 lg:gap-x-6">
        {newArrivals.slice(0, 4).map((p, i) => (
          <FadeUp key={p.slug} delay={i * 0.08} className={i % 2 ? "lg:mt-24" : ""}>
            <ProductCard product={p} />
          </FadeUp>
        ))}
      </div>
    </section>
  );
}
