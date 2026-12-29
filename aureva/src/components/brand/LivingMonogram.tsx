"use client";
import dynamic from "next/dynamic";
import { Component, useEffect, useRef, useState, type ReactNode } from "react";
import { MOTION_OK } from "@/lib/gsap";
import { Monogram } from "./marks";

const Scene = dynamic(() => import("./Monogram3D"), { ssr: false });

class Fallback extends Component<{ children: ReactNode; fallback: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}

function hasWebGL() {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

/** Loads the 3D mark only when it is about to be seen, and stops drawing when it is not. */
export function LivingMonogram({ className }: { className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [load, setLoad] = useState(false);
  const [active, setActive] = useState(false);

  useEffect(() => {
    if (!window.matchMedia(MOTION_OK).matches || !hasWebGL()) return;
    const io = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) setLoad(true);
        setActive(e.isIntersecting);
      },
      { rootMargin: "25% 0px" },
    );
    io.observe(ref.current!);
    return () => io.disconnect();
  }, []);

  const still = <Monogram className="absolute inset-0 m-auto h-3/5 text-gold" bar="var(--color-ivory)" />;
  return (
    <div ref={ref} className={className} aria-hidden="true">
      {load ? (
        <Fallback fallback={still}>
          <Scene active={active} />
        </Fallback>
      ) : (
        still
      )}
    </div>
  );
}
