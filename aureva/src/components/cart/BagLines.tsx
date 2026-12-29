"use client";
import { Minus, Plus } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { cx, formatPrice } from "@/lib/format";
import { MAX_QTY, type BagLine } from "@/lib/pricing";
import { getProduct, productMedia } from "@/lib/products";
import { lineId, useShop } from "@/store/shop";
import { useUI } from "@/store/ui";

export function QtyStepper({ value, onChange, label, max = MAX_QTY }: { value: number; onChange: (n: number) => void; label: string; max?: number }) {
  const btn = "grid size-11 place-items-center transition-opacity disabled:opacity-30";
  return (
    <div role="group" aria-label={label} className="inline-flex items-center border border-ink/25">
      <button type="button" className={btn} disabled={value <= 1} onClick={() => onChange(value - 1)} aria-label="Decrease quantity">
        <Minus strokeWidth={1.4} className="size-4" />
      </button>
      <span className="w-7 text-center tabular-nums" aria-live="polite">
        {value}
      </span>
      <button type="button" className={btn} disabled={value >= max} onClick={() => onChange(value + 1)} aria-label="Increase quantity">
        <Plus strokeWidth={1.4} className="size-4" />
      </button>
    </div>
  );
}

export function BagLines({ lines, large = false }: { lines: BagLine[]; large?: boolean }) {
  const setQty = useShop((s) => s.setQty);
  const remove = useShop((s) => s.remove);
  const close = useUI((s) => s.close);
  return (
    <ul className="divide-y divide-ink/12">
      {lines.map((line) => {
        const p = getProduct(line.slug)!;
        const id = lineId(line);
        return (
          <li key={id} className={cx("flex gap-5", large ? "py-8 sm:gap-8" : "py-5")}>
            <Link href={`/product/${p.slug}`} onClick={close} className={cx("relative aspect-3/4 shrink-0 overflow-hidden bg-linen", large ? "w-28 sm:w-40" : "w-24")}>
              <Image src={productMedia(p.images[0].key)} alt={p.images[0].alt} fill sizes={large ? "160px" : "96px"} className="object-cover" />
            </Link>
            <div className="flex min-w-0 flex-1 flex-col">
              <div className="flex justify-between gap-4">
                <Link href={`/product/${p.slug}`} onClick={close} className={large ? "text-lg" : undefined}>
                  {p.name}
                </Link>
                <span className="tabular-nums">{formatPrice(p.price * line.qty)}</span>
              </div>
              <p className="text-stone">
                {line.colour}
                {line.size !== "One Size" && `, ${line.size}`}
              </p>
              <div className="mt-auto flex items-center justify-between pt-4">
                <QtyStepper value={line.qty} onChange={(n) => setQty(id, n)} label={`Quantity of ${p.name}`} />
                <button type="button" onClick={() => remove(id)} className="draw-line text-stone" aria-label={`Remove ${p.name}, ${line.colour}, ${line.size}`}>
                  Remove
                </button>
              </div>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
