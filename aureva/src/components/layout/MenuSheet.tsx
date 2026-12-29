"use client";
import { motion } from "framer-motion";
import { X } from "lucide-react";
import Link from "next/link";
import { Wordmark } from "@/components/brand/marks";
import { Sheet } from "@/components/ui/Sheet";
import { navLinks } from "@/lib/site";
import { useUI } from "@/store/ui";

const secondary = [
  { label: "Shop all", href: "/shop" },
  { label: "Account", href: "/account" },
  { label: "Wishlist", href: "/wishlist" },
  { label: "Contact", href: "/contact" },
];

export function MenuSheet() {
  const open = useUI((s) => s.panel === "menu");
  const close = useUI((s) => s.close);
  return (
    <Sheet open={open} label="Menu" side="left" tone="ink" className="sm:max-w-md">
      <div className="flex h-20 shrink-0 items-center justify-between px-6">
        <Wordmark className="h-4 w-auto" />
        <button type="button" onClick={close} aria-label="Close menu" className="-mr-2 grid size-11 place-items-center">
          <X strokeWidth={1.4} className="size-6" />
        </button>
      </div>
      <nav aria-label="Mobile" className="flex flex-1 flex-col justify-between overflow-y-auto px-6 pt-4 pb-10">
        <ul>
          {navLinks.map((l, i) => (
            <li key={l.href} className="overflow-hidden">
              <motion.div initial={{ y: "110%" }} animate={{ y: 0 }} transition={{ duration: 0.8, delay: 0.25 + i * 0.055, ease: [0.22, 1, 0.36, 1] }}>
                <Link href={l.href} onClick={close} className="font-display block py-2 text-[2.6rem] leading-tight tracking-[-0.01em]">
                  {l.label}
                </Link>
              </motion.div>
            </li>
          ))}
        </ul>
        <motion.ul initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.7, duration: 0.6 }} className="mt-10 grid grid-cols-2 gap-y-1 border-t border-ivory/20 pt-6">
          {secondary.map((l) => (
            <li key={l.href}>
              <Link href={l.href} onClick={close} className="block py-2.5 text-ivory/80">
                {l.label}
              </Link>
            </li>
          ))}
        </motion.ul>
      </nav>
    </Sheet>
  );
}
