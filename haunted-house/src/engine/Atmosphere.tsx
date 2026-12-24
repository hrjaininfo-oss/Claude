import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import type { Cam } from "./camera";
import { noise, rand } from "./math";

/** Canvas 2D layer: drifting ground fog and leaves blown by the wind. */
export const Atmosphere: React.FC<{ t: number; cam: Cam; flash: number }> = ({ t, cam, flash }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const { width, height } = useVideoConfig();
  useLayoutEffect(() => {
    const g = ref.current?.getContext("2d");
    if (!g) return;
    g.clearRect(0, 0, width, height);
    const place = (x: number, y: number, depth: number) => {
      const z = 1 + (cam.zoom - 1) * depth;
      return { x: 960 + (x - 960 - (cam.x - 960) * depth) * z, y: 540 + (y - 540 - (cam.y - 540) * depth) * z, z };
    };
    for (let i = 0; i < 20; i++) {
      const depth = 0.8 + rand(i) * 0.5;
      const span = 3400;
      const x = ((rand(i + 20) * span + t * (26 + rand(i + 40) * 46)) % span) - 900;
      const p = place(x, 860 + rand(i + 60) * 200 + noise(t * 0.4, i) * 14, depth);
      const r = (190 + rand(i + 80) * 230) * p.z;
      const a = (0.1 + rand(i + 100) * 0.1 + flash * 0.06) / Math.sqrt(p.z);
      const grad = g.createRadialGradient(0, 0, 0, 0, 0, r);
      grad.addColorStop(0, `rgba(186,196,240,${a})`); grad.addColorStop(1, "rgba(186,196,240,0)");
      g.save(); g.translate(p.x, p.y); g.scale(1, 0.32); g.fillStyle = grad; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.restore();
    }
    for (let i = 0; i < 16; i++) {
      const life = (rand(i) + t * (0.11 + rand(i + 7) * 0.09)) % 1;
      const p = place(-500 + life * 2900, 380 + rand(i + 11) * 480 + Math.sin(t * 2 + i) * 40 + life * 90, 0.9 + rand(i + 3) * 0.5);
      g.save(); g.translate(p.x, p.y); g.rotate(t * (2 + rand(i) * 3) + i); g.scale(p.z, p.z * Math.cos(t * 5 + i));
      g.fillStyle = i % 2 ? "rgba(122,78,70,.9)" : "rgba(70,58,96,.9)"; g.beginPath(); g.moveTo(-9, 0); g.quadraticCurveTo(0, -8, 10, 0); g.quadraticCurveTo(0, 8, -9, 0); g.fill(); g.restore();
    }
  }, [t, cam, flash, width, height]);
  return <AbsoluteFill><canvas ref={ref} width={width} height={height} /></AbsoluteFill>;
};
