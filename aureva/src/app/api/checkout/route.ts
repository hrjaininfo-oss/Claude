import { currentUser } from "@/lib/server/auth";
import { fail, handled, rateLimit, readBody } from "@/lib/server/http";
import { createOrder, newOrderIds, unavailableLines } from "@/lib/server/orders";
import { configuredProviders, startPayment } from "@/lib/server/payments";
import { quote as priceBag } from "@/lib/pricing";
import { checkoutSchema } from "@/lib/validation";

/** Which gateways have keys. The client uses this to decide what it can offer. */
export async function GET() {
  return Response.json({ providers: configuredProviders() }, { headers: { "Cache-Control": "no-store" } });
}

export const POST = (request: Request) =>
  handled("checkout", async () => {
    const limited = rateLimit(request, "checkout", 12);
    if (limited) return limited;
    const { data, response } = await readBody(request, checkoutSchema);
    if (response) return response;

    if (!configuredProviders().includes(data.provider)) {
      return fail(503, "Payments are not switched on for this store yet. Nothing has been charged and no order was placed.", {
        code: "payments_not_configured",
      });
    }

    let quote;
    try {
      quote = priceBag(data.lines, data.delivery);
    } catch {
      return fail(409, "An item in your bag is no longer available. Review your bag and try again.");
    }

    const short = await unavailableLines(quote);
    if (short.length) {
      const names = short.map((s) => `${s.name} (${s.colour}, ${s.size}${s.left ? `, ${s.left} left` : ", sold out"})`);
      return fail(409, `Not enough stock for ${names.join("; ")}. Adjust your bag to continue.`);
    }

    const ids = newOrderIds();
    const payment = await startPayment(data.provider, {
      orderId: ids.id,
      accessToken: ids.accessToken,
      email: data.address.email,
      quote,
    });
    if (!payment) return fail(503, "This payment method is unavailable. Nothing has been charged.");

    const user = await currentUser();
    await createOrder({
      ...ids,
      userId: user?.id ?? null,
      address: data.address,
      delivery: data.delivery,
      quote,
      provider: payment.provider,
      providerRef: payment.ref,
    });
    return Response.json({ orderId: ids.id, accessToken: ids.accessToken, payment });
  });
