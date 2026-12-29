"use client";
import { useId, type ComponentProps, type ReactNode } from "react";
import { cx } from "@/lib/format";

const control =
  "w-full border-b bg-transparent py-3 text-base outline-none transition-colors duration-300 placeholder:text-stone/70 focus:border-ink";

interface Shared {
  label: string;
  error?: string;
  hint?: string;
}

function Shell({ id, label, error, hint, children }: Shared & { id: string; children: ReactNode }) {
  return (
    <div>
      <label htmlFor={id} className="block text-sm text-stone">
        {label}
      </label>
      {children}
      {error ? (
        <p id={`${id}-note`} className="mt-2 text-sm text-[#9a2f1f]">
          {error}
        </p>
      ) : hint ? (
        <p id={`${id}-note`} className="mt-2 text-sm text-stone">
          {hint}
        </p>
      ) : null}
    </div>
  );
}

const aria = (id: string, error?: string, hint?: string) => ({
  "aria-invalid": error ? true : undefined,
  "aria-describedby": error || hint ? `${id}-note` : undefined,
});
const border = (error?: string) => (error ? "border-[#9a2f1f]" : "border-ink/30");

export function Field({ label, error, hint, className, ...props }: Shared & ComponentProps<"input">) {
  const id = useId();
  return (
    <Shell id={id} label={label} error={error} hint={hint}>
      <input id={id} {...props} {...aria(id, error, hint)} className={cx(control, border(error), className)} />
    </Shell>
  );
}

export function TextArea({ label, error, hint, className, ...props }: Shared & ComponentProps<"textarea">) {
  const id = useId();
  return (
    <Shell id={id} label={label} error={error} hint={hint}>
      <textarea id={id} rows={5} {...props} {...aria(id, error, hint)} className={cx(control, border(error), "resize-y", className)} />
    </Shell>
  );
}

export function Select({ label, error, hint, className, children, ...props }: Shared & ComponentProps<"select">) {
  const id = useId();
  return (
    <Shell id={id} label={label} error={error} hint={hint}>
      <select id={id} {...props} {...aria(id, error, hint)} className={cx(control, border(error), "rounded-none", className)}>
        {children}
      </select>
    </Shell>
  );
}
