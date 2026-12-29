"use client";
import { AnimatePresence, motion } from "framer-motion";
import { SlidersHorizontal } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useMemo, useState, type ReactNode } from "react";
import { Button } from "@/components/ui/Button";
import { cx } from "@/lib/format";
import { searchProducts, type Product } from "@/lib/products";
import { ProductCard } from "./ProductCard";

const SORTS = {
  featured: "Featured",
  newest: "Newest",
  "price-asc": "Price, low to high",
  "price-desc": "Price, high to low",
} as const;

const PRICES = {
  "under-25000": { label: "Under ₹25,000", test: (n: number) => n < 25000 },
  "25000-50000": { label: "₹25,000 to ₹50,000", test: (n: number) => n >= 25000 && n <= 50000 },
  "over-50000": { label: "Over ₹50,000", test: (n: number) => n > 50000 },
} as const;

type FilterKey = "category" | "size" | "colour" | "price";
const KEYS: FilterKey[] = ["category", "size", "colour", "price"];

const unique = <T,>(items: T[]) => [...new Set(items)];

export function ListingGrid({ products }: { products: Product[] }) {
  return (
    <ul className="grid grid-cols-2 gap-x-4 gap-y-12 md:grid-cols-3 lg:gap-x-6 lg:gap-y-20 xl:grid-cols-4">
      {products.map((p, i) => (
        <li key={p.slug}>
          <ProductCard product={p} headingLevel="h2" preload={i < 2} sizes="(min-width: 1280px) 23vw, (min-width: 768px) 31vw, 46vw" />
        </li>
      ))}
    </ul>
  );
}

/** Filters live in the URL, so a view can be shared, bookmarked or reached from search. */
export function ProductListing({ products }: { products: Product[] }) {
  const params = useSearchParams();
  const [open, setOpen] = useState(false);

  const selected = useMemo(
    () => Object.fromEntries(KEYS.map((k) => [k, params.get(k)?.split(",").filter(Boolean) ?? []])) as Record<FilterKey, string[]>,
    [params],
  );
  const query = params.get("q")?.trim() ?? "";
  const sort = (params.get("sort") ?? "featured") as keyof typeof SORTS;
  const activeCount = KEYS.reduce((n, k) => n + selected[k].length, 0);

  const write = (change: (p: URLSearchParams) => void) => {
    // Read the live URL: React may not have caught up with the previous change yet
    const next = new URLSearchParams(window.location.search);
    change(next);
    const qs = next.toString();
    window.history.replaceState(null, "", qs ? `?${qs}` : window.location.pathname);
  };
  const toggle = (key: FilterKey, value: string) =>
    write((p) => {
      const now = p.get(key)?.split(",").filter(Boolean) ?? [];
      const next = now.includes(value) ? now.filter((v) => v !== value) : [...now, value];
      if (next.length) p.set(key, next.join(","));
      else p.delete(key);
    });
  const clear = () => write((p) => [...KEYS, "q"].forEach((k) => p.delete(k)));

  const shown = useMemo(() => {
    const base = query ? searchProducts(query, products) : products;
    const list = base.filter(
      (p) =>
        (!selected.category.length || selected.category.includes(p.category)) &&
        (!selected.size.length || p.sizes.some((s) => selected.size.includes(s))) &&
        (!selected.colour.length || p.colours.some((c) => selected.colour.includes(c.name))) &&
        (!selected.price.length || selected.price.some((k) => PRICES[k as keyof typeof PRICES]?.test(p.price))),
    );
    if (sort === "newest") return list.sort((a, b) => b.addedOn.localeCompare(a.addedOn));
    if (sort === "price-asc") return list.sort((a, b) => a.price - b.price);
    if (sort === "price-desc") return list.sort((a, b) => b.price - a.price);
    return list;
  }, [products, query, selected, sort]);

  const sizeOrder = ["XS", "S", "M", "L", "XL", "XXL", "One Size"];
  const groups: { key: FilterKey; title: string; options: { value: string; label: ReactNode }[] }[] = [
    { key: "category", title: "Category", options: unique(products.map((p) => p.category)).map((v) => ({ value: v, label: v })) },
    {
      key: "size",
      title: "Size",
      options: unique(products.flatMap((p) => p.sizes))
        .sort((a, b) => sizeOrder.indexOf(a) - sizeOrder.indexOf(b))
        .map((v) => ({ value: v, label: v })),
    },
    {
      key: "colour",
      title: "Colour",
      options: [...new Map(products.flatMap((p) => p.colours).map((c) => [c.name, c])).values()].map((c) => ({
        value: c.name,
        label: (
          <span className="inline-flex items-center gap-2">
            <span className="size-3.5 rounded-full border border-ink/25" style={{ backgroundColor: c.hex }} />
            {c.name}
          </span>
        ),
      })),
    },
    { key: "price", title: "Price", options: Object.entries(PRICES).map(([value, { label }]) => ({ value, label })) },
  ];

  return (
    <div>
      <div className="sticky top-(--nav-h) z-30 -mx-(--gutter) border-y border-ink/10 bg-ivory px-(--gutter)">
        <div className="flex h-14 items-center justify-between gap-4">
          <button type="button" aria-expanded={open} aria-controls="filters" onClick={() => setOpen((o) => !o)} className="flex h-11 items-center gap-2.5">
            <SlidersHorizontal strokeWidth={1.4} className="size-4.5" aria-hidden="true" />
            Filter{activeCount > 0 && <span className="tabular-nums">({activeCount})</span>}
          </button>
          <p className="text-stone tabular-nums max-sm:sr-only" aria-live="polite">
            {shown.length} {shown.length === 1 ? "piece" : "pieces"}
            {query && ` for “${query}”`}
          </p>
          <label className="flex h-11 items-center gap-2">
            <span className="sr-only">Sort by</span>
            <select
              value={sort in SORTS ? sort : "featured"}
              onChange={(e) => write((p) => (e.target.value === "featured" ? p.delete("sort") : p.set("sort", e.target.value)))}
              className="h-11 max-w-44 bg-transparent text-right"
            >
              {Object.entries(SORTS).map(([v, l]) => (
                <option key={v} value={v}>
                  {l}
                </option>
              ))}
            </select>
          </label>
        </div>
        <AnimatePresence initial={false}>
          {open && (
            <motion.div
              id="filters"
              key="filters"
              initial={{ height: 0 }}
              animate={{ height: "auto" }}
              exit={{ height: 0 }}
              transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
              className="overflow-hidden"
            >
              <div data-lenis-prevent="" className="grid max-h-[62vh] grid-cols-2 gap-x-6 gap-y-8 overflow-y-auto pt-5 pb-9 lg:grid-cols-4">
                {groups.map((g) => (
                  <fieldset key={g.key}>
                    <legend className="mb-2 font-medium">{g.title}</legend>
                    {g.options.map((o) => {
                      const on = selected[g.key].includes(o.value);
                      return (
                        <label key={o.value} className="flex min-h-9 items-center gap-3">
                          <input type="checkbox" checked={on} onChange={() => toggle(g.key, o.value)} className="size-4 accent-ink" />
                          <span className={cx(!on && "text-stone")}>{o.label}</span>
                        </label>
                      );
                    })}
                  </fieldset>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {(activeCount > 0 || query) && (
        <button type="button" onClick={clear} data-active="true" className="draw-line mt-5">
          Clear {query ? "search and filters" : "filters"}
        </button>
      )}

      <div className="mt-8 lg:mt-10">
        {shown.length ? (
          <ListingGrid products={shown} />
        ) : (
          <div className="flex flex-col items-start gap-6 py-24">
            <p className="display-md max-w-lg">Nothing matches that combination.</p>
            <Button onClick={clear}>Clear and see everything</Button>
          </div>
        )}
      </div>
    </div>
  );
}
