"use client";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Totals } from "@/components/cart/OrderSummary";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { Button, ButtonLink, TextLink } from "@/components/ui/Button";
import { Field, Select } from "@/components/ui/Field";
import { postJson } from "@/hooks/useJsonForm";
import { cx, formatPrice } from "@/lib/format";
import { quote } from "@/lib/pricing";
import { getProduct, productMedia } from "@/lib/products";
import { deliveryMethods, site, type DeliveryId } from "@/lib/site";
import { addressSchema, fieldErrors, indianStates, type FieldErrors } from "@/lib/validation";
import { lineId, useShop, useShopReady } from "@/store/shop";
import { openRazorpay } from "./razorpay";

type Provider = "razorpay" | "stripe";
type Started = {
  orderId: string;
  accessToken: string;
  payment:
    | { provider: "stripe"; redirectUrl: string }
    | { provider: "razorpay"; ref: string; keyId: string; amount: number; currency: string };
};

const gateways: Record<Provider, { label: string; detail: string }> = {
  razorpay: { label: "Razorpay", detail: "UPI, cards, net banking and wallets" },
  stripe: { label: "Stripe", detail: "Credit and debit cards" },
};

function Choice({ name, checked, onChange, title, detail, aside, disabled }: { name: string; checked: boolean; onChange: () => void; title: string; detail: string; aside?: string; disabled?: boolean }) {
  return (
    <label className={cx("flex items-center gap-4 border p-5 transition-colors duration-300", checked ? "border-ink" : "border-ink/20", disabled ? "cursor-not-allowed opacity-50" : "hover:border-ink")}>
      <input type="radio" name={name} checked={checked} onChange={onChange} disabled={disabled} className="size-4 shrink-0 accent-ink" />
      <span className="flex-1">
        <span className="block font-medium">{title}</span>
        <span className="block text-stone">{detail}</span>
      </span>
      {aside && <span className="tabular-nums">{aside}</span>}
    </label>
  );
}

export function CheckoutView() {
  const router = useRouter();
  const ready = useShopReady();
  const bag = useShop((s) => s.bag);
  const form = useRef<HTMLFormElement>(null);
  const [delivery, setDelivery] = useState<DeliveryId>("standard");
  const [provider, setProvider] = useState<Provider>("razorpay");
  const [available, setAvailable] = useState<Provider[] | null>(null);
  const [errors, setErrors] = useState<FieldErrors>({});
  const [message, setMessage] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  useEffect(() => {
    if (new URLSearchParams(window.location.search).has("cancelled")) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- reads the gateway's return URL once
      setMessage("Payment was cancelled. Nothing has been charged and your bag is as you left it.");
    }
    fetch("/api/checkout")
      .then((r) => r.json())
      .then(({ providers }: { providers: Provider[] }) => {
        setAvailable(providers);
        if (providers.length) setProvider(providers[0]);
      })
      .catch(() => setAvailable([]));
  }, []);

  if (!ready) return <div className="min-h-svh" aria-busy="true" />;

  if (!bag.length) {
    return (
      <div className="gutter flex min-h-[80svh] flex-col items-start pt-36 pb-(--section) lg:pt-44">
        <SplitReveal as="h1" onLoad className="display-xl">
          Checkout
        </SplitReveal>
        <p className="lede mt-8 mb-8 max-w-md">Your bag is empty, so there is nothing to pay for yet.</p>
        <ButtonLink href="/shop">Browse the collection</ButtonLink>
      </div>
    );
  }

  const totals = quote(bag, delivery);

  const focusFirstError = () => requestAnimationFrame(() => form.current?.querySelector<HTMLElement>("[aria-invalid='true']")?.focus());

  const submit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setMessage(null);
    const parsed = addressSchema.safeParse(Object.fromEntries(new FormData(e.currentTarget)));
    if (!parsed.success) {
      setErrors(fieldErrors(parsed.error));
      setMessage("Some details need another look.");
      focusFirstError();
      return;
    }
    setErrors({});
    setPending(true);
    const address = parsed.data;
    const result = await postJson<Started>("/api/checkout", { lines: bag, address, delivery, provider });

    if (!result.ok) {
      setPending(false);
      setMessage(result.failure.error);
      const fields = result.failure.fields;
      if (fields) {
        setErrors(Object.fromEntries(Object.entries(fields).map(([k, v]) => [k.replace(/^address\./, ""), v])));
        focusFirstError();
      }
      return;
    }

    const { orderId, accessToken, payment } = result.data;
    if (payment.provider === "stripe") {
      window.location.assign(payment.redirectUrl);
      return;
    }
    try {
      const paid = await openRazorpay({
        key: payment.keyId,
        order_id: payment.ref,
        amount: payment.amount,
        currency: payment.currency,
        name: site.name,
        prefill: { name: address.fullName, email: address.email, contact: address.phone },
      });
      if (!paid) {
        setPending(false);
        setMessage("The payment window was closed. Nothing has been charged and your bag is as you left it.");
        return;
      }
      await postJson("/api/checkout/razorpay-verify", paid);
      // The order page reads the real status from the database, whatever happened above
      router.push(`/order/${orderId}?t=${accessToken}`);
    } catch {
      setPending(false);
      setMessage("The payment window could not be opened. Check your connection or any content blocker, then try again.");
    }
  };

  const err = (name: string) => errors[name];
  const none = available?.length === 0;

  return (
    <div className="gutter pt-36 pb-(--section) lg:pt-44">
      <SplitReveal as="h1" onLoad className="display-xl">
        Checkout
      </SplitReveal>
      <div className="mt-12 grid gap-x-20 gap-y-14 lg:grid-cols-[1fr_25rem]">
        <form ref={form} onSubmit={submit} noValidate className="space-y-14">
          <section aria-labelledby="co-address">
            <h2 id="co-address" className="display-md mb-7">
              Where should we send it?
            </h2>
            <div className="grid gap-x-8 gap-y-6 sm:grid-cols-2">
              <Field name="email" type="email" label="Email" autoComplete="email" error={err("email")} />
              <Field name="phone" type="tel" label="Mobile number" autoComplete="tel" error={err("phone")} />
              <div className="sm:col-span-2">
                <Field name="fullName" label="Full name" autoComplete="name" error={err("fullName")} />
              </div>
              <div className="sm:col-span-2">
                <Field name="line1" label="Address" autoComplete="address-line1" error={err("line1")} />
              </div>
              <div className="sm:col-span-2">
                <Field name="line2" label="Apartment, floor or landmark (optional)" autoComplete="address-line2" error={err("line2")} />
              </div>
              <Field name="city" label="City" autoComplete="address-level2" error={err("city")} />
              <Field name="pin" label="PIN code" inputMode="numeric" autoComplete="postal-code" maxLength={6} error={err("pin")} />
              <div className="sm:col-span-2">
                <Select name="state" label="State or union territory" autoComplete="address-level1" defaultValue="" error={err("state")}>
                  <option value="" disabled>
                    Choose
                  </option>
                  {indianStates.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </Select>
              </div>
            </div>
          </section>

          <fieldset>
            <legend className="display-md mb-6">How soon?</legend>
            <div className="grid gap-3">
              {deliveryMethods.map((d) => (
                <Choice key={d.id} name="deliveryChoice" checked={delivery === d.id} onChange={() => setDelivery(d.id)} title={d.label} detail={d.detail} aside={d.price ? formatPrice(d.price) : "Complimentary"} />
              ))}
            </div>
          </fieldset>

          <fieldset>
            <legend className="display-md mb-6">Payment</legend>
            {none && (
              <p className="mb-5 border-l-2 border-gold bg-linen px-5 py-4">
                Online payment is not switched on yet, so orders cannot be completed. You can check your details here; nothing will be charged.
              </p>
            )}
            <div className="grid gap-3">
              {(Object.keys(gateways) as Provider[]).map((g) => (
                <Choice key={g} name="providerChoice" checked={provider === g} onChange={() => setProvider(g)} title={gateways[g].label} detail={gateways[g].detail} disabled={!!available?.length && !available.includes(g)} />
              ))}
            </div>
          </fieldset>

          <div>
            <div role="alert">{message && <p className="mb-5 border-l-2 border-[#9a2f1f] pl-4">{message}</p>}</div>
            <Button type="submit" disabled={pending || !available} className="w-full sm:w-auto sm:min-w-72">
              {pending ? "One moment…" : `Pay ${formatPrice(totals.total)}`}
            </Button>
            <p className="mt-4 max-w-md text-stone">You will finish on the payment provider’s secure page. AUREVA never sees or stores card details.</p>
          </div>
        </form>

        <aside aria-label="Order summary" className="h-fit max-lg:order-first lg:sticky lg:top-28">
          <ul className="mb-6 space-y-4 border-b border-ink/15 pb-6">
            {bag.map((l) => {
              const p = getProduct(l.slug)!;
              return (
                <li key={lineId(l)} className="flex gap-4">
                  <span className="relative block aspect-3/4 w-16 shrink-0 overflow-hidden bg-linen">
                    <Image src={productMedia(p.images[0].key)} alt="" fill sizes="64px" className="object-cover" />
                  </span>
                  <span className="flex-1">
                    <span className="block">{p.name}</span>
                    <span className="block text-stone">
                      {l.colour}
                      {l.size !== "One Size" && `, ${l.size}`} × {l.qty}
                    </span>
                  </span>
                  <span className="tabular-nums">{formatPrice(p.price * l.qty)}</span>
                </li>
              );
            })}
          </ul>
          <Totals quote={totals} showDelivery />
          <p className="mt-4 text-stone">Prices include all taxes.</p>
          <TextLink href="/cart" className="mt-4 inline-block">
            Edit bag
          </TextLink>
        </aside>
      </div>
    </div>
  );
}
