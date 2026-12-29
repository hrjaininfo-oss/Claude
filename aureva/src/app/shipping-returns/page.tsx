import type { Metadata } from "next";
import { Policy } from "@/components/content/Policy";
import { formatPrice } from "@/lib/format";
import { deliveryMethods, RETURN_WINDOW_DAYS, site } from "@/lib/site";

export const metadata: Metadata = { title: "Shipping & Returns", description: "Delivery options, timelines and how to return an AUREVA piece." };

export default function ShippingReturnsPage() {
  return (
    <Policy
      title="Shipping & returns"
      updated="29 December 2026"
      sections={[
        {
          title: "Delivery",
          body: (
            <>
              <p>We deliver across India. Your options at checkout are:</p>
              <ul>
                {deliveryMethods.map((d) => (
                  <li key={d.id}>
                    {d.label}, {d.detail}: {d.price ? formatPrice(d.price) : "complimentary"}
                  </li>
                ))}
              </ul>
              <p>Working days exclude Sundays and public holidays. Remote PIN codes can take a little longer.</p>
            </>
          ),
        },
        {
          title: "Returns",
          body: (
            <>
              <p>You can return a piece within {RETURN_WINDOW_DAYS} days of delivery if it is unworn, unwashed and still has its tags.</p>
              <p>
                Write to <a href={`mailto:${site.email}`} data-active="true" className="draw-line">{site.email}</a> with your order number and we will arrange the next step.
              </p>
            </>
          ),
        },
        { title: "Refunds", body: <p>Once a return reaches us and passes inspection, we refund the original payment method. Your bank decides how quickly the money appears, usually within 5 to 7 working days.</p> },
        { title: "Exchanges", body: <p>To change a size or colour, return the original piece and place a new order. That way the piece you want is held for you straight away.</p> },
        { title: "Faulty pieces", body: <p>If something arrives damaged or is not what you ordered, tell us within 48 hours with a photograph. We will replace or refund it at our cost.</p> },
      ]}
    />
  );
}
