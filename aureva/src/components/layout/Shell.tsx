"use client";
import { MotionConfig } from "framer-motion";
import dynamic from "next/dynamic";
import { useEffect, type ReactNode } from "react";
import { BagSheet } from "@/components/cart/BagSheet";
import { Cursor } from "@/components/motion/Cursor";
import { ScrollProgress } from "@/components/motion/ScrollProgress";
import { SmoothScroll } from "@/components/motion/SmoothScroll";
import { Toast } from "@/components/ui/Toast";
import { useShop } from "@/store/shop";
import { Header } from "./Header";
import { MenuSheet } from "./MenuSheet";

const SearchSheet = dynamic(() => import("./SearchSheet").then((m) => m.SearchSheet), { ssr: false });
const SizeGuideSheet = dynamic(() => import("@/components/product/SizeGuideSheet").then((m) => m.SizeGuideSheet), { ssr: false });

/** Everything that persists across pages. */
export function Shell({ children }: { children: ReactNode }) {
  useEffect(() => {
    void useShop.persist.rehydrate();
    // Keep the bag in step between tabs
    const sync = (e: StorageEvent) => e.key === "aureva-shop" && void useShop.persist.rehydrate();
    window.addEventListener("storage", sync);
    return () => window.removeEventListener("storage", sync);
  }, []);

  return (
    <MotionConfig reducedMotion="user">
      <SmoothScroll />
      <Header />
      {children}
      <ScrollProgress />
      <Cursor />
      <MenuSheet />
      <SearchSheet />
      <BagSheet />
      <SizeGuideSheet />
      <Toast />
    </MotionConfig>
  );
}
