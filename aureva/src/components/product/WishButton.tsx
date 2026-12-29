"use client";
import { motion } from "framer-motion";
import { Heart } from "lucide-react";
import { cx } from "@/lib/format";
import { useShop, useShopReady } from "@/store/shop";
import { useUI } from "@/store/ui";

export function WishButton({ slug, name, className }: { slug: string; name: string; className?: string }) {
  const ready = useShopReady();
  const saved = useShop((s) => s.wishlist.includes(slug)) && ready;
  const toggle = useShop((s) => s.toggleWish);
  const notify = useUI((s) => s.notify);
  return (
    <button
      type="button"
      aria-pressed={saved}
      aria-label={saved ? `Remove ${name} from wishlist` : `Save ${name} to wishlist`}
      onClick={() => notify(toggle(slug) ? `${name} saved to your wishlist` : `${name} removed from your wishlist`)}
      className={cx("grid size-11 place-items-center", className)}
    >
      <motion.span key={String(saved)} initial={{ scale: 0.7 }} animate={{ scale: 1 }} transition={{ type: "spring", stiffness: 420, damping: 16 }}>
        <Heart strokeWidth={1.4} className={cx("size-5.5 transition-colors duration-300", saved && "fill-current")} aria-hidden="true" />
      </motion.span>
    </button>
  );
}
