import "server-only";
import { createHash, randomBytes, randomUUID, scrypt as scryptCb, timingSafeEqual } from "node:crypto";
import { promisify } from "node:util";
import { cookies } from "next/headers";
import { db } from "./db";

const scrypt = promisify(scryptCb) as (p: string, s: Buffer, n: number) => Promise<Buffer>;
const COOKIE = "aureva_session";
const SESSION_MS = 1000 * 60 * 60 * 24 * 30;

export interface SessionUser {
  id: string;
  name: string;
  email: string;
}

const hashToken = (token: string) => createHash("sha256").update(token).digest("hex");

async function hashPassword(password: string) {
  const salt = randomBytes(16);
  return `${salt.toString("hex")}:${(await scrypt(password, salt, 64)).toString("hex")}`;
}

async function checkPassword(password: string, stored: string) {
  const [salt, hash] = stored.split(":");
  const expected = Buffer.from(hash, "hex");
  const actual = await scrypt(password, Buffer.from(salt, "hex"), expected.length);
  return timingSafeEqual(actual, expected);
}
// Compared against when the email is unknown, so both paths take the same time
const DUMMY = `${"00".repeat(16)}:${"00".repeat(64)}`;

async function startSession(userId: string) {
  const token = randomBytes(32).toString("base64url");
  const expires = Date.now() + SESSION_MS;
  const client = await db();
  await client.batch(
    [
      { sql: "DELETE FROM sessions WHERE expires_at < ?", args: [Date.now()] },
      { sql: "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)", args: [hashToken(token), userId, expires] },
    ],
    "write",
  );
  (await cookies()).set(COOKIE, token, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production" && !process.env.NEXT_PUBLIC_SITE_URL?.startsWith("http://"),
    path: "/",
    expires: new Date(expires),
  });
}

export async function register(name: string, email: string, password: string): Promise<SessionUser | null> {
  const client = await db();
  const id = randomUUID();
  const result = await client.execute({
    sql: "INSERT INTO users (id, name, email, password_hash, created_at) VALUES (?, ?, ?, ?, ?) ON CONFLICT(email) DO NOTHING",
    args: [id, name, email, await hashPassword(password), Date.now()],
  });
  if (!result.rowsAffected) return null;
  await startSession(id);
  return { id, name, email };
}

export async function login(email: string, password: string): Promise<SessionUser | null> {
  const client = await db();
  const { rows } = await client.execute({ sql: "SELECT id, name, email, password_hash FROM users WHERE email = ?", args: [email] });
  const row = rows[0];
  const ok = await checkPassword(password, row ? String(row.password_hash) : DUMMY);
  if (!row || !ok) return null;
  await startSession(String(row.id));
  return { id: String(row.id), name: String(row.name), email: String(row.email) };
}

export async function logout() {
  const jar = await cookies();
  const token = jar.get(COOKIE)?.value;
  if (token) await (await db()).execute({ sql: "DELETE FROM sessions WHERE token_hash = ?", args: [hashToken(token)] });
  jar.delete(COOKIE);
}

export async function currentUser(): Promise<SessionUser | null> {
  const token = (await cookies()).get(COOKIE)?.value;
  if (!token) return null;
  const { rows } = await (await db()).execute({
    sql: "SELECT u.id, u.name, u.email FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash = ? AND s.expires_at > ?",
    args: [hashToken(token), Date.now()],
  });
  const row = rows[0];
  return row ? { id: String(row.id), name: String(row.name), email: String(row.email) } : null;
}
