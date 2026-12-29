import type { Metadata } from "next";
import { ListingPage } from "@/components/product/ListingPage";
import { products } from "@/lib/products";

export const metadata: Metadata = { title: "Women", description: "Sculptural coats, bias-cut silk and trousers that reach the floor." };

export default function Page() {
  return <ListingPage title="Women" intro="Sculptural coats, bias-cut silk and trousers that reach the floor." products={products.filter((p) => p.departments.includes("women"))} />;
}
