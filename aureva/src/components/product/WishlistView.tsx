"use client";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { ButtonLink } from "@/components/ui/Button";
import { getProduct } from "@/lib/products";
import { useShop, useShopReady } from "@/store/shop";
import { ListingGrid } from "./ProductListing";

export function WishlistView() {
  const ready = useShopReady();
  const saved = useShop((s) => s.wishlist);
  const items = saved.flatMap((slug) => getProduct(slug) ?? []);
  return (
    <div className="gutter min-h-[80svh] pt-36 pb-(--section) lg:pt-44">
      <SplitReveal as="h1" onLoad className="display-xl">
        Wishlist
      </SplitReveal>
      <div className="mt-12">
        {!ready ? (
          <p className="text-stone">Opening your wishlist…</p>
        ) : items.length ? (
          <ListingGrid products={items} />
        ) : (
          <div className="flex flex-col items-start gap-8">
            <p className="lede max-w-md">Nothing saved yet. Tap the heart on any piece to keep it here, on this device.</p>
            <ButtonLink href="/shop">Browse the collection</ButtonLink>
          </div>
        )}
      </div>
    </div>
  );
}
