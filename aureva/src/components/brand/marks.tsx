import { cx } from "@/lib/format";

/**
 * AUREVA wordmark, drawn as geometry rather than set in a font.
 * The A carries no crossbar and the V is the same letter turned over,
 * so the word opens and closes on one shape. Units: 100 tall.
 */
export const A_PATH = "M0 100 L43.5 0 H52.5 L94 100 H79.5 L46 14.5 L5 100 Z";
const V_PATH = "M94 0 L50.5 100 H41.5 L0 0 H14.5 L48 85.5 L89 0 Z";

export const LETTERS: { d: string; x: number; w: number }[] = (() => {
  const shapes = [
    { d: A_PATH, w: 94, gap: 26 },
    { d: "M0 0 H12.5 V63 C12.5 84 22 95 40 95 C58 95 68 84 68 62 V0 H72.5 V63 C72.5 88 59 101.5 38 101.5 C14 101.5 0 88 0 64 Z", w: 72.5, gap: 40 },
    { d: "M0 0 H33 C54 0 65 10 65 26.5 C65 42 55 51.5 38 53 L74 100 H58.5 L23.5 53.5 H12.5 V100 H0 Z M12.5 4.5 V49 H30 C44 49 51.5 41 51.5 26.5 C51.5 12 44 4.5 30 4.5 Z", w: 74, gap: 34 },
    { d: "M0 0 H56 V4.5 H12.5 V47.5 H47 V52 H12.5 V95.5 H58 V100 H0 Z", w: 58, gap: 22 },
    { d: V_PATH, w: 94, gap: 2 },
    { d: A_PATH, w: 94, gap: 0 },
  ];
  let x = 0;
  return shapes.map(({ d, w, gap }) => {
    const letter = { d, x, w };
    x += w + gap;
    return letter;
  });
})();

const last = LETTERS[LETTERS.length - 1];
export const WORDMARK_WIDTH = last.x + last.w;

export function Wordmark({ className, title = "AUREVA" }: { className?: string; title?: string }) {
  return (
    <svg viewBox={`0 0 ${WORDMARK_WIDTH} 101.5`} className={cx("fill-current", className)} role="img" aria-label={title}>
      {LETTERS.map((l, i) => (
        <path key={i} d={l.d} transform={`translate(${l.x} 0)`} fillRule="evenodd" />
      ))}
    </svg>
  );
}

/** The A alone, with the crossbar returned as a single gold hairline. */
export function Monogram({ className, bar = "var(--color-gold)" }: { className?: string; bar?: string }) {
  return (
    <svg viewBox="-10 -6 114 112" className={cx("fill-current", className)} aria-hidden="true">
      <path d={A_PATH} />
      <rect x="-8" y="68" width="110" height="3" fill={bar} />
    </svg>
  );
}
