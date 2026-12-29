import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { SplitReveal } from "@/components/motion/SplitReveal";
import { BuyPanel } from "@/components/product/BuyPanel";
import { Gallery } from "@/components/product/Gallery";
import { ProductCard } from "@/components/product/ProductCard";
import { getProduct, productMedia, products, relatedProducts } from "@/lib/products";
import { site } from "@/lib/site";

export const dynamicParams = false;
export const generateStaticParams = () => products.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: PageProps<"/product/[slug]">): Promise<Metadata> {
  const p = getProduct((await params).slug);
  if (!p) return {};
  const { src, width, height } = productMedia(p.images[0].key);
  return {
    title: p.name,
    description: p.summary,
    openGraph: { title: `${p.name} | AUREVA`, description: p.summary, images: [{ url: src, width, height, alt: p.images[0].alt }] },
  };
}

const safeJson = (data: unknown) => JSON.stringify(data).replace(/</g, "\\u003c");

export default async function ProductPage({ params }: PageProps<"/product/[slug]">) {
  const p = getProduct((await params).slug);
  if (!p) notFound();

  const url = `${site.url}/product/${p.slug}`;
  const department = p.departments.length > 1 ? { label: "Shop all", href: "/shop" } : p.departments[0] === "women" ? { label: "Women", href: "/women" } : { label: "Men", href: "/men" };
  const jsonLd = [
    {
      "@context": "https://schema.org",
      "@type": "Product",
      name: p.name,
      description: p.description,
      sku: p.sku,
      url,
      category: p.category,
      image: [...new Set(p.images.map((i) => `${site.url}${productMedia(i.key).src}`))],
      brand: { "@type": "Brand", name: site.name },
      color: p.shownIn,
      offers: { "@type": "Offer", url, price: p.price, priceCurrency: site.currency, itemCondition: "https://schema.org/NewCondition" },
    },
    {
      "@context": "https://schema.org",
      "@type": "BreadcrumbList",
      itemListElement: [
        { "@type": "ListItem", position: 1, name: "Home", item: site.url },
        { "@type": "ListItem", position: 2, name: department.label, item: `${site.url}${department.href}` },
        { "@type": "ListItem", position: 3, name: p.name, item: url },
      ],
    },
  ];

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJson(jsonLd) }} />
      <div className="lg:grid lg:grid-cols-[minmax(0,1.62fr)_minmax(0,1fr)] lg:pt-(--nav-h)">
        <div className="max-lg:pt-(--nav-h)">
          <Gallery images={p.images} name={p.name} />
        </div>
        <div className="px-(--gutter) pt-8 pb-16 lg:pt-10 lg:pl-[4vw]">
          <nav aria-label="Breadcrumb" className="mb-6 text-stone">
            <ol className="flex flex-wrap gap-x-2">
              <li>
                <Link href={department.href} className="draw-line">
                  {department.label}
                </Link>
              </li>
              <li aria-hidden="true">/</li>
              <li>{p.category}</li>
            </ol>
          </nav>
          <BuyPanel product={p} />
        </div>
      </div>
      <section className="gutter section-y">
        <SplitReveal className="display-lg mb-12 lg:mb-16">Wear it with</SplitReveal>
        <div className="grid grid-cols-2 gap-x-4 gap-y-12 lg:grid-cols-4 lg:gap-x-6">
          {relatedProducts(p).map((r) => (
            <ProductCard key={r.slug} product={r} />
          ))}
        </div>
      </section>
    </>
  );
}
