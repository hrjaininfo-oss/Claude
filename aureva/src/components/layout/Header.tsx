"use client";
import { Heart, Menu, Search, ShoppingBag, User, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { Wordmark } from "@/components/brand/marks";
import { cx } from "@/lib/format";
import { getCollection } from "@/lib/products";
import { navLinks } from "@/lib/site";
import { useBagCount, useShop, useShopReady } from "@/store/shop";
import { useUI } from "@/store/ui";

/** Pages that open on a full-bleed photograph let the bar float over it. */
function overlayTone(pathname: string): "light" | "dark" | null {
  if (pathname === "/" || pathname === "/about") return "light";
  const slug = pathname.match(/^\/collections\/([^/]+)$/)?.[1];
  return (slug && getCollection(slug)?.tone) || null;
}

const iconClass = "relative grid size-11 place-items-center transition-opacity duration-300 hover:opacity-60";

function Count({ n }: { n: number }) {
  if (!n) return null;
  return (
    <span className="absolute top-1 right-0.5 grid h-4.5 min-w-4.5 place-items-center rounded-full bg-gold px-1 text-[0.6875rem] leading-none font-semibold text-ink tabular-nums">
      {n}
    </span>
  );
}

const Icon = ({ as: As }: { as: LucideIcon }) => <As strokeWidth={1.4} className="size-5.5" aria-hidden="true" />;

export function Header() {
  const pathname = usePathname();
  const [scrolled, setScrolled] = useState(false);
  const open = useUI((s) => s.open);
  const ready = useShopReady();
  const bagCount = useBagCount();
  const wishCount = useShop((s) => s.wishlist.length);
  const tone = overlayTone(pathname);
  const floating = !!tone && !scrolled;

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 48);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [pathname]);

  return (
    <header
      className={cx(
        "vt-header fixed inset-x-0 top-0 z-[100] transition-[background-color,color,box-shadow] duration-600 ease-lux",
        floating ? cx("bg-transparent", tone === "light" ? "text-ivory" : "text-ink") : "bg-ivory text-ink shadow-[0_1px_0_rgb(17_17_17/0.1)]",
      )}
    >
      <div
        className={cx(
          "gutter grid grid-cols-[1fr_auto_1fr] items-center transition-[height] duration-600 ease-lux lg:grid-cols-[1fr_auto_1fr]",
          floating ? "h-20 lg:h-24" : "h-(--nav-h)",
        )}
      >
        <div className="flex items-center lg:hidden">
          <button type="button" onClick={() => open("menu")} aria-label="Open menu" className={cx(iconClass, "-ml-2.5")}>
            <Icon as={Menu} />
          </button>
        </div>

        <Link href="/" aria-label="AUREVA, home" className="justify-self-center lg:justify-self-start">
          <Wordmark className="h-4 w-auto sm:h-4.5 lg:h-5" />
        </Link>

        <nav aria-label="Main" className="hidden lg:block">
          <ul className="flex items-center gap-7 xl:gap-10">
            {navLinks.map((l) => {
              const current = l.href === "/" ? pathname === "/" : pathname.startsWith(l.href);
              return (
                <li key={l.href}>
                  <Link href={l.href} aria-current={current ? "page" : undefined} className="nav-type draw-line whitespace-nowrap">
                    {l.label}
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>

        <div className="-mr-2.5 flex items-center justify-self-end">
          <button type="button" onClick={() => open("search")} aria-label="Search" className={iconClass}>
            <Icon as={Search} />
          </button>
          <Link href="/account" aria-label="Account" className={cx(iconClass, "max-lg:hidden")}>
            <Icon as={User} />
          </Link>
          <Link href="/wishlist" aria-label={`Wishlist, ${ready ? wishCount : 0} items`} className={cx(iconClass, "max-lg:hidden")}>
            <Icon as={Heart} />
            {ready && <Count n={wishCount} />}
          </Link>
          <button type="button" onClick={() => open("bag")} aria-label={`Shopping bag, ${ready ? bagCount : 0} items`} className={iconClass}>
            <Icon as={ShoppingBag} />
            {ready && <Count n={bagCount} />}
          </button>
        </div>
      </div>
    </header>
  );
}
