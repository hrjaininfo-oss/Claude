import type { Metadata } from "next";
import { ListingPage } from "@/components/product/ListingPage";
import { products } from "@/lib/products";

export const metadata: Metadata = { title: "Men", description: "Overcoats, soft tailoring and fine-gauge knits, cut with room to move." };

export default function Page() {
  return <ListingPage title="Men" intro="Overcoats, soft tailoring and fine-gauge knits, cut with room to move." products={products.filter((p) => p.departments.includes("men"))} />;
}
