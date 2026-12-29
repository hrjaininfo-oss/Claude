#!/usr/bin/env node
/**
 * Look after the store from the terminal.
 *   npm run store orders            paid orders, newest first (needs-review ones are marked)
 *   npm run store messages          contact form messages
 *   npm run store subscribers       newsletter addresses
 *   npm run store stock [slug]      quantities on hand
 *   npm run store stock:set <variant-id> <quantity>
 */
import { existsSync } from "node:fs";
import { createClient } from "@libsql/client";

if (existsSync(".env.local")) process.loadEnvFile(".env.local");
const db = createClient({ url: process.env.DATABASE_URL || "file:./.data/aureva.db", authToken: process.env.DATABASE_AUTH_TOKEN });
const [command, a, b] = process.argv.slice(2);
const show = async (sql, args = []) => {
  const { rows, columns } = await db.execute({ sql, args });
  if (!rows.length) return console.log("Nothing here yet.");
  console.table(rows.map((r) => Object.fromEntries(columns.map((c) => [c, r[c]]))));
};
const when = (column) => `datetime(${column} / 1000, 'unixepoch') AS utc`;

switch (command) {
  case "orders":
    await show(`SELECT o.id, ${when("paid_at")}, o.email, o.total, o.provider, o.payment_ref, CASE needs_review WHEN 1 THEN 'YES' ELSE '' END AS review,
      (SELECT group_concat(name || ' ' || colour || ' ' || size || ' x' || qty, '; ') FROM order_items WHERE order_id = o.id) AS items
      FROM orders o WHERE status = 'paid' OR needs_review = 1 ORDER BY created_at DESC LIMIT 100`);
    break;
  case "messages":
    await show(`SELECT ${when("created_at")}, name, email, topic, message FROM messages ORDER BY created_at DESC LIMIT 100`);
    break;
  case "subscribers":
    await show(`SELECT email, ${when("created_at")} FROM subscribers ORDER BY created_at DESC`);
    break;
  case "stock":
    await show("SELECT variant_id, quantity FROM stock WHERE variant_id LIKE ? ORDER BY variant_id", [`${a ?? ""}%`]);
    break;
  case "stock:set": {
    const quantity = Number(b);
    if (!a || !Number.isInteger(quantity) || quantity < 0) throw new Error("Usage: stock:set <variant-id> <whole number>");
    const { rowsAffected } = await db.execute({ sql: "UPDATE stock SET quantity = ? WHERE variant_id = ?", args: [quantity, a] });
    console.log(rowsAffected ? `${a} is now ${quantity}.` : `No variant called ${a}.`);
    break;
  }
  default:
    console.log("Commands: orders, messages, subscribers, stock [slug], stock:set <variant-id> <quantity>");
}
