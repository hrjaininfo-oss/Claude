import { handled, fail } from "@/lib/server/http";
import { markPaid } from "@/lib/server/orders";
import { hmacMatches } from "@/lib/server/payments";

/** Subscribe this endpoint to `payment.captured` in the Razorpay dashboard. */
export const POST = (request: Request) =>
  handled("razorpay-webhook", async () => {
    const secret = process.env.RAZORPAY_WEBHOOK_SECRET?.trim();
    if (!secret) return fail(503, "Webhook secret is not configured.");
    const body = await request.text();
    if (!hmacMatches(body, request.headers.get("x-razorpay-signature") ?? "", secret)) return fail(400, "Bad signature.");

    const event = JSON.parse(body) as {
      event: string;
      payload?: { payment?: { entity?: { id: string; order_id: string | null; amount: number; currency: string } } };
    };
    const payment = event.payload?.payment?.entity;
    // payment.failed is deliberately ignored: the same Razorpay order can still be paid on a retry
    if (event.event === "payment.captured" && payment?.order_id) {
      const status = await markPaid("razorpay", payment.order_id, payment.id, payment.amount, payment.currency);
      if (status === "mismatch" || status === "unknown") console.error("[razorpay-webhook]", payment.order_id, status);
    }
    return Response.json({ received: true });
  });
