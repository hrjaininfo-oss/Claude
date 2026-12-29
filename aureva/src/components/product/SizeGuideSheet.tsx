"use client";
import { useState } from "react";
import { Sheet, SheetHeader } from "@/components/ui/Sheet";
import { useUI } from "@/store/ui";

const tables = {
  women: {
    cols: ["Size", "India / UK", "Bust", "Waist", "Hip"],
    rows: [
      ["XS", "6", [81, 84], [63, 66], [89, 92]],
      ["S", "8 to 10", [85, 90], [67, 72], [93, 98]],
      ["M", "12", [91, 96], [73, 78], [99, 104]],
      ["L", "14", [97, 102], [79, 84], [105, 110]],
      ["XL", "16", [103, 109], [85, 91], [111, 117]],
    ],
  },
  men: {
    cols: ["Size", "India / UK", "Chest", "Waist", "Hip"],
    rows: [
      ["S", "36", [89, 94], [74, 79], [89, 94]],
      ["M", "38 to 40", [95, 102], [80, 87], [95, 102]],
      ["L", "42", [103, 108], [88, 93], [103, 108]],
      ["XL", "44", [109, 114], [94, 99], [109, 114]],
      ["XXL", "46", [115, 121], [100, 106], [115, 121]],
    ],
  },
} as const;

export function SizeGuideSheet() {
  const open = useUI((s) => s.panel === "size-guide");
  return (
    <Sheet open={open} label="Size guide" side="center">
      <SheetHeader title="Size guide" />
      <Guide />
    </Sheet>
  );
}

function Guide() {
  const guide = useUI((s) => s.guide);
  const [unit, setUnit] = useState<"cm" | "in">("cm");
  const table = tables[guide];
  const show = (r: readonly [number, number]) =>
    r.map((n) => (unit === "cm" ? n : Math.round((n / 2.54) * 2) / 2)).join("–");
  return (
    <div className="overflow-y-auto px-6 pb-8 sm:px-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <p className="text-stone">{guide === "women" ? "Women" : "Men"}, body measurements</p>
        <div role="group" aria-label="Units" className="flex gap-5">
          {(["cm", "in"] as const).map((u) => (
            <button key={u} type="button" aria-pressed={unit === u} data-active={unit === u} onClick={() => setUnit(u)} className="draw-line py-1">
              {u === "cm" ? "Centimetres" : "Inches"}
            </button>
          ))}
        </div>
      </div>
      <div className="mt-5 overflow-x-auto">
        <table className="w-full text-left whitespace-nowrap tabular-nums max-sm:text-[0.875rem]">
          <thead>
            <tr className="border-b border-ink/30">
              {table.cols.map((c) => (
                <th key={c} scope="col" className="py-3 pr-2.5 sm:pr-4 font-medium">
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {table.rows.map((row) => (
              <tr key={row[0]} className="border-b border-ink/10">
                {row.map((cell, i) =>
                  i === 0 ? (
                    <th key={i} scope="row" className="py-3.5 pr-2.5 sm:pr-4 font-medium">
                      {cell as string}
                    </th>
                  ) : (
                    <td key={i} className="py-3.5 pr-2.5 sm:pr-4 whitespace-nowrap">
                      {typeof cell === "string" ? cell : show(cell)}
                    </td>
                  ),
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-5 max-w-prose text-stone">
        Measure over light clothing with the tape level and relaxed. Between two sizes, take the larger for coats and tailoring.
      </p>
    </div>
  );
}
