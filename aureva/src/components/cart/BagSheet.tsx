"use client";
import { ButtonLink } from "@/components/ui/Button";
import { Sheet, SheetHeader } from "@/components/ui/Sheet";
import { formatPrice } from "@/lib/format";
import { quote } from "@/lib/pricing";
import { useShop } from "@/store/shop";
import { useUI } from "@/store/ui";
import { BagLines } from "./BagLines";

export function BagSheet() {
  const open = useUI((s) => s.panel === "bag");
  const close = useUI((s) => s.close);
  const bag = useShop((s) => s.bag);
  return (
    <Sheet open={open} label="Shopping bag" side="right">
      <SheetHeader title="Your bag" />
      {bag.length ? (
        <>
          <div className="flex-1 overflow-y-auto px-6 sm:px-8">
            <BagLines lines={bag} />
          </div>
          <div className="shrink-0 border-t border-ink/12 px-6 pt-5 pb-7 sm:px-8">
            <div className="flex justify-between text-lg">
              <span>Subtotal</span>
              <span className="tabular-nums">{formatPrice(quote(bag).subtotal)}</span>
            </div>
            <p className="mt-1 mb-5 text-stone">Taxes included. Delivery is chosen at checkout.</p>
            <ButtonLink href="/checkout" onClick={close} className="w-full">
              Checkout
            </ButtonLink>
            <ButtonLink href="/cart" onClick={close} variant="outline" className="mt-3 w-full">
              View bag
            </ButtonLink>
          </div>
        </>
      ) : (
        <div className="flex flex-1 flex-col items-start justify-center gap-6 px-6 sm:px-8">
          <p className="lede max-w-xs">Nothing here yet. The new season is a good place to start.</p>
          <ButtonLink href="/new-arrivals" onClick={close}>
            See new arrivals
          </ButtonLink>
        </div>
      )}
    </Sheet>
  );
}
