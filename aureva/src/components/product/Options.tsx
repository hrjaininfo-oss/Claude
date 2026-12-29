"use client";
import { cx } from "@/lib/format";
import type { Colour } from "@/lib/products";

/** Colour choice as a real radio group, so arrow keys work. */
export function ColourOptions({ name, colours, value, onChange, small }: { name: string; colours: Colour[]; value: string; onChange: (c: string) => void; small?: boolean }) {
  return (
    <fieldset className="min-w-0">
      <legend className="sr-only">Colour</legend>
      <div className={cx("flex", small ? "-ml-1.5" : "-ml-1.5 gap-1.5")}>
        {colours.map((c) => (
          <label key={c.name} title={c.name} className={cx("relative grid place-items-center", small ? "size-7" : "size-10")}>
            <input type="radio" name={name} value={c.name} checked={value === c.name} onChange={() => onChange(c.name)} className="peer absolute inset-0 cursor-pointer opacity-0" aria-label={c.name} />
            <span
              aria-hidden="true"
              style={{ backgroundColor: c.hex }}
              className={cx(
                "pointer-events-none rounded-full border border-ink/25 ring-ink ring-offset-2 ring-offset-ivory transition-shadow duration-300 peer-checked:ring-1 peer-focus-visible:ring-2",
                small ? "size-3.5" : "size-6",
              )}
            />
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export function SizeOptions({ name, sizes, value, onChange, compact, soldOut }: { name: string; sizes: string[]; value: string | null; onChange: (s: string) => void; compact?: boolean; soldOut?: (s: string) => boolean }) {
  return (
    <fieldset className="min-w-0">
      <legend className="sr-only">Size</legend>
      <div className={cx("grid", compact ? "gap-0" : "gap-2")} style={{ gridTemplateColumns: `repeat(${Math.max(sizes.length, 1)}, minmax(0, 1fr))` }}>
        {sizes.map((s) => (
          <label key={s} className={cx("relative grid place-items-center", compact ? "h-11" : "h-13")}>
            <input type="radio" name={name} value={s} checked={value === s} disabled={soldOut?.(s)} aria-label={soldOut?.(s) ? `${s}, sold out` : s} onChange={() => onChange(s)} className="peer absolute inset-0 cursor-pointer opacity-0 disabled:cursor-not-allowed" />
            <span
              className={cx(
                "pointer-events-none grid size-full place-items-center transition-colors duration-300 peer-focus-visible:outline peer-focus-visible:outline-offset-2 peer-focus-visible:outline-ink peer-disabled:text-stone/60 peer-disabled:line-through",
                compact
                  ? "text-stone peer-checked:text-ink peer-checked:shadow-[inset_0_-1.5px_0_var(--color-ink)] peer-hover:text-ink"
                  : "border border-ink/25 peer-checked:border-ink peer-checked:bg-ink peer-checked:text-ivory peer-hover:border-ink",
              )}
            >
              {s}
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}
