"use client";
import { ChevronDown } from "lucide-react";
import Link from "next/link";
import { useEffect, useState, type ReactNode } from "react";
import { QtyStepper } from "@/components/cart/BagLines";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { Button } from "@/components/ui/Button";
import { formatPrice } from "@/lib/format";
import { MAX_QTY } from "@/lib/pricing";
import { discountPercent, variantId, type Product } from "@/lib/products";
import { deliveryMethods, RETURN_WINDOW_DAYS } from "@/lib/site";
import { useShop } from "@/store/shop";
import { useUI } from "@/store/ui";
import { ColourOptions, SizeOptions } from "./Options";
import { WishButton } from "./WishButton";

function Fold({ title, children, open }: { title: string; children: ReactNode; open?: boolean }) {
  return (
    <details open={open} className="group/fold border-b border-ink/15">
      <summary className="flex min-h-14 list-none items-center justify-between font-medium [&::-webkit-details-marker]:hidden">
        {title}
        <ChevronDown strokeWidth={1.4} className="size-5 transition-transform duration-500 ease-lux group-open/fold:rotate-180" aria-hidden="true" />
      </summary>
      <div className="pb-6 text-stone">{children}</div>
    </details>
  );
}

export function BuyPanel({ product: p }: { product: Product }) {
  const oneSize = p.sizes.length === 1;
  const [colour, setColour] = useState(p.shownIn);
  const [size, setSize] = useState<string | null>(oneSize ? p.sizes[0] : null);
  const [qty, setQty] = useState(1);
  const [asked, setAsked] = useState(false);
  const [stock, setStock] = useState<Record<string, number> | null>(null);
  const add = useShop((s) => s.add);
  const { open, openGuide } = useUI.getState();
  const discount = discountPercent(p);

  useEffect(() => {
    const ctrl = new AbortController();
    fetch(`/api/stock/${p.slug}`, { signal: ctrl.signal })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setStock(d.stock))
      .catch(() => {}); // availability is checked again at checkout
    return () => ctrl.abort();
  }, [p.slug]);

  const left = (s: string) => stock?.[variantId(p.slug, colour, s)] ?? null;
  const current = size ? left(size) : null;
  const soldOut = current === 0;
  const max = Math.min(MAX_QTY, current || MAX_QTY);
  const missing = asked && !size;

  const submit = () => {
    if (!size) return setAsked(true);
    add({ slug: p.slug, colour, size, qty: Math.min(qty, max) });
    open("bag");
  };

  return (
    <div className="lg:sticky lg:top-28">
      <div className="flex items-start justify-between gap-4">
        <SplitReveal as="h1" onLoad className="display-md text-[clamp(2.1rem,3.4vw,3.4rem)]! leading-[1.02]!">
          {p.name}
        </SplitReveal>
        <WishButton slug={p.slug} name={p.name} className="-mt-1 -mr-2.5 shrink-0" />
      </div>
      <FadeUp onLoad delay={0.15}>
        <p className="mt-3 text-lg tabular-nums">
          {p.compareAt && (
            <s className="mr-3 text-stone">
              <span className="sr-only">Was </span>
              {formatPrice(p.compareAt)}
            </s>
          )}
          {formatPrice(p.price)}
          {discount > 0 && <span className="ml-3 bg-ink px-2 py-0.5 text-sm text-ivory">{discount}% off</span>}
        </p>
        <p className="text-stone">Inclusive of all taxes</p>
        <p className="mt-6 max-w-prose">{p.description}</p>

        <div className="mt-8">
          <p>
            Colour: <span className="text-stone">{colour}</span>
          </p>
          <div className="mt-1">
            <ColourOptions name="colour" colours={p.colours} value={colour} onChange={setColour} />
          </div>
          {colour !== p.shownIn && <p className="mt-1 text-stone">Photographed in {p.shownIn}.</p>}
        </div>

        {!oneSize && (
          <div className="mt-7">
            <div className="mb-3 flex items-center justify-between">
              <p id="size-note" className={missing ? "text-[#9a2f1f]" : undefined} role={missing ? "alert" : undefined}>
                {missing ? "Choose a size to continue" : size ? `Size: ${size}` : "Size"}
              </p>
              {p.sizeGuide && (
                <button type="button" onClick={() => openGuide(p.sizeGuide!)} data-active="true" className="draw-line">
                  Size guide
                </button>
              )}
            </div>
            <SizeOptions name="size" sizes={p.sizes} value={size} onChange={setSize} soldOut={(s) => left(s) === 0} />
          </div>
        )}
        {current !== null && current <= 3 && (
          <p className="mt-3">{soldOut ? `${colour} in ${size} is sold out.` : `Only ${current} left in ${colour}${oneSize ? "" : `, ${size}`}.`}</p>
        )}

        <div className="mt-7 flex gap-3">
          <QtyStepper value={Math.min(qty, max)} onChange={setQty} label="Quantity" max={max} />
          <Button onClick={submit} disabled={soldOut} className="flex-1">
            {soldOut ? "Sold out" : "Add to bag"}
          </Button>
        </div>

        <div className="mt-10 border-t border-ink/15">
          <Fold title="Details" open>
            <ul className="space-y-1">
              {p.details.map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>
            <p className="mt-4">SKU {p.sku}</p>
          </Fold>
          <Fold title={p.sizeGuide ? "Fit" : "Dimensions"}>{p.fit}</Fold>
          <Fold title="Care">{p.care}</Fold>
          <Fold title="Delivery and returns">
            {deliveryMethods.map((d) => (
              <p key={d.id}>
                {d.label}: {d.detail}, {d.price ? formatPrice(d.price) : "complimentary"}.
              </p>
            ))}
            <p className="mt-3">
              Unworn pieces can be returned within {RETURN_WINDOW_DAYS} days of delivery.{" "}
              <Link href="/shipping-returns" data-active="true" className="draw-line text-ink">
                Read the full policy
              </Link>
            </p>
          </Fold>
        </div>
      </FadeUp>
    </div>
  );
}
