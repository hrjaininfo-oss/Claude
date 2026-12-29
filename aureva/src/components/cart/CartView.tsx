"use client";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { ButtonLink } from "@/components/ui/Button";
import { quote } from "@/lib/pricing";
import { useShop, useShopReady } from "@/store/shop";
import { BagLines } from "./BagLines";
import { Totals } from "./OrderSummary";

export function CartView() {
  const ready = useShopReady();
  const bag = useShop((s) => s.bag);
  return (
    <div className="gutter min-h-[80svh] pt-36 pb-(--section) lg:pt-44">
      <SplitReveal as="h1" onLoad className="display-xl">
        Your bag
      </SplitReveal>
      {!ready ? (
        <p className="mt-10 text-stone">Opening your bag…</p>
      ) : bag.length ? (
        <div className="mt-10 grid gap-x-16 gap-y-12 lg:grid-cols-[1fr_24rem]">
          <div className="border-t border-ink/15">
            <BagLines lines={bag} large />
          </div>
          <aside aria-label="Summary" className="h-fit lg:sticky lg:top-28">
            <Totals quote={quote(bag)} showDelivery={false} />
            <p className="mt-4 text-stone">Prices include all taxes.</p>
            <ButtonLink href="/checkout" className="mt-6 w-full">
              Checkout
            </ButtonLink>
            <ButtonLink href="/shop" variant="outline" className="mt-3 w-full">
              Continue shopping
            </ButtonLink>
          </aside>
        </div>
      ) : (
        <div className="mt-10 flex flex-col items-start gap-8">
          <p className="lede max-w-md">Your bag is empty. Pieces you add will wait here for you.</p>
          <ButtonLink href="/new-arrivals">See new arrivals</ButtonLink>
        </div>
      )}
    </div>
  );
}
