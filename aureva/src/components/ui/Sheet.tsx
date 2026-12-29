"use client";
import { AnimatePresence, motion } from "framer-motion";
import { X } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { cx } from "@/lib/format";
import { useUI } from "@/store/ui";

const EASE = [0.76, 0, 0.24, 1] as const;
const FOCUSABLE = "a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex='-1'])";

const sides = {
  right: { hidden: { x: "100%" }, shown: { x: 0 }, className: "right-0 inset-y-0 w-full max-w-lg" },
  left: { hidden: { x: "-100%" }, shown: { x: 0 }, className: "left-0 inset-y-0 w-full max-w-lg" },
  top: { hidden: { y: "-100%" }, shown: { y: 0 }, className: "top-0 inset-x-0 max-h-dvh" },
  center: { hidden: { opacity: 0, y: 40 }, shown: { opacity: 1, y: 0 }, className: "inset-x-4 top-[8vh] mx-auto max-h-[84vh] max-w-3xl" },
};

interface Props {
  open: boolean;
  label: string;
  side: keyof typeof sides;
  children: ReactNode;
  className?: string;
  tone?: "ivory" | "ink";
}

/** Modal surface shared by the menu, bag, search and size guide: focus trap, Escape, restore focus. */
export function Sheet({ open, label, side, children, className, tone = "ivory" }: Props) {
  const close = useUI((s) => s.close);
  const { hidden, shown, className: place } = sides[side];

  return (
    <AnimatePresence>
      {open && (
        <div className="vt-sheet fixed inset-0 z-[150]">
          <motion.div
            className="absolute inset-0 bg-ink/45"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            onClick={close}
          />
          <Surface
            label={label}
            close={close}
            motionProps={{ initial: hidden, animate: shown, exit: hidden, transition: { duration: 0.65, ease: EASE } }}
            className={cx("absolute flex flex-col overflow-hidden", tone === "ink" ? "bg-ink text-ivory" : "bg-ivory text-ink", place, className)}
          >
            {children}
          </Surface>
        </div>
      )}
    </AnimatePresence>
  );
}

function Surface({
  label,
  close,
  motionProps,
  className,
  children,
}: {
  label: string;
  close: () => void;
  motionProps: object;
  className: string;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current!;
    const previous = document.activeElement as HTMLElement | null;
    (el.querySelector<HTMLElement>("[data-autofocus]") ?? el).focus({ preventScroll: true });

    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") close();
      if (e.key !== "Tab") return;
      const items = [...el.querySelectorAll<HTMLElement>(FOCUSABLE)].filter((n) => n.offsetParent !== null);
      if (!items.length) return;
      const first = items[0];
      const last = items[items.length - 1];
      const active = document.activeElement;
      if (e.shiftKey && (active === first || active === el)) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && active === last) {
        e.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      previous?.focus({ preventScroll: true });
    };
  }, [close]);

  return (
    <motion.div ref={ref} role="dialog" aria-modal="true" aria-label={label} tabIndex={-1} data-lenis-prevent="" className={cx("outline-none", className)} {...motionProps}>
      {children}
    </motion.div>
  );
}

export function SheetHeader({ title }: { title: ReactNode }) {
  const close = useUI((s) => s.close);
  return (
    <div className="flex shrink-0 items-center justify-between px-6 pt-6 pb-4 sm:px-8">
      <h2 className="display-md">{title}</h2>
      <button type="button" onClick={close} aria-label="Close" className="-mr-2 grid size-11 place-items-center">
        <X strokeWidth={1.4} className="size-6" />
      </button>
    </div>
  );
}
