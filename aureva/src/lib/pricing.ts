import { deliveryMethods, type DeliveryId } from "./site";
import { getProduct, isValidVariant } from "./products";

export interface BagLine {
  slug: string;
  colour: string;
  size: string;
  qty: number;
}

export const MAX_QTY = 5;

export interface PricedLine extends BagLine {
  name: string;
  sku: string;
  unitPrice: number;
  lineTotal: number;
}

export interface Quote {
  lines: PricedLine[];
  subtotal: number;
  delivery: number;
  total: number;
}

/** Prices always come from the catalogue, never from the client. Throws on unknown variants. */
export function quote(lines: BagLine[], deliveryId: DeliveryId = "standard"): Quote {
  const priced = lines.map((line) => {
    const product = getProduct(line.slug);
    if (!product || !isValidVariant(line.slug, line.colour, line.size)) {
      throw new Error(`Unknown item: ${line.slug} / ${line.colour} / ${line.size}`);
    }
    if (!Number.isInteger(line.qty) || line.qty < 1 || line.qty > MAX_QTY) {
      throw new Error(`Invalid quantity for ${product.name}`);
    }
    return {
      ...line,
      name: product.name,
      sku: product.sku,
      unitPrice: product.price,
      lineTotal: product.price * line.qty,
    };
  });
  const subtotal = priced.reduce((sum, l) => sum + l.lineTotal, 0);
  const delivery = priced.length ? (deliveryMethods.find((d) => d.id === deliveryId)?.price ?? 0) : 0;
  return { lines: priced, subtotal, delivery, total: subtotal + delivery };
}
