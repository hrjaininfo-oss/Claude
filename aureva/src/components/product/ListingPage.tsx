import { Suspense } from "react";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import type { Product } from "@/lib/products";
import { ListingGrid, ProductListing } from "./ProductListing";

export function ListingPage({ title, intro, products }: { title: string; intro: string; products: Product[] }) {
  return (
    <div className="gutter pt-36 pb-(--section) lg:pt-44">
      <header className="mb-12 flex flex-col gap-6 lg:mb-16 lg:flex-row lg:items-end lg:justify-between">
        <SplitReveal as="h1" onLoad className="display-xl">
          {title}
        </SplitReveal>
        <FadeUp onLoad delay={0.2} className="max-w-sm lg:pb-2">
          <p className="text-stone">{intro}</p>
        </FadeUp>
      </header>
      {/* The static page carries the full, unfiltered grid for crawlers and first paint */}
      <Suspense fallback={<ListingGrid products={products} />}>
        <ProductListing products={products} />
      </Suspense>
    </div>
  );
}
