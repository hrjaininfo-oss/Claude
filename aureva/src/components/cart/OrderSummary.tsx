import { formatPrice } from "@/lib/format";
import type { Quote } from "@/lib/pricing";

export function Totals({ quote, showDelivery }: { quote: Pick<Quote, "subtotal" | "delivery" | "total">; showDelivery: boolean }) {
  return (
    <dl className="space-y-2 tabular-nums">
      <div className="flex justify-between">
        <dt>Subtotal</dt>
        <dd>{formatPrice(quote.subtotal)}</dd>
      </div>
      <div className="flex justify-between">
        <dt>Delivery</dt>
        <dd>{!showDelivery ? "Chosen at checkout" : quote.delivery ? formatPrice(quote.delivery) : "Complimentary"}</dd>
      </div>
      {showDelivery && (
        <div className="flex justify-between border-t border-ink/15 pt-4 text-lg">
          <dt>Total</dt>
          <dd>{formatPrice(quote.total)}</dd>
        </div>
      )}
    </dl>
  );
}
