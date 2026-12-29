import type { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { ListingGrid } from "@/components/product/ProductListing";
import { TextLink } from "@/components/ui/Button";
import { cx } from "@/lib/format";
import { collections, getCollection, productMedia, products } from "@/lib/products";

export const dynamicParams = false;
export const generateStaticParams = () => collections.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: PageProps<"/collections/[slug]">): Promise<Metadata> {
  const c = getCollection((await params).slug);
  if (!c) return {};
  return { title: c.title, description: c.description, openGraph: { title: c.title, description: c.description, images: [productMedia(c.image).src] } };
}

export default async function CollectionPage({ params }: PageProps<"/collections/[slug]">) {
  const { slug } = await params;
  const c = getCollection(slug);
  if (!c) notFound();
  const others = collections.filter((o) => o.slug !== slug);
  const light = c.tone === "light";
  return (
    <>
      <section className={cx("relative h-[88svh] min-h-140 overflow-hidden", light ? "bg-ink text-ivory" : "bg-sand text-ink")}>
        <Image src={productMedia(c.image)} alt={c.alt} fill preload fetchPriority="high" quality={85} sizes="(max-aspect-ratio: 16/9) 160vh, 100vw" placeholder="blur" className="object-cover" style={{ objectPosition: c.focus }} />
        <div className={cx("absolute inset-0 lg:hidden", light ? "bg-linear-to-t from-ink/85 to-transparent to-55%" : "bg-linear-to-t from-ivory/95 via-ivory/55 via-28% to-transparent to-55%")} />
        {light && <div className="absolute inset-x-0 top-0 h-40 bg-linear-to-b from-ink/75 to-transparent" />}
        <div className="gutter absolute inset-x-0 bottom-0 pb-10 lg:max-w-[60vw] lg:pb-16">
          <SplitReveal as="h1" onLoad className="display-xl">
            {c.title}
          </SplitReveal>
          <FadeUp onLoad delay={0.25} className="mt-5 max-w-md">
            <p className="lede">{c.description}</p>
          </FadeUp>
        </div>
      </section>
      <div className="gutter section-y">
        <ListingGrid products={products.filter((p) => p.collection === slug)} />
        <div className="mt-24 flex flex-wrap gap-x-10 gap-y-3">
          {others.map((o) => (
            <TextLink key={o.slug} href={`/collections/${o.slug}`}>
              {o.title}
            </TextLink>
          ))}
        </div>
      </div>
    </>
  );
}
