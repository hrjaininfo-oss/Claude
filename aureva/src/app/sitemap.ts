import type { MetadataRoute } from "next";
import { collections, products } from "@/lib/products";
import { site } from "@/lib/site";

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = ["", "/new-arrivals", "/women", "/men", "/shop", "/collections", "/about", "/contact", "/shipping-returns", "/privacy", "/terms"];
  return [
    ...pages.map((path) => ({ url: `${site.url}${path}` })),
    ...collections.map((c) => ({ url: `${site.url}/collections/${c.slug}` })),
    ...products.map((p) => ({ url: `${site.url}/product/${p.slug}`, lastModified: p.addedOn })),
  ];
}
