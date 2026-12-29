"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useShop, useShopReady } from "@/store/shop";

/** Empties the bag once an order is genuinely paid, once per order. */
export function ClearBagWhenPaid({ orderId }: { orderId: string }) {
  const ready = useShopReady();
  useEffect(() => {
    const key = `aureva-cleared-${orderId}`;
    if (!ready || localStorage.getItem(key)) return;
    useShop.getState().clearBag();
    localStorage.setItem(key, "1");
  }, [ready, orderId]);
  return null;
}

/** While the provider confirms, re-read the order for up to a minute. */
export function RefreshWhilePending() {
  const router = useRouter();
  useEffect(() => {
    let left = 15;
    const id = setInterval(() => {
      router.refresh();
      if (--left <= 0) clearInterval(id);
    }, 4000);
    return () => clearInterval(id);
  }, [router]);
  return null;
}
