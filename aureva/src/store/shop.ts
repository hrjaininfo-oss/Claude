import { useSyncExternalStore } from "react";
import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";
import { MAX_QTY, type BagLine } from "@/lib/pricing";
import { getProduct, isValidVariant, variantId } from "@/lib/products";

interface ShopState {
  bag: BagLine[];
  wishlist: string[];
  add: (line: BagLine) => void;
  setQty: (id: string, qty: number) => void;
  remove: (id: string) => void;
  clearBag: () => void;
  toggleWish: (slug: string) => boolean;
}

export const lineId = (l: BagLine) => variantId(l.slug, l.colour, l.size);

export const useShop = create<ShopState>()(
  persist(
    (set, get) => ({
      bag: [],
      wishlist: [],
      add: (line) =>
        set((s) => {
          const id = lineId(line);
          const found = s.bag.find((l) => lineId(l) === id);
          return {
            bag: found
              ? s.bag.map((l) => (lineId(l) === id ? { ...l, qty: Math.min(MAX_QTY, l.qty + line.qty) } : l))
              : [...s.bag, line],
          };
        }),
      setQty: (id, qty) =>
        set((s) => ({ bag: s.bag.map((l) => (lineId(l) === id ? { ...l, qty: Math.max(1, Math.min(MAX_QTY, qty)) } : l)) })),
      remove: (id) => set((s) => ({ bag: s.bag.filter((l) => lineId(l) !== id) })),
      clearBag: () => set({ bag: [] }),
      toggleWish: (slug) => {
        const adding = !get().wishlist.includes(slug);
        set((s) => ({ wishlist: adding ? [...s.wishlist, slug] : s.wishlist.filter((w) => w !== slug) }));
        return adding;
      },
    }),
    {
      name: "aureva-shop",
      version: 1,
      storage: createJSONStorage(() => localStorage),
      partialize: ({ bag, wishlist }) => ({ bag, wishlist }),
      skipHydration: true,
      // Drop anything the catalogue no longer sells
      merge: (saved, current) => {
        const s = (saved ?? {}) as Partial<ShopState>;
        return {
          ...current,
          bag: (s.bag ?? []).filter((l) => isValidVariant(l.slug, l.colour, l.size) && l.qty >= 1),
          wishlist: (s.wishlist ?? []).filter((slug) => getProduct(slug)),
        };
      },
    },
  ),
);

/** True once the saved bag and wishlist have been read, so server and client markup agree. */
export const useShopReady = () =>
  useSyncExternalStore(
    (cb) => useShop.persist.onFinishHydration(cb),
    () => useShop.persist.hasHydrated(),
    () => false,
  );

export const useBagCount = () => useShop((s) => s.bag.reduce((n, l) => n + l.qty, 0));
