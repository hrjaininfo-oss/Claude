"use client";
import { Plus } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useId, useState } from "react";
import { cx, formatPrice } from "@/lib/format";
import { discountPercent, productMedia, type Product } from "@/lib/products";
import { useShop } from "@/store/shop";
import { useUI } from "@/store/ui";
import { Button } from "@/components/ui/Button";
import { ColourOptions, SizeOptions } from "./Options";
import { WishButton } from "./WishButton";

interface Props {
  product: Product;
  sizes?: string;
  /** "quick" adds from a tray over the photograph; "full" keeps a size selector and button in view */
  mode?: "quick" | "full";
  preload?: boolean;
  headingLevel?: "h2" | "h3";
}

export function ProductCard({ product: p, sizes = "(min-width: 1024px) 24vw, 50vw", mode = "quick", preload, headingLevel: H = "h3" }: Props) {
  const group = useId();
  const oneSize = p.sizes.length === 1;
  const [colour, setColour] = useState(p.shownIn);
  const [size, setSize] = useState<string | null>(oneSize ? p.sizes[0] : null);
  const [tray, setTray] = useState(false);
  const [nudge, setNudge] = useState(false);
  const add = useShop((s) => s.add);
  const open = useUI((s) => s.open);
  const discount = discountPercent(p);
  const href = `/product/${p.slug}`;

  const addSize = (chosen: string) => {
    add({ slug: p.slug, colour, size: chosen, qty: 1 });
    setTray(false);
    open("bag");
  };

  return (
    <article className="group/card relative">
      <div className="relative aspect-3/4 overflow-hidden bg-linen">
        <Link href={href} tabIndex={-1} aria-hidden="true" data-cursor-label="View" className="absolute inset-0 block">
          <Image
            src={productMedia(p.images[0].key)}
            alt=""
            fill
            sizes={sizes}
            preload={preload}
            placeholder="blur"
            className="object-cover transition-transform duration-[1.4s] ease-lux [@media(hover:hover)]:group-hover/card:scale-[1.05]"
          />
          <Image
            src={productMedia(p.images[1].key)}
            alt=""
            fill
            sizes={sizes}
            className="scale-[1.08] object-cover opacity-0 transition-[opacity,transform] duration-[0.9s,1.4s] ease-lux [@media(hover:hover)]:group-hover/card:scale-100 [@media(hover:hover)]:group-hover/card:opacity-100"
          />
        </Link>

        {discount > 0 && <span className="pointer-events-none absolute top-3 left-3 bg-ink px-2.5 py-1 text-[0.8125rem] text-ivory tabular-nums">{discount}% off</span>}
        <WishButton slug={p.slug} name={p.name} className="absolute top-1 right-1 text-ink" />

        {mode === "quick" && (
          <>
            <button
              type="button"
              aria-expanded={oneSize ? undefined : tray}
              aria-label={oneSize ? `Add ${p.name} to bag` : `Choose a size for ${p.name}`}
              onClick={() => (oneSize ? addSize(p.sizes[0]) : setTray((t) => !t))}
              className={cx("absolute right-2 bottom-2 grid size-11 place-items-center bg-ivory text-ink [@media(hover:hover)]:hidden", tray && "invisible")}
            >
              <Plus strokeWidth={1.4} className="size-5" />
            </button>
            <div
              className={cx(
                "absolute inset-x-0 bottom-0 bg-ivory/95 transition-[translate,visibility] duration-600 ease-lux",
                tray ? "translate-y-0" : "invisible translate-y-full",
                "[@media(hover:hover)]:group-focus-within/card:visible [@media(hover:hover)]:group-focus-within/card:translate-y-0 [@media(hover:hover)]:group-hover/card:visible [@media(hover:hover)]:group-hover/card:translate-y-0",
              )}
            >
              {oneSize ? (
                <button type="button" onClick={() => addSize(p.sizes[0])} className="h-13 w-full font-medium">
                  Add to bag
                </button>
              ) : (
                <div className="flex h-13 items-stretch" role="group" aria-label={`Quick add ${p.name}, choose a size`}>
                  {p.sizes.map((s) => (
                    <button key={s} type="button" onClick={() => addSize(s)} aria-label={`Add size ${s} to bag`} className="flex-1 text-[0.9375rem] transition-colors duration-300 hover:bg-ink hover:text-ivory">
                      {s}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </div>

      <div className="mt-4 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <H className="text-base leading-snug font-normal">
            <Link href={href} className="relative block overflow-hidden">
              <span className="block transition-transform duration-600 ease-lux [@media(hover:hover)]:group-hover/card:-translate-y-full">{p.name}</span>
              {/* The name that rolls in on hover is drawn by CSS, so it is only in the document once */}
              <span
                aria-hidden="true"
                data-name={p.name}
                className="absolute inset-x-0 top-full block transition-transform duration-600 ease-lux before:content-[attr(data-name)] [@media(hover:hover)]:group-hover/card:-translate-y-full"
              />
            </Link>
          </H>
          <p className="mt-0.5 tabular-nums">
            {p.compareAt && (
              <s className="mr-2 text-stone">
                <span className="sr-only">Was </span>
                {formatPrice(p.compareAt)}
              </s>
            )}
            <span className={p.compareAt ? "" : "text-stone"}>{formatPrice(p.price)}</span>
          </p>
        </div>
        {p.colours.length > 1 && (
          <div className="shrink-0 max-sm:hidden">
            <ColourOptions small name={`${group}-c`} colours={p.colours} value={colour} onChange={setColour} />
          </div>
        )}
      </div>

      {mode === "full" && (
        <div className="mt-3">
          {oneSize ? (
            <p className="flex h-11 items-center text-stone">One size</p>
          ) : (
            <SizeOptions
              compact
              name={`${group}-s`}
              sizes={p.sizes}
              value={size}
              onChange={(s) => {
                setSize(s);
                setNudge(false);
              }}
            />
          )}
          <Button
            variant="outline"
            className="mt-3 w-full"
            onClick={() => (size ? addSize(size) : setNudge(true))}
            aria-describedby={nudge ? `${group}-nudge` : undefined}
          >
            {nudge ? "Choose a size first" : "Add to bag"}
          </Button>
          <span id={`${group}-nudge`} role="status" className="sr-only">
            {nudge ? `Choose a size for ${p.name}` : ""}
          </span>
        </div>
      )}
    </article>
  );
}
