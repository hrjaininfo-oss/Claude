import React, { createContext, useContext, useId } from "react";
import { clamp, f1, lerp, type P } from "../engine/math";

/** tone() applies scene lighting to every colour. flat = draw a plain silhouette (used for shadows). */
export type Paint = { tone: (hex: string) => string; flat: boolean; light: number };
export const PaintContext = createContext<Paint>({ tone: (c) => c, flat: false, light: 1 });
export const usePaint = () => useContext(PaintContext);
export const useSafeId = () => "i" + useId().replace(/[^a-zA-Z0-9]/g, "");

export const OUTLINE = "#17121f";

/** Cel-shaded shape: outline + shade colour + lit colour shifted towards the light. */
export const Cel: React.FC<{ d: string; fill: string; shade: string; shift?: number; line?: number; under?: boolean; children?: React.ReactNode }> = ({ d, fill, shade, shift = 9, line = 4, under, children }) => {
  const id = useSafeId();
  const { tone, flat, light } = usePaint();
  if (flat) return <path d={d} fill="#000" stroke="#000" strokeWidth={line} />;
  return (
    <g>
      <clipPath id={id}><path d={d} /></clipPath>
      {under && <path d={d} fill="none" stroke={tone(OUTLINE)} strokeWidth={line * 1.15} strokeLinejoin="round" />}
      <path d={d} fill={tone(shade)} />
      <g clipPath={`url(#${id})`}>
        <path d={d} fill={tone(fill)} transform={`translate(${-shift * light} ${-shift * 0.55})`} />
        {children}
      </g>
      {!under && <path d={d} fill="none" stroke={tone(OUTLINE)} strokeWidth={line} strokeLinejoin="round" strokeLinecap="round" />}
    </g>
  );
};

/** Tapered limb through three joints. Built from overlapping pieces, so even a tight bend has a clean outline. */
export const limbPath = (a: P, j: P, b: P, ra: number, rj: number, rb: number) => {
  const p1 = { x: lerp(j.x, a.x, 0.3), y: lerp(j.y, a.y, 0.3) };
  const p2 = { x: lerp(j.x, b.x, 0.3), y: lerp(j.y, b.y, 0.3) };
  const mid = { x: (p1.x + p2.x) / 4 + j.x / 2, y: (p1.y + p2.y) / 4 + j.y / 2 };
  const pts = [{ p: a, r: ra }, { p: p1, r: lerp(rj, ra, 0.24) }, { p: mid, r: rj }, { p: p2, r: lerp(rj, rb, 0.24) }, { p: b, r: rb }];
  return pts.map(({ p, r }, i) => {
    const dot = `M${f1(p.x - r)},${f1(p.y)}a${f1(r)},${f1(r)} 0 1 0 ${f1(2 * r)},0a${f1(r)},${f1(r)} 0 1 0 ${f1(-2 * r)},0Z`;
    if (i === 0) return dot;
    const o = pts[i - 1]; const len = Math.hypot(p.x - o.p.x, p.y - o.p.y) || 1;
    const nx = -(p.y - o.p.y) / len; const ny = (p.x - o.p.x) / len;
    const at = (q: P, k: number) => `${f1(q.x + nx * k)},${f1(q.y + ny * k)}`;
    return `${dot}M${at(o.p, o.r)}L${at(p, r)}L${at(p, -r)}L${at(o.p, -o.r)}Z`;
  }).join("");
};

export const ik = (hip: P, ankle: P, l1: number, l2: number, bend = 1): P => {
  const dx = ankle.x - hip.x; const dy = ankle.y - hip.y;
  const d = clamp(Math.hypot(dx, dy), 20, l1 + l2 - 0.5);
  const a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const base = Math.atan2(dy, dx);
  return { x: hip.x + Math.cos(base - a * bend) * l1, y: hip.y + Math.sin(base - a * bend) * l1 };
};
