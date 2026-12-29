"use client";
import { Search, X } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useDeferredValue, useState } from "react";
import { Sheet } from "@/components/ui/Sheet";
import { formatPrice } from "@/lib/format";
import { newArrivals, productMedia, searchProducts } from "@/lib/products";
import { useUI } from "@/store/ui";

const suggestions = ["Coat", "Silk", "Knitwear", "Tailoring", "Trousers"];

export function SearchSheet() {
  const open = useUI((s) => s.panel === "search");
  return (
    <Sheet open={open} label="Search" side="top">
      <SearchBody />
    </Sheet>
  );
}

function SearchBody() {
  const close = useUI((s) => s.close);
  const router = useRouter();
  const [query, setQuery] = useState("");
  const q = useDeferredValue(query.trim());
  const results = q ? searchProducts(q) : [];
  const shown = (q ? results : newArrivals).slice(0, 4);

  return (
    <div className="gutter overflow-y-auto pt-6 pb-12">
      <form
        role="search"
        className="flex items-center gap-4 border-b border-ink/30 focus-within:border-ink"
        onSubmit={(e) => {
          e.preventDefault();
          if (!query.trim()) return;
          close();
          router.push(`/shop?q=${encodeURIComponent(query.trim())}`);
        }}
      >
        <Search strokeWidth={1.4} className="size-6 shrink-0" aria-hidden="true" />
        <input
          data-autofocus=""
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          type="text"
          enterKeyHint="search"
          autoComplete="off"
          aria-label="Search AUREVA"
          placeholder="Search"
          className="font-display w-full min-w-0 bg-transparent py-5 text-[clamp(1.9rem,4.5vw,4rem)] leading-none outline-none focus-visible:outline-none! placeholder:text-ink/45"
        />
        <button type="button" onClick={close} aria-label="Close search" className="grid size-11 shrink-0 place-items-center">
          <X strokeWidth={1.4} className="size-6" />
        </button>
      </form>

      <div className="mt-8 grid gap-10 lg:grid-cols-[14rem_1fr]">
        <div>
          <ul className="flex flex-wrap gap-x-6 gap-y-1 lg:flex-col">
            {suggestions.map((s) => (
              <li key={s}>
                <button type="button" onClick={() => setQuery(s)} className="draw-line py-1.5">
                  {s}
                </button>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <p className="mb-5 text-stone" aria-live="polite">
            {!q ? "New this season" : results.length ? `${results.length} ${results.length === 1 ? "piece" : "pieces"} for “${q}”` : `Nothing matches “${q}”. Try a fabric, a colour or a garment.`}
          </p>
          <ul className="grid grid-cols-2 gap-x-4 gap-y-8 md:grid-cols-4">
            {shown.map((p) => (
              <li key={p.slug}>
                <Link href={`/product/${p.slug}`} onClick={close} className="group block">
                  <div className="relative aspect-3/4 overflow-hidden bg-linen">
                    <Image src={productMedia(p.images[0].key)} alt="" fill sizes="(min-width: 768px) 18vw, 45vw" className="object-cover transition-transform duration-1000 ease-lux group-hover:scale-105" />
                  </div>
                  <p className="mt-3">{p.name}</p>
                  <p className="text-stone tabular-nums">{formatPrice(p.price)}</p>
                </Link>
              </li>
            ))}
          </ul>
          {results.length > 4 && (
            <Link href={`/shop?q=${encodeURIComponent(q)}`} onClick={close} data-active="true" className="draw-line mt-8 inline-block font-medium">
              See all {results.length} results
            </Link>
          )}
        </div>
      </div>
    </div>
  );
}
