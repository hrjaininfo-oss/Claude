"use client";
import { useEffect, useRef, useState } from "react";
import { gsap } from "@/lib/gsap";

/**
 * A small gold point that opens into a ring over anything interactive.
 * Elements can name the action with data-cursor-label="View".
 */
export function Cursor() {
  const root = useRef<HTMLDivElement>(null);
  const [label, setLabel] = useState("");
  const [state, setState] = useState<"idle" | "link" | "label" | "text">("idle");
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const html = document.documentElement;
    const mm = gsap.matchMedia();
    mm.add("(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)", () => {
      const el = root.current!;
      const x = gsap.quickTo(el, "x", { duration: 0.28, ease: "power3.out" });
      const y = gsap.quickTo(el, "y", { duration: 0.28, ease: "power3.out" });
      let live = false;

      const move = (e: PointerEvent) => {
        if (e.pointerType !== "mouse") return;
        if (!live) {
          live = true;
          gsap.set(el, { x: e.clientX, y: e.clientY });
          html.dataset.cursor = "on";
          setShown(true);
        }
        x(e.clientX);
        y(e.clientY);
      };
      const over = (e: PointerEvent) => {
        const target = e.target as Element;
        const named = target.closest<HTMLElement>("[data-cursor-label]");
        const link = target.closest("a, button, label, summary, select, [role='button']");
        if (target.closest("input, textarea")) setState("text");
        else if (link && (!named || !link.contains(named))) setState("link");
        else if (named) {
          setLabel(named.dataset.cursorLabel ?? "");
          setState("label");
        } else setState("idle");
      };
      const leave = () => setShown(false);
      const enter = () => live && setShown(true);
      window.addEventListener("pointermove", move, { passive: true });
      window.addEventListener("pointerover", over, { passive: true });
      html.addEventListener("pointerleave", leave);
      html.addEventListener("pointerenter", enter);
      return () => {
        window.removeEventListener("pointermove", move);
        window.removeEventListener("pointerover", over);
        html.removeEventListener("pointerleave", leave);
        html.removeEventListener("pointerenter", enter);
        delete html.dataset.cursor;
      };
    });
    return () => mm.revert();
  }, []);

  const size = { idle: "size-2.5 bg-gold", link: "size-11 border border-gold bg-gold/15", label: "size-20 bg-ink text-ivory", text: "size-0" }[state];

  return (
    <div ref={root} aria-hidden="true" className="pointer-events-none fixed top-0 left-0 z-[190] hidden [@media(hover:hover)_and_(pointer:fine)]:block">
      <div
        className={`-translate-1/2 grid place-items-center rounded-full transition-[width,height,opacity,background-color] duration-400 ease-lux ${size} ${shown ? "opacity-100" : "opacity-0"}`}
      >
        {state === "label" && <span className="text-[0.8125rem] font-medium">{label}</span>}
      </div>
    </div>
  );
}
