import { getProduct, variantId } from "@/lib/products";
import { db } from "@/lib/server/db";
import { fail, handled } from "@/lib/server/http";

export const GET = (_request: Request, { params }: { params: Promise<{ slug: string }> }) =>
  handled("stock", async () => {
    const product = getProduct((await params).slug);
    if (!product) return fail(404, "No such product.");
    const ids = product.colours.flatMap((c) => product.sizes.map((s) => variantId(product.slug, c.name, s)));
    const { rows } = await (await db()).execute({
      sql: `SELECT variant_id, quantity FROM stock WHERE variant_id IN (${ids.map(() => "?").join(",")})`,
      args: ids,
    });
    return Response.json(
      { stock: Object.fromEntries(rows.map((r) => [String(r.variant_id), Number(r.quantity)])) },
      { headers: { "Cache-Control": "no-store" } },
    );
  });
