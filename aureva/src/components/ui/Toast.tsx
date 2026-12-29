"use client";
import { AnimatePresence, motion } from "framer-motion";
import { useEffect } from "react";
import { useUI } from "@/store/ui";

export function Toast() {
  const toast = useUI((s) => s.toast);
  const clear = useUI((s) => s.clearToast);
  useEffect(() => {
    if (!toast) return;
    const id = setTimeout(clear, 3200);
    return () => clearTimeout(id);
  }, [toast, clear]);

  return (
    <div role="status" aria-live="polite" className="pointer-events-none fixed inset-x-0 bottom-6 z-[170] flex justify-center px-4">
      <AnimatePresence mode="wait">
        {toast && (
          <motion.p
            key={toast.id}
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 12 }}
            transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
            className="bg-ink px-6 py-4 text-[0.9375rem] text-ivory"
          >
            {toast.message}
          </motion.p>
        )}
      </AnimatePresence>
    </div>
  );
}
