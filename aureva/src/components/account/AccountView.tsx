"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { Button, ButtonLink, TextLink } from "@/components/ui/Button";
import { Field } from "@/components/ui/Field";
import { postJson, useJsonForm } from "@/hooks/useJsonForm";
import { formatPrice } from "@/lib/format";
import { useShop, useShopReady } from "@/store/shop";

interface User {
  name: string;
  email: string;
}
interface OrderRow {
  id: string;
  total: number;
  createdAt: number;
  items: { name: string; qty: number }[];
}
type State = { status: "loading" } | { status: "error" } | { status: "ready"; user: User | null; orders: OrderRow[] };

function AuthForm({ mode, onDone }: { mode: "login" | "register"; onDone: () => void }) {
  const { submit, pending, failure, errors } = useJsonForm(`/api/auth/${mode}`, onDone);
  return (
    <form
      noValidate
      className="space-y-6"
      onSubmit={(e) => {
        e.preventDefault();
        void submit(Object.fromEntries(new FormData(e.currentTarget)));
      }}
    >
      {mode === "register" && <Field name="name" label="Full name" autoComplete="name" error={errors.name} />}
      <Field name="email" type="email" label="Email" autoComplete="email" error={errors.email} />
      <Field name="password" type="password" label="Password" autoComplete={mode === "login" ? "current-password" : "new-password"} hint={mode === "register" ? "At least 10 characters" : undefined} error={errors.password} />
      <div role="alert">{failure && !failure.fields && <p className="border-l-2 border-[#9a2f1f] pl-4">{failure.error}</p>}</div>
      <Button type="submit" disabled={pending} className="w-full">
        {pending ? "One moment…" : mode === "login" ? "Sign in" : "Create account"}
      </Button>
    </form>
  );
}

export function AccountView() {
  const [state, setState] = useState<State>({ status: "loading" });
  const [mode, setMode] = useState<"login" | "register">("login");
  const ready = useShopReady();
  const wishes = useShop((s) => s.wishlist.length);

  const load = useCallback(
    () =>
      fetch("/api/account", { cache: "no-store" })
        .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
        .then((d) => setState({ status: "ready", ...d }))
        .catch(() => setState({ status: "error" })),
    [],
  );
  useEffect(() => void load(), [load]);

  if (state.status === "loading") return <div className="min-h-svh" aria-busy="true" />;

  if (state.status === "error") {
    return (
      <div className="gutter flex min-h-[80svh] flex-col items-start gap-8 pt-36 lg:pt-44">
        <h1 className="display-xl">Account</h1>
        <p className="lede max-w-md">We could not reach your account just now. Your bag and wishlist are safe on this device.</p>
        <Button onClick={() => void load()}>Try again</Button>
      </div>
    );
  }

  if (!state.user) {
    return (
      <div className="gutter grid min-h-svh gap-x-20 gap-y-12 pt-36 pb-(--section) lg:grid-cols-2 lg:pt-44">
        <div>
          <SplitReveal key={mode} as="h1" onLoad className="display-xl">
            {mode === "login" ? "Welcome back" : "Join the house"}
          </SplitReveal>
          <p className="lede mt-6 max-w-sm text-stone">
            {mode === "login" ? "Sign in to see your orders." : "An account keeps your orders in one place. You can always check out without one."}
          </p>
        </div>
        <div className="max-w-md lg:pt-4">
          <AuthForm key={mode} mode={mode} onDone={() => void load()} />
          <p className="mt-8 text-stone">
            {mode === "login" ? "New to AUREVA? " : "Already have an account? "}
            <button type="button" onClick={() => setMode(mode === "login" ? "register" : "login")} data-active="true" className="draw-line text-ink">
              {mode === "login" ? "Create an account" : "Sign in"}
            </button>
          </p>
          {mode === "login" && (
            <p className="mt-3 text-stone">
              Forgotten your password?{" "}
              <Link href="/contact" data-active="true" className="draw-line text-ink">
                Write to us
              </Link>
            </p>
          )}
        </div>
      </div>
    );
  }

  const { user, orders } = state;
  return (
    <div className="gutter min-h-[80svh] pt-36 pb-(--section) lg:pt-44">
      <SplitReveal as="h1" onLoad className="display-xl">
        {`Hello, ${user.name.split(" ")[0]}`}
      </SplitReveal>
      <div className="mt-14 grid gap-x-20 gap-y-14 lg:grid-cols-[1fr_20rem]">
        <section aria-labelledby="orders">
          <h2 id="orders" className="display-md mb-6">
            Orders
          </h2>
          {orders.length ? (
            <ul className="divide-y divide-ink/12 border-y border-ink/12">
              {orders.map((o) => (
                <li key={o.id} className="grid gap-x-8 gap-y-1 py-5 sm:grid-cols-[auto_1fr_auto]">
                  <span className="font-medium">{o.id}</span>
                  <span className="text-stone">{o.items.map((i) => (i.qty > 1 ? `${i.name} × ${i.qty}` : i.name)).join(", ")}</span>
                  <span className="tabular-nums">
                    {formatPrice(o.total)}
                    <span className="block text-stone">{new Date(o.createdAt).toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" })}</span>
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <div className="flex flex-col items-start gap-6">
              <p className="text-stone">No orders yet. When you place one while signed in, it will appear here.</p>
              <ButtonLink href="/new-arrivals">See new arrivals</ButtonLink>
            </div>
          )}
        </section>
        <aside className="space-y-8">
          <div>
            <h2 className="mb-2 font-medium">Details</h2>
            <p>{user.name}</p>
            <p className="break-words text-stone">{user.email}</p>
          </div>
          <TextLink href="/wishlist" className="inline-block">
            Wishlist{ready && wishes ? ` (${wishes})` : ""}
          </TextLink>
          <Button
            variant="outline"
            className="w-full"
            onClick={async () => {
              await postJson("/api/auth/logout", {});
              await load();
            }}
          >
            Sign out
          </Button>
        </aside>
      </div>
    </div>
  );
}
