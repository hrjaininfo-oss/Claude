import Link from "next/link";
import { Wordmark } from "@/components/brand/marks";
import { site } from "@/lib/site";
import { NewsletterForm } from "./NewsletterForm";

const groups = [
  { title: "Shop", links: [["Women", "/women"], ["Men", "/men"], ["New arrivals", "/new-arrivals"], ["Shop all", "/shop"]] },
  {
    title: "AUREVA",
    links: [["About us", "/about"], ["Contact", "/contact"], ["Shipping & returns", "/shipping-returns"], ["Privacy policy", "/privacy"], ["Terms & conditions", "/terms"]],
  },
] as const;

export function Footer() {
  return (
    <footer className="gutter relative overflow-hidden bg-ink pt-20 pb-8 text-ivory lg:pt-28">
      <div className="grid gap-14 sm:grid-cols-2 lg:grid-cols-[1.6fr_1fr_1fr_1fr]">
        <div className="max-w-sm sm:col-span-2 lg:col-span-1">
          <NewsletterForm />
        </div>
        {groups.map((g) => (
          <nav key={g.title} aria-label={g.title}>
            <h2 className="mb-4 text-ivory/60">{g.title}</h2>
            <ul className="space-y-1">
              {g.links.map(([label, href]) => (
                <li key={href}>
                  <Link href={href} className="draw-line inline-block py-1">
                    {label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        ))}
        <nav aria-label="Social">
          <h2 className="mb-4 text-ivory/60">Follow</h2>
          <ul className="space-y-1">
            {Object.entries(site.social).map(([label, href]) => (
              <li key={label}>
                <a href={href} target="_blank" rel="noreferrer" className="draw-line inline-block py-1">
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </nav>
      </div>
      <Wordmark className="mt-24 w-full text-ivory lg:mt-36" />
      <p className="mt-8 text-ivory/60">© {new Date().getFullYear()} {site.legalEntity}. All rights reserved.</p>
    </footer>
  );
}
