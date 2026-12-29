import type { Metadata, Viewport } from "next";
import { Hanken_Grotesk, Italiana } from "next/font/google";
import { Intro } from "@/components/brand/Intro";
import { Footer } from "@/components/layout/Footer";
import { Shell } from "@/components/layout/Shell";
import { PageTransition } from "@/components/motion/PageTransition";
import { site } from "@/lib/site";
import "./globals.css";

const italiana = Italiana({ weight: "400", subsets: ["latin"], variable: "--font-italiana", display: "swap" });
const hanken = Hanken_Grotesk({ subsets: ["latin", "latin-ext"], variable: "--font-hanken", display: "swap" });

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title: { default: "AUREVA | Contemporary Luxury Fashion", template: "%s | AUREVA" },
  description: site.description,
  openGraph: { type: "website", siteName: site.name, locale: site.locale, title: "AUREVA", description: site.description },
  twitter: { card: "summary_large_image" },
  alternates: { canonical: "./" },
};

export const viewport: Viewport = { themeColor: "#111111", colorScheme: "light" };

/**
 * Runs before first paint. Plays the intro once per session, and only hides
 * scroll-revealed elements when scripting and motion are both available.
 */
const boot = `(function(){var d=document.documentElement.dataset;try{
if(matchMedia('(prefers-reduced-motion: reduce)').matches){d.intro='off';return}
d.motion='on';d.intro=sessionStorage.getItem('aureva-intro')?'off':'on';sessionStorage.setItem('aureva-intro','1')
}catch(e){d.intro='off'}})()`;

const organisation = {
  "@context": "https://schema.org",
  "@type": "Organization",
  name: site.name,
  url: site.url,
  logo: `${site.url}/icon.svg`,
  description: site.description,
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-IN" className={`${italiana.variable} ${hanken.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: boot }} />
      </head>
      <body>
        <a href="#main" className="sr-only z-[210] bg-ink px-5 py-3 text-ivory focus:not-sr-only focus:fixed focus:top-3 focus:left-3">
          Skip to content
        </a>
        <Intro />
        <Shell>
          <main id="main">
            <PageTransition>{children}</PageTransition>
          </main>
          <Footer />
        </Shell>
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(organisation) }} />
      </body>
    </html>
  );
}
