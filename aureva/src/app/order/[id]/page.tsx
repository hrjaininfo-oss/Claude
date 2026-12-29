import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Totals } from "@/components/cart/OrderSummary";
import { ClearBagWhenPaid, RefreshWhilePending } from "@/components/checkout/OrderEffects";
import { ButtonLink } from "@/components/ui/Button";
import { formatPrice } from "@/lib/format";
import { getOrder, type OrderStatus } from "@/lib/server/orders";
import { deliveryMethods, site } from "@/lib/site";

export const metadata: Metadata = { title: "Your order", robots: { index: false }, referrer: "no-referrer" };

const copy: Record<OrderStatus, { title: string; body: (email: string) => string }> = {
  paid: { title: "Thank you.", body: () => "Your payment is confirmed and your order is being prepared. Keep this page’s link to return to the details." },
  pending_payment: { title: "Waiting for payment", body: () => "We have not received confirmation from the payment provider yet. This page updates by itself. If you closed the payment window, your bag is still saved." },
  failed: { title: "Payment did not go through", body: () => "This order was not completed and nothing will be sent. Your bag is still saved if you would like to try again." },
};

export default async function OrderPage({ params, searchParams }: PageProps<"/order/[id]">) {
  const [{ id }, { t }] = await Promise.all([params, searchParams]);
  const order = typeof t === "string" ? await getOrder(id, t) : null;
  if (!order) notFound();
  const { title, body } = copy[order.status];
  const { address: a } = order;

  return (
    <div className="gutter min-h-[80svh] pt-36 pb-(--section) lg:pt-44">
      {order.status === "paid" && <ClearBagWhenPaid orderId={order.id} />}
      {order.status === "pending_payment" && <RefreshWhilePending />}
      <h1 className="display-xl">{title}</h1>
      <p className="lede mt-6 max-w-xl">{body(order.email)}</p>
      <div className="mt-14 grid gap-x-20 gap-y-12 lg:grid-cols-[1fr_24rem]">
        <section aria-label="Items">
          <h2 className="mb-4 font-medium">Order {order.id}</h2>
          <ul className="divide-y divide-ink/12 border-y border-ink/12">
            {order.items.map((i) => (
              <li key={`${i.slug}-${i.colour}-${i.size}`} className="flex justify-between gap-6 py-4">
                <span>
                  {i.name}
                  <span className="block text-stone">
                    {i.colour}, {i.size} × {i.qty}
                  </span>
                </span>
                <span className="tabular-nums">{formatPrice(i.unitPrice * i.qty)}</span>
              </li>
            ))}
          </ul>
          <div className="mt-6 max-w-sm">
            <Totals quote={order} showDelivery />
          </div>
        </section>
        <section aria-label="Delivery">
          <h2 className="mb-4 font-medium">Delivering to</h2>
          <address className="text-stone not-italic">
            {[a.fullName, a.line1, a.line2, `${a.city} ${a.pin}`, a.state].filter(Boolean).map((l) => (
              <span key={l} className="block">
                {l}
              </span>
            ))}
          </address>
          <p className="mt-4 text-stone">{deliveryMethods.find((d) => d.id === order.deliveryMethod)?.detail}</p>
          <p className="mt-6">
            Questions? Write to{" "}
            <a href={`mailto:${site.email}?subject=Order%20${order.id}`} data-active="true" className="draw-line">
              {site.email}
            </a>
          </p>
        </section>
      </div>
      <ButtonLink href={order.status === "paid" ? "/shop" : "/checkout"} className="mt-14">
        {order.status === "paid" ? "Continue shopping" : "Return to checkout"}
      </ButtonLink>
    </div>
  );
}
