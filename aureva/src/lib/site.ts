// Read on the server only. Vercel supplies its own production domain, so a first deploy needs no setup.
const vercel = process.env.VERCEL_PROJECT_PRODUCTION_URL;
const origin = process.env.NEXT_PUBLIC_SITE_URL || (vercel ? `https://${vercel}` : "http://localhost:3000");

/**
 * Single source of truth for brand and business details.
 * Everything marked PLACEHOLDER must be replaced before launch.
 */
export const site = {
  name: "AUREVA",
  tagline: "Wear your own elegance.",
  description:
    "AUREVA is a contemporary fashion house. Sculptural tailoring, fluid silk and quiet knitwear, designed to outlast the season.",
  url: origin.replace(/\/$/, ""),
  locale: "en_IN",
  currency: "INR",
  // PLACEHOLDER: brand inbox
  email: "care@aureva.example",
  // PLACEHOLDER: registered legal entity for Terms and Privacy
  legalEntity: "AUREVA",
  // PLACEHOLDER: point these at the brand's own profiles
  social: {
    Instagram: "https://www.instagram.com/",
    Pinterest: "https://www.pinterest.com/",
    Facebook: "https://www.facebook.com/",
  },
} as const;

export const navLinks = [
  { label: "Home", href: "/" },
  { label: "New Arrivals", href: "/new-arrivals" },
  { label: "Women", href: "/women" },
  { label: "Men", href: "/men" },
  { label: "Collection", href: "/collections" },
  { label: "About", href: "/about" },
] as const;

/** PLACEHOLDER: confirm courier rates and timelines. Amounts in whole rupees. */
export const deliveryMethods = [
  { id: "standard", label: "Standard", detail: "3 to 5 working days", price: 0 },
  { id: "express", label: "Express", detail: "1 to 2 working days in metro cities", price: 950 },
] as const;

export type DeliveryId = (typeof deliveryMethods)[number]["id"];

/** PLACEHOLDER: confirm the returns window. */
export const RETURN_WINDOW_DAYS = 14;
