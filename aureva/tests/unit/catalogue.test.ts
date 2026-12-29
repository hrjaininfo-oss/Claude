import { expect, test } from "vitest";
import { quote } from "@/lib/pricing";
import { collections, getProduct, products, relatedProducts, searchProducts, variantId } from "@/lib/products";
import { deliveryMethods } from "@/lib/site";

const line = (over = {}) => ({ slug: "aurelian-wool-coat", colour: "Ivory", size: "M", qty: 1, ...over });

test("catalogue is internally consistent", () => {
  expect(new Set(products.map((p) => p.slug)).size).toBe(products.length);
  expect(new Set(products.map((p) => p.sku)).size).toBe(products.length);
  const variants = products.flatMap((p) => p.colours.flatMap((c) => p.sizes.map((s) => variantId(p.slug, c.name, s))));
  expect(new Set(variants).size).toBe(variants.length);
  for (const p of products) {
    expect(p.colours.map((c) => c.name)).toContain(p.shownIn);
    expect(collections.map((c) => c.slug)).toContain(p.collection);
    expect(p.images.length).toBeGreaterThan(1);
    if (p.compareAt) expect(p.compareAt).toBeGreaterThan(p.price);
    expect(relatedProducts(p).map((r) => r.slug)).not.toContain(p.slug);
  }
});

test("prices come from the catalogue, never from the caller", () => {
  const price = getProduct("aurelian-wool-coat")!.price;
  const tampered = { ...line({ qty: 2 }), price: 1, unitPrice: 1 };
  expect(quote([tampered])).toMatchObject({ subtotal: price * 2, delivery: 0, total: price * 2 });
});

test("express delivery is added once", () => {
  const express = deliveryMethods.find((d) => d.id === "express")!.price;
  const q = quote([line({ qty: 3 })], "express");
  expect(q.total - q.subtotal).toBe(express);
});

test.each([[line({ slug: "nope" })], [line({ colour: "Puce" })], [line({ size: "XXXL" })]])("unknown variants are refused: %o", (bad) => {
  expect(() => quote([bad])).toThrow();
});

test("search finds by name, category and colour, and returns nothing for nonsense", () => {
  expect(searchProducts("aurelian")[0].slug).toBe("aurelian-wool-coat");
  expect(searchProducts("COATS").map((p) => p.slug)).toEqual(expect.arrayContaining(["aurelian-wool-coat", "corvin-overcoat"]));
  expect(searchProducts("men").some((p) => !p.departments.includes("men"))).toBe(false);
  expect(searchProducts("cashmere").map((p) => p.slug)).toContain("halden-cashmere-knit");
  expect(searchProducts("zzqx")).toEqual([]);
});
