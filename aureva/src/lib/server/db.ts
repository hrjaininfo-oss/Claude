import "server-only";
import { createClient, type Client } from "@libsql/client";
import { mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { products, variantId } from "../products";

/**
 * libSQL: a local SQLite file in development, any libSQL/Turso URL in production.
 * Set DATABASE_URL (and DATABASE_AUTH_TOKEN) to point at a hosted database.
 */
const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL, created_at INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS stock (
    variant_id TEXT PRIMARY KEY, quantity INTEGER NOT NULL CHECK (quantity >= 0))`,
  `CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY, access_token TEXT NOT NULL, user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
    email TEXT NOT NULL, address TEXT NOT NULL, delivery_method TEXT NOT NULL,
    subtotal INTEGER NOT NULL, delivery INTEGER NOT NULL, total INTEGER NOT NULL, currency TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending_payment','paid','failed')),
    needs_review INTEGER NOT NULL DEFAULT 0,
    provider TEXT NOT NULL, provider_ref TEXT, payment_ref TEXT,
    created_at INTEGER NOT NULL, paid_at INTEGER)`,
  `CREATE INDEX IF NOT EXISTS orders_user ON orders(user_id)`,
  `CREATE UNIQUE INDEX IF NOT EXISTS orders_provider_ref ON orders(provider, provider_ref)`,
  `CREATE TABLE IF NOT EXISTS order_items (
    order_id TEXT NOT NULL REFERENCES orders(id) ON DELETE CASCADE, slug TEXT NOT NULL, sku TEXT NOT NULL,
    name TEXT NOT NULL, colour TEXT NOT NULL, size TEXT NOT NULL, qty INTEGER NOT NULL, unit_price INTEGER NOT NULL)`,
  `CREATE INDEX IF NOT EXISTS order_items_order ON order_items(order_id)`,
  `CREATE TABLE IF NOT EXISTS subscribers (email TEXT PRIMARY KEY, created_at INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS messages (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, topic TEXT NOT NULL,
    message TEXT NOT NULL, created_at INTEGER NOT NULL)`,
];

const INITIAL_STOCK = 12;

let ready: Promise<Client> | undefined;

async function init(): Promise<Client> {
  const url = process.env.DATABASE_URL ?? "file:./.data/aureva.db";
  if (url.startsWith("file:")) {
    mkdirSync(dirname(resolve(/* turbopackIgnore: true */ process.cwd(), url.slice(5))), { recursive: true });
  }
  const client = createClient({ url, authToken: process.env.DATABASE_AUTH_TOKEN });
  await client.batch(SCHEMA, "write");
  // Seed any variant that has no stock record yet. Existing quantities are never touched.
  await client.batch(
    products.flatMap((p) =>
      p.colours.flatMap((c) =>
        p.sizes.map((s) => ({
          sql: "INSERT INTO stock (variant_id, quantity) VALUES (?, ?) ON CONFLICT DO NOTHING",
          args: [variantId(p.slug, c.name, s), INITIAL_STOCK],
        })),
      ),
    ),
    "write",
  );
  return client;
}

export function db(): Promise<Client> {
  ready ??= init().catch((error) => {
    ready = undefined; // allow a later request to retry
    throw error;
  });
  return ready;
}
