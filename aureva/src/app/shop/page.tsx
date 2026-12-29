import type { Metadata } from "next";
import { ListingPage } from "@/components/product/ListingPage";
import { products } from "@/lib/products";

export const metadata: Metadata = { title: "Shop All", description: "Coats, tailoring, silk and knitwear. Everything AUREVA makes, in one place." };

export default function Page() {
  return <ListingPage title="Shop all" intro="Coats, tailoring, silk and knitwear. Everything AUREVA makes, in one place." products={products} />;
}
