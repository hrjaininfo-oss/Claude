import type { Metadata } from "next";
import { ListingPage } from "@/components/product/ListingPage";
import { newArrivals } from "@/lib/products";

export const metadata: Metadata = { title: "New Arrivals", description: "The first pieces of Winter 2026, just off the cutting table." };

export default function Page() {
  return <ListingPage title="New arrivals" intro="The first pieces of Winter 2026, just off the cutting table." products={newArrivals} />;
}
