import React, { createContext, useContext, useId } from "react";
import { clamp, f1, lerp, type P } from "../engine/math";

/** tone() applies scene lighting to every colour. flat = draw a plain silhouette (used for shadows). */
export type Paint = { tone: (hex: string) => string; flat: boolean; light: number };
export const PaintContext = createContext<Paint>({ tone: (c) => c, flat: false, light: 1 });
export const usePaint = () => useContext(PaintContext);
export const useSafeId = () => "i" + useId().replace(/[^a-zA-Z0-9]/g, "");

export const OUTLINE = "#17121f";

/** Cel-shaded shape: outline + shade colour + lit colour shifted towards the light. */
export const Cel: React.FC<{ d: string; fill: string; shade: string; shift?: number; line?: number; children?: React.ReactNode }> = ({ d, fill, shade, shift = 9, line = 4, children }) => {
  const id = useSafeId();
  const { tone, flat, light } = usePaint();
  if (flat) return <path d={d} fill="#000" stroke="#000" strokeWidth={line} />;
  return (
    <g>
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill={tone(shade)} />
      <g clipPath={`url(#${id})`}>
        <path d={d} fill={tone(fill)} transform={`translate(${-shift * light} ${-shift * 0.55})`} />
        {children}
      </g>
      <path d={d} fill="none" stroke={tone(OUTLINE)} strokeWidth={line} strokeLinejoin="round" strokeLinecap="round" />
    </g>
  );
};

/** Tapered limb through three joints with a rounded elbow/knee. */
export const limbPath = (a: P, j: P, b: P, ra: number, rj: number, rb: number, capA = true) => {
  const pts: { p: P; r: number }[] = [];
  const s = 0.34;
  const p1 = { x: lerp(j.x, a.x, s), y: lerp(j.y, a.y, s) };
  const p2 = { x: lerp(j.x, b.x, s), y: lerp(j.y, b.y, s) };
  for (let i = 0; i <= 5; i++) { const k = i / 5; pts.push({ p: { x: lerp(a.x, p1.x, k), y: lerp(a.y, p1.y, k) }, r: lerp(ra, rj, k * 0.8) }); }
  for (let i = 1; i < 8; i++) {
    const k = i / 8; const u = 1 - k;
    pts.push({ p: { x: u * u * p1.x + 2 * u * k * j.x + k * k * p2.x, y: u * u * p1.y + 2 * u * k * j.y + k * k * p2.y }, r: rj + (ra - rj) * 0.2 * u * u + (rb - rj) * 0.2 * k * k });
  }
  for (let i = 0; i <= 5; i++) { const k = i / 5; pts.push({ p: { x: lerp(p2.x, b.x, k), y: lerp(p2.y, b.y, k) }, r: lerp(rj, rb, 0.2 + k * 0.8) }); }
  const L: string[] = []; const R: string[] = [];
  pts.forEach(({ p, r }, i) => {
    const q = pts[Math.min(i + 1, pts.length - 1)].p; const o = pts[Math.max(i - 1, 0)].p;
    const len = Math.hypot(q.x - o.x, q.y - o.y) || 1;
    const nx = -(q.y - o.y) / len; const ny = (q.x - o.x) / len;
    L.push(`${f1(p.x + nx * r)},${f1(p.y + ny * r)}`); R.unshift(`${f1(p.x - nx * r)},${f1(p.y - ny * r)}`);
  });
  const cap = capA ? `A${ra},${ra} 0 0 1 ${L[0]}` : "";
  return `M${L.join("L")}A${rb},${rb} 0 0 1 ${R[0]}L${R.join("L")}${cap}Z`;
};

export const ik = (hip: P, ankle: P, l1: number, l2: number, bend = 1): P => {
  const dx = ankle.x - hip.x; const dy = ankle.y - hip.y;
  const d = clamp(Math.hypot(dx, dy), 20, l1 + l2 - 0.5);
  const a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const base = Math.atan2(dy, dx);
  return { x: hip.x + Math.cos(base - a * bend) * l1, y: hip.y + Math.sin(base - a * bend) * l1 };
};
