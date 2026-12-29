import Link from "next/link";
import type { ComponentProps, ReactNode } from "react";
import { cx } from "@/lib/format";

type Variant = "solid" | "outline" | "light" | "ghost-light";

const base =
  "group/btn relative isolate inline-flex min-h-13 items-center justify-center gap-3 overflow-hidden px-8 text-[0.9375rem] font-medium transition-colors duration-500 ease-lux disabled:opacity-45";
/* A second colour rises from the base on hover */
const fill =
  "before:absolute before:inset-0 before:-z-10 before:origin-bottom before:scale-y-0 before:transition-transform before:duration-600 before:ease-curtain hover:before:scale-y-100 focus-visible:before:scale-y-100 disabled:before:hidden";

const variants: Record<Variant, string> = {
  solid: "bg-ink text-ivory before:bg-gold hover:text-ink focus-visible:text-ink disabled:hover:text-ivory",
  outline: "border border-ink/80 text-ink before:bg-ink hover:text-ivory focus-visible:text-ivory disabled:hover:text-ink",
  light: "bg-ivory text-ink before:bg-gold",
  "ghost-light": "border border-ivory/70 text-ivory before:bg-ivory hover:text-ink focus-visible:text-ink",
};

export const buttonClass = (variant: Variant = "solid", className?: string) => cx(base, fill, variants[variant], className);

export function Button({ variant, className, ...props }: ComponentProps<"button"> & { variant?: Variant }) {
  return <button type="button" {...props} className={buttonClass(variant, className)} />;
}

export function ButtonLink({ variant, className, children, ...props }: ComponentProps<typeof Link> & { variant?: Variant; children: ReactNode }) {
  return (
    <Link {...props} className={buttonClass(variant, className)}>
      {children}
    </Link>
  );
}

/** Text link with a drawn underline. */
export function TextLink({ className, ...props }: ComponentProps<typeof Link>) {
  return <Link {...props} className={cx("draw-line text-[0.9375rem] font-medium", className)} data-active="true" />;
}
