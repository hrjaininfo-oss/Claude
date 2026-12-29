import type { Metadata } from "next";
import { ContactForm } from "@/components/content/ContactForm";
import { FadeUp, SplitReveal } from "@/components/motion/SplitReveal";
import { TextLink } from "@/components/ui/Button";
import { site } from "@/lib/site";

export const metadata: Metadata = { title: "Contact", description: "Write to AUREVA about an order, sizing, styling or press." };

export default function ContactPage() {
  return (
    <div className="gutter grid gap-x-20 gap-y-14 pt-36 pb-(--section) lg:grid-cols-2 lg:pt-44">
      <div>
        <SplitReveal as="h1" onLoad className="display-xl">
          Write to us
        </SplitReveal>
        <FadeUp onLoad delay={0.2} className="mt-8 max-w-sm space-y-6">
          <p className="lede">A question about fit, an order, or a piece you cannot stop thinking about. We read everything.</p>
          <p>
            <a href={`mailto:${site.email}`} data-active="true" className="draw-line">
              {site.email}
            </a>
          </p>
          <p className="text-stone">
            For delivery times and returns, the quickest answer is in{" "}
            <TextLink href="/shipping-returns" className="text-ink">
              Shipping &amp; Returns
            </TextLink>
          </p>
        </FadeUp>
      </div>
      <div className="max-w-lg lg:pt-4">
        <ContactForm />
      </div>
    </div>
  );
}
