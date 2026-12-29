import type Stripe from "stripe";
import { fail, handled } from "@/lib/server/http";
import { markFailed, markPaid } from "@/lib/server/orders";
import { stripe } from "@/lib/server/payments";

/** Subscribe to checkout.session.completed, .async_payment_succeeded, .async_payment_failed and .expired */
export const POST = (request: Request) =>
  handled("stripe-webhook", async () => {
    const client = stripe();
    const secret = process.env.STRIPE_WEBHOOK_SECRET?.trim();
    if (!client || !secret) return fail(503, "Stripe is not configured.");

    let event: Stripe.Event;
    try {
      event = await client.webhooks.constructEventAsync(await request.text(), request.headers.get("stripe-signature") ?? "", secret);
    } catch {
      return fail(400, "Bad signature.");
    }

    switch (event.type) {
      case "checkout.session.completed":
      case "checkout.session.async_payment_succeeded": {
        const session = event.data.object;
        if (session.payment_status !== "paid") break; // delayed methods report again later
        const ref = typeof session.payment_intent === "string" ? session.payment_intent : (session.payment_intent?.id ?? session.id);
        const status = await markPaid("stripe", session.id, ref, session.amount_total ?? 0, session.currency ?? "");
        if (status === "mismatch" || status === "unknown") console.error("[stripe-webhook]", session.id, status);
        break;
      }
      case "checkout.session.async_payment_failed":
      case "checkout.session.expired":
        await markFailed("stripe", event.data.object.id);
        break;
    }
    return Response.json({ received: true });
  });
