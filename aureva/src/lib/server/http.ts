import "server-only";
import { NextResponse } from "next/server";
import type { z } from "zod";
import { fieldErrors } from "../validation";

export const fail = (status: number, error: string, extra: Record<string, unknown> = {}) =>
  NextResponse.json({ error, ...extra }, { status });

/** Rejects cross-origin and non-JSON writes; pairs with SameSite=Lax cookies. */
export function guardWrite(request: Request) {
  const origin = request.headers.get("origin");
  const host = request.headers.get("x-forwarded-host") ?? request.headers.get("host");
  if (origin) {
    let originHost = "";
    try {
      originHost = new URL(origin).host;
    } catch {}
    if (originHost !== host) return fail(403, "This request came from another site.");
  }
  if (!request.headers.get("content-type")?.includes("application/json")) {
    return fail(415, "Send this request as JSON.");
  }
  return null;
}

export async function readBody<T extends z.ZodType>(request: Request, schema: T) {
  const blocked = guardWrite(request);
  if (blocked) return { response: blocked } as const;
  let raw: unknown;
  try {
    raw = await request.json();
  } catch {
    return { response: fail(400, "The request could not be read.") } as const;
  }
  const parsed = schema.safeParse(raw);
  if (!parsed.success) {
    return {
      response: fail(422, "Check the highlighted fields.", { fields: fieldErrors(parsed.error) }),
    } as const;
  }
  return { data: parsed.data as z.infer<T> } as const;
}

/**
 * Per-instance sliding window. Enough to blunt casual abuse on a single server;
 * put a shared limiter (edge or Redis) in front when running several instances.
 */
const hits = new Map<string, number[]>();
export function rateLimit(request: Request, bucket: string, limit: number, windowMs = 60_000) {
  const ip = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() ?? "local";
  const key = `${bucket}:${ip}`;
  const now = Date.now();
  const recent = (hits.get(key) ?? []).filter((t) => now - t < windowMs);
  if (recent.length >= limit) return fail(429, "Too many attempts. Wait a minute and try again.");
  recent.push(now);
  hits.set(key, recent);
  if (hits.size > 5000) for (const [k, v] of hits) if (v.every((t) => now - t >= windowMs)) hits.delete(k);
  return null;
}

/** Turns unexpected failures into a clean 503 and logs the cause. */
export async function handled(label: string, run: () => Promise<Response>): Promise<Response> {
  try {
    return await run();
  } catch (error) {
    console.error(`[${label}]`, error);
    return fail(503, "This service is unavailable right now. Please try again shortly.");
  }
}
