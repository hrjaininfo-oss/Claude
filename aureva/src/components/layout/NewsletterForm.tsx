"use client";
import { ArrowRight } from "lucide-react";
import { useId } from "react";
import { useJsonForm } from "@/hooks/useJsonForm";
import { cx } from "@/lib/format";

export function NewsletterForm({ large = false }: { large?: boolean }) {
  const id = useId();
  const { submit, pending, done, failure, errors } = useJsonForm("/api/newsletter");
  const message = done ? "You’re on the list. Welcome to AUREVA." : (errors.email ?? failure?.error);
  return (
    <form
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        void submit({ email: String(new FormData(e.currentTarget).get("email") ?? "") });
      }}
    >
      <label htmlFor={id} className={large ? "sr-only" : "block text-ivory/75"}>
        {large ? "Email address" : "New collections, by email"}
      </label>
      <div className="flex items-center border-b border-ivory/45 transition-colors focus-within:border-ivory">
        <input
          id={id}
          name="email"
          type="email"
          autoComplete="email"
          placeholder="Email address"
          disabled={done}
          aria-invalid={failure ? true : undefined}
          aria-describedby={`${id}-note`}
          className={cx("w-full min-w-0 bg-transparent outline-none placeholder:text-ivory/60", large ? "py-5 text-xl" : "py-3")}
        />
        <button type="submit" disabled={pending || done} aria-label="Subscribe" className="group grid size-12 shrink-0 place-items-center disabled:opacity-40">
          <ArrowRight strokeWidth={1.4} className="size-6 transition-transform duration-500 ease-lux group-hover:translate-x-1" />
        </button>
      </div>
      <p id={`${id}-note`} role="status" className="mt-3 min-h-6 text-[0.9375rem] text-ivory/85">
        {message}
      </p>
    </form>
  );
}
