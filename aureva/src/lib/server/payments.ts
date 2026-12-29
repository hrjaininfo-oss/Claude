import "server-only";
import { createHmac, timingSafeEqual } from "node:crypto";
import Razorpay from "razorpay";
import Stripe from "stripe";
import type { Quote } from "../pricing";
import { site } from "../site";

export type Provider = "razorpay" | "stripe";

const env = (name: string) => process.env[name]?.trim() || undefined;

export const razorpayKeys = () => {
  const keyId = env("RAZORPAY_KEY_ID");
  const keySecret = env("RAZORPAY_KEY_SECRET");
  return keyId && keySecret ? { keyId, keySecret } : null;
};

export const configuredProviders = (): Provider[] => [
  ...(razorpayKeys() ? (["razorpay"] as const) : []),
  ...(env("STRIPE_SECRET_KEY") ? (["stripe"] as const) : []),
];

export const stripe = () => {
  const key = env("STRIPE_SECRET_KEY");
  return key ? new Stripe(key) : null;
};

export type PaymentStart =
  | { provider: "stripe"; ref: string; redirectUrl: string }
  | { provider: "razorpay"; ref: string; keyId: string; amount: number; currency: string };

interface StartInput {
  orderId: string;
  accessToken: string;
  email: string;
  quote: Quote;
}

/** Opens a payment with the provider. Returns null when the provider has no keys. */
export async function startPayment(provider: Provider, input: StartInput): Promise<PaymentStart | null> {
  const { orderId, accessToken, email, quote } = input;

  if (provider === "stripe") {
    const client = stripe();
    if (!client) return null;
    const line = (name: string, rupees: number, quantity: number, description?: string) => ({
      quantity,
      price_data: {
        currency: site.currency.toLowerCase(),
        unit_amount: rupees * 100,
        product_data: { name, ...(description ? { description } : {}) },
      },
    });
    const session = await client.checkout.sessions.create({
      mode: "payment",
      customer_email: email,
      client_reference_id: orderId,
      metadata: { orderId },
      line_items: [
        ...quote.lines.map((l) => line(l.name, l.unitPrice, l.qty, `${l.colour}, ${l.size}`)),
        ...(quote.delivery ? [line("Express delivery", quote.delivery, 1)] : []),
      ],
      success_url: `${site.url}/order/${orderId}?t=${accessToken}`,
      cancel_url: `${site.url}/checkout?cancelled=1`,
    });
    if (!session.url) throw new Error("Stripe did not return a checkout URL");
    return { provider, ref: session.id, redirectUrl: session.url };
  }

  const keys = razorpayKeys();
  if (!keys) return null;
  const client = new Razorpay({ key_id: keys.keyId, key_secret: keys.keySecret });
  const order = await client.orders.create({
    amount: quote.total * 100,
    currency: site.currency,
    receipt: orderId,
    notes: { orderId },
  });
  return { provider, ref: order.id, keyId: keys.keyId, amount: quote.total * 100, currency: site.currency };
}

export function hmacMatches(payload: string, signature: string, secret: string) {
  const expected = Buffer.from(createHmac("sha256", secret).update(payload).digest("hex"));
  const actual = Buffer.from(signature);
  return expected.length === actual.length && timingSafeEqual(expected, actual);
}

/** Razorpay signs `${order_id}|${payment_id}` with the key secret. */
export function verifyRazorpayPayment(orderRef: string, paymentId: string, signature: string) {
  const keys = razorpayKeys();
  return !!keys && hmacMatches(`${orderRef}|${paymentId}`, signature, keys.keySecret);
}
