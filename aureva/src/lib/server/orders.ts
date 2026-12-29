import "server-only";
import { randomBytes } from "node:crypto";
import type { Row } from "@libsql/client";
import type { Quote } from "../pricing";
import { variantId } from "../products";
import { site, type DeliveryId } from "../site";
import type { Address } from "../validation";
import { db } from "./db";
import type { Provider } from "./payments";

export type OrderStatus = "pending_payment" | "paid" | "failed";

export interface OrderItem {
  slug: string;
  name: string;
  colour: string;
  size: string;
  qty: number;
  unitPrice: number;
}
export interface Order {
  id: string;
  status: OrderStatus;
  email: string;
  address: Address;
  deliveryMethod: DeliveryId;
  subtotal: number;
  delivery: number;
  total: number;
  createdAt: number;
  items: OrderItem[];
}

export const newOrderIds = () => ({
  id: `AUR-${randomBytes(5).toString("hex").toUpperCase()}`,
  accessToken: randomBytes(24).toString("base64url"),
});

/** Names of the lines that cannot be fulfilled from current stock. */
export async function unavailableLines(quote: Quote) {
  const client = await db();
  const out: { name: string; colour: string; size: string; left: number }[] = [];
  // Add up repeated lines first, so a split bag cannot ask for more than there is
  const wanted = new Map<string, (typeof quote.lines)[number]>();
  for (const l of quote.lines) {
    const id = variantId(l.slug, l.colour, l.size);
    wanted.set(id, { ...l, qty: l.qty + (wanted.get(id)?.qty ?? 0) });
  }
  for (const [id, l] of wanted) {
    const { rows } = await client.execute({ sql: "SELECT quantity FROM stock WHERE variant_id = ?", args: [id] });
    const left = Number(rows[0]?.quantity ?? 0);
    if (left < l.qty) out.push({ name: l.name, colour: l.colour, size: l.size, left });
  }
  return out;
}

export async function createOrder(input: {
  id: string;
  accessToken: string;
  userId: string | null;
  address: Address;
  delivery: DeliveryId;
  quote: Quote;
  provider: Provider;
  providerRef: string;
}) {
  const { quote } = input;
  await (await db()).batch(
    [
      {
        sql: `INSERT INTO orders (id, access_token, user_id, email, address, delivery_method, subtotal, delivery, total,
              currency, status, provider, provider_ref, created_at)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending_payment', ?, ?, ?)`,
        args: [
          input.id, input.accessToken, input.userId, input.address.email, JSON.stringify(input.address), input.delivery,
          quote.subtotal, quote.delivery, quote.total, site.currency, input.provider, input.providerRef, Date.now(),
        ],
      },
      ...quote.lines.map((l) => ({
        sql: "INSERT INTO order_items (order_id, slug, sku, name, colour, size, qty, unit_price) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        args: [input.id, l.slug, l.sku, l.name, l.colour, l.size, l.qty, l.unitPrice],
      })),
    ],
    "write",
  );
}

/**
 * Marks an order paid and takes its stock, once, however many times the provider tells us.
 * The money has already moved, so a stock shortfall flags the order for review instead of failing.
 */
export async function markPaid(provider: Provider, providerRef: string, paymentRef: string, amountPaise: number, currency: string) {
  const tx = await (await db()).transaction("write");
  try {
    const { rows } = await tx.execute({
      sql: "SELECT id, status, total, currency FROM orders WHERE provider = ? AND provider_ref = ?",
      args: [provider, providerRef],
    });
    const order = rows[0];
    if (!order) return "unknown" as const;
    if (order.status === "paid") return "already" as const;
    if (Number(order.total) * 100 !== amountPaise || String(order.currency).toUpperCase() !== currency.toUpperCase()) {
      await tx.execute({ sql: "UPDATE orders SET needs_review = 1 WHERE id = ?", args: [order.id] });
      await tx.commit();
      return "mismatch" as const;
    }
    const items = await tx.execute({ sql: "SELECT slug, colour, size, qty FROM order_items WHERE order_id = ?", args: [order.id] });
    let short = false;
    for (const item of items.rows) {
      const taken = await tx.execute({
        sql: "UPDATE stock SET quantity = quantity - ? WHERE variant_id = ? AND quantity >= ?",
        args: [item.qty, variantId(String(item.slug), String(item.colour), String(item.size)), item.qty],
      });
      if (!taken.rowsAffected) short = true;
    }
    await tx.execute({
      sql: "UPDATE orders SET status = 'paid', payment_ref = ?, paid_at = ?, needs_review = ? WHERE id = ?",
      args: [paymentRef, Date.now(), short ? 1 : 0, order.id],
    });
    await tx.commit();
    return "paid" as const;
  } finally {
    tx.close();
  }
}

export async function markFailed(provider: Provider, providerRef: string) {
  await (await db()).execute({
    sql: "UPDATE orders SET status = 'failed' WHERE provider = ? AND provider_ref = ? AND status = 'pending_payment'",
    args: [provider, providerRef],
  });
}

async function hydrate(row: Row): Promise<Order> {
  const { rows } = await (await db()).execute({
    sql: "SELECT slug, name, colour, size, qty, unit_price FROM order_items WHERE order_id = ?",
    args: [row.id],
  });
  return {
    id: String(row.id),
    status: row.status as OrderStatus,
    email: String(row.email),
    address: JSON.parse(String(row.address)) as Address,
    deliveryMethod: row.delivery_method as DeliveryId,
    subtotal: Number(row.subtotal),
    delivery: Number(row.delivery),
    total: Number(row.total),
    createdAt: Number(row.created_at),
    items: rows.map((r) => ({
      slug: String(r.slug),
      name: String(r.name),
      colour: String(r.colour),
      size: String(r.size),
      qty: Number(r.qty),
      unitPrice: Number(r.unit_price),
    })),
  };
}

export async function getOrder(id: string, accessToken: string) {
  const { rows } = await (await db()).execute({
    sql: "SELECT * FROM orders WHERE id = ? AND access_token = ?",
    args: [id, accessToken],
  });
  return rows[0] ? hydrate(rows[0]) : null;
}

/** Orders that reached payment. Abandoned attempts are not shown to customers. */
export async function ordersForUser(userId: string) {
  const { rows } = await (await db()).execute({
    sql: "SELECT * FROM orders WHERE user_id = ? AND status = 'paid' ORDER BY created_at DESC LIMIT 50",
    args: [userId],
  });
  return Promise.all(rows.map(hydrate));
}
