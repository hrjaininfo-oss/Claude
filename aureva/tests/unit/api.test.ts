import { createHmac } from "node:crypto";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import Stripe from "stripe";
import { afterEach, beforeAll, beforeEach, expect, test, vi } from "vitest";

/**
 * Real handlers and a real (temporary) database. Only the two provider network
 * calls and Next's cookie jar are stubbed.
 */
const jar = new Map<string, string>();
vi.mock("next/headers", () => ({
  cookies: async () => ({
    get: (name: string) => (jar.has(name) ? { name, value: jar.get(name)! } : undefined),
    set: (name: string, value: string) => void jar.set(name, value),
    delete: (name: string) => void jar.delete(name),
  }),
}));

const gateway = vi.hoisted(() => ({ created: [] as { amount: number; currency: string }[], payment: {} as Record<string, unknown> }));
vi.mock("razorpay", () => ({
  default: class {
    orders = {
      create: async (o: { amount: number; currency: string }) => {
        gateway.created.push(o);
        return { id: `order_${gateway.created.length}` };
      },
    };
    payments = { fetch: async () => gateway.payment };
  },
}));

const RZP_SECRET = "test-key-secret";
const RZP_HOOK = "test-hook-secret";
const STRIPE_HOOK = "whsec_test";
const sign = (body: string, secret: string) => createHmac("sha256", secret).update(body).digest("hex");

const post = (path: string, body: unknown, headers: Record<string, string> = {}) =>
  new Request(`http://localhost:3000${path}`, {
    method: "POST",
    headers: { "content-type": "application/json", host: "localhost:3000", origin: "http://localhost:3000", "x-forwarded-for": Math.random().toString(), ...headers },
    body: typeof body === "string" ? body : JSON.stringify(body),
  });

const address = { email: "test@example.com", phone: "9876543210", fullName: "Test Person", line1: "1 Test Road", line2: "", city: "Jaipur", state: "Rajasthan", pin: "302001" };
const order = (over = {}) => ({ lines: [{ slug: "aurelian-wool-coat", colour: "Ivory", size: "M", qty: 2 }], address, delivery: "express", provider: "razorpay", ...over });

let checkout: typeof import("@/app/api/checkout/route");
let verify: typeof import("@/app/api/checkout/razorpay-verify/route");
let rzpHook: typeof import("@/app/api/webhooks/razorpay/route");
let stripeHook: typeof import("@/app/api/webhooks/stripe/route");
let orders: typeof import("@/lib/server/orders");
let database: typeof import("@/lib/server/db");

beforeAll(async () => {
  process.env.DATABASE_URL = `file:${join(mkdtempSync(join(tmpdir(), "aureva-")), "test.db")}`;
  checkout = await import("@/app/api/checkout/route");
  verify = await import("@/app/api/checkout/razorpay-verify/route");
  rzpHook = await import("@/app/api/webhooks/razorpay/route");
  stripeHook = await import("@/app/api/webhooks/stripe/route");
  orders = await import("@/lib/server/orders");
  database = await import("@/lib/server/db");
});
beforeEach(() => {
  vi.stubEnv("RAZORPAY_KEY_ID", "rzp_test_x");
  vi.stubEnv("RAZORPAY_KEY_SECRET", RZP_SECRET);
  vi.stubEnv("RAZORPAY_WEBHOOK_SECRET", RZP_HOOK);
  vi.stubEnv("STRIPE_SECRET_KEY", "sk_test_x");
  vi.stubEnv("STRIPE_WEBHOOK_SECRET", STRIPE_HOOK);
  vi.spyOn(console, "error").mockImplementation(() => {});
});
afterEach(() => vi.unstubAllEnvs());

const stockOf = async (id: string) => Number((await (await database.db()).execute({ sql: "SELECT quantity q FROM stock WHERE variant_id = ?", args: [id] })).rows[0].q);
const setStock = async (id: string, q: number) => (await database.db()).execute({ sql: "UPDATE stock SET quantity = ? WHERE variant_id = ?", args: [q, id] });
const coatId = async () => (await import("@/lib/products")).variantId("aurelian-wool-coat", "Ivory", "M");

async function place() {
  const res = await checkout.POST(post("/api/checkout", order()));
  expect(res.status).toBe(200);
  return (await res.json()) as { orderId: string; accessToken: string; payment: { ref: string; amount: number } };
}
const captured = (ref: string, amount: number) =>
  JSON.stringify({ event: "payment.captured", payload: { payment: { entity: { id: "pay_1", order_id: ref, amount, currency: "INR" } } } });

test("without keys, checkout refuses and records nothing", async () => {
  vi.unstubAllEnvs();
  const res = await checkout.POST(post("/api/checkout", order()));
  expect(res.status).toBe(503);
  expect((await res.json()).code).toBe("payments_not_configured");
  expect((await (await checkout.GET()).json()).providers).toEqual([]);
  expect((await (await database.db()).execute("SELECT COUNT(*) n FROM orders")).rows[0].n).toBe(0);
});

test("bad input, cross-site posts and oversold lines are refused", async () => {
  expect((await checkout.POST(post("/api/checkout", order({ address: { ...address, pin: "12" } })))).status).toBe(422);
  expect((await checkout.POST(post("/api/checkout", order({ lines: [] })))).status).toBe(422);
  expect((await checkout.POST(post("/api/checkout", order(), { origin: "https://evil.example" }))).status).toBe(403);
  const id = await coatId();
  await setStock(id, 1);
  const res = await checkout.POST(post("/api/checkout", order()));
  expect(res.status).toBe(409);
  expect((await res.json()).error).toContain("1 left");
  // Splitting one variant over two lines must not get round the check
  const one = { slug: "aurelian-wool-coat", colour: "Ivory", size: "M", qty: 1 };
  expect((await checkout.POST(post("/api/checkout", order({ lines: [one, one] })))).status).toBe(409);
  await setStock(id, 12);
});

test("a new order is pending until a signed event arrives, then paid exactly once", async () => {
  const id = await coatId();
  const before = await stockOf(id);
  const { orderId, accessToken, payment } = await place();
  expect(payment.amount).toBe((64900 * 2 + 950) * 100);
  expect(gateway.created.at(-1)).toMatchObject({ amount: payment.amount, currency: "INR" });
  expect((await orders.getOrder(orderId, accessToken))!.status).toBe("pending_payment");
  expect(await orders.getOrder(orderId, "wrong-token")).toBeNull();

  const body = captured(payment.ref, payment.amount);
  const forged = await rzpHook.POST(post("/api/webhooks/razorpay", body, { "x-razorpay-signature": sign(body, "guess") }));
  expect(forged.status).toBe(400);
  expect((await orders.getOrder(orderId, accessToken))!.status).toBe("pending_payment");

  for (let i = 0; i < 2; i++) {
    const ok = await rzpHook.POST(post("/api/webhooks/razorpay", body, { "x-razorpay-signature": sign(body, RZP_HOOK) }));
    expect(ok.status).toBe(200);
  }
  expect((await orders.getOrder(orderId, accessToken))!.status).toBe("paid");
  expect(await stockOf(id)).toBe(before - 2);
});

test("a captured amount that differs from the order is never marked paid", async () => {
  const { orderId, accessToken, payment } = await place();
  const body = captured(payment.ref, 100);
  await rzpHook.POST(post("/api/webhooks/razorpay", body, { "x-razorpay-signature": sign(body, RZP_HOOK) }));
  expect((await orders.getOrder(orderId, accessToken))!.status).toBe("pending_payment");
  const { rows } = await (await database.db()).execute({ sql: "SELECT needs_review r FROM orders WHERE id = ?", args: [orderId] });
  expect(rows[0].r).toBe(1);
});

test("browser verification needs a valid signature and a captured payment", async () => {
  const { orderId, accessToken, payment } = await place();
  const result = { razorpay_order_id: payment.ref, razorpay_payment_id: "pay_9", razorpay_signature: sign(`${payment.ref}|pay_9`, RZP_SECRET) };
  const send = (b: unknown) => verify.POST(post("/api/checkout/razorpay-verify", b));

  expect((await send({ ...result, razorpay_signature: "0".repeat(64) })).status).toBe(400);
  gateway.payment = { id: "pay_9", order_id: payment.ref, status: "authorized", amount: payment.amount, currency: "INR" };
  expect((await (await send(result)).json()).status).toBe("processing");
  expect((await orders.getOrder(orderId, accessToken))!.status).toBe("pending_payment");
  gateway.payment.status = "captured";
  expect((await (await send(result)).json()).status).toBe("paid");
  expect((await orders.getOrder(orderId, accessToken))!.status).toBe("paid");
});

test("stripe events: signature required, unpaid sessions wait, paid settles, expiry cannot undo it", async () => {
  const { quote } = await import("@/lib/pricing");
  const q = quote([{ slug: "arc-leather-tote", colour: "Black", size: "One Size", qty: 1 }], "standard");
  await orders.createOrder({ id: "AUR-S1", accessToken: "tok", userId: null, address: address as never, delivery: "standard", quote: q, provider: "stripe", providerRef: "cs_1" });
  const status = async () => (await orders.getOrder("AUR-S1", "tok"))!.status;
  const client = new Stripe("sk_test_x");
  const send = async (type: string, object: object, secret = STRIPE_HOOK) => {
    const payload = JSON.stringify({ id: "evt_1", object: "event", type, data: { object } });
    const header = await client.webhooks.generateTestHeaderStringAsync({ payload, secret });
    return stripeHook.POST(post("/api/webhooks/stripe", payload, { "stripe-signature": header }));
  };
  const session = { id: "cs_1", payment_status: "paid", payment_intent: "pi_1", amount_total: q.total * 100, currency: "inr" };

  expect((await send("checkout.session.completed", session, "whsec_wrong")).status).toBe(400);
  await send("checkout.session.completed", { ...session, payment_status: "unpaid" });
  expect(await status()).toBe("pending_payment");
  await send("checkout.session.completed", session);
  expect(await status()).toBe("paid");
  await send("checkout.session.expired", { id: "cs_1" });
  expect(await status()).toBe("paid");
});

test("accounts: register, reject duplicates and wrong passwords, sign in and out", async () => {
  const register = (await import("@/app/api/auth/register/route")).POST;
  const login = (await import("@/app/api/auth/login/route")).POST;
  const logout = (await import("@/app/api/auth/logout/route")).POST;
  const account = (await import("@/app/api/account/route")).GET;
  const who = async () => (await (await account()).json()).user;
  const creds = { name: "Test Person", email: "Test@Example.com", password: "a long password" };

  expect((await register(post("/api/auth/register", { ...creds, password: "short" }))).status).toBe(422);
  expect((await register(post("/api/auth/register", creds))).ok).toBe(true);
  expect(await who()).toMatchObject({ email: "test@example.com" });
  expect((await register(post("/api/auth/register", creds))).ok).toBe(false);
  await logout(post("/api/auth/logout", {}));
  expect(await who()).toBeNull();
  expect((await login(post("/api/auth/login", { ...creds, password: "not the password" }))).status).toBe(401);
  expect((await login(post("/api/auth/login", creds))).ok).toBe(true);

  const { rows } = await (await database.db()).execute("SELECT password_hash h FROM users");
  expect(String(rows[0].h)).not.toContain(creds.password);
});
