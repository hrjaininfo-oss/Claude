"use client";
import { useState } from "react";
import type { FieldErrors } from "@/lib/validation";

export interface ApiFailure {
  error: string;
  code?: string;
  fields?: FieldErrors;
}

export async function postJson<T>(url: string, body: unknown): Promise<{ ok: true; data: T } | { ok: false; failure: ApiFailure }> {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json().catch(() => ({}));
    if (res.ok) return { ok: true, data: data as T };
    return { ok: false, failure: { error: "Something went wrong. Please try again.", ...data } };
  } catch {
    return { ok: false, failure: { error: "You appear to be offline. Check your connection and try again." } };
  }
}

/** Submit state, server field errors and a success flag for simple JSON forms. */
export function useJsonForm<T = unknown>(url: string, onDone?: (data: T) => void) {
  const [pending, setPending] = useState(false);
  const [done, setDone] = useState(false);
  const [failure, setFailure] = useState<ApiFailure | null>(null);

  const submit = async (body: unknown) => {
    setPending(true);
    setFailure(null);
    const result = await postJson<T>(url, body);
    setPending(false);
    if (result.ok) {
      setDone(true);
      onDone?.(result.data);
    } else setFailure(result.failure);
    return result;
  };
  return { submit, pending, done, failure, errors: failure?.fields ?? {} };
}
