import type { Metadata } from "next";
import { Policy } from "@/components/content/Policy";
import { TextLink } from "@/components/ui/Button";
import { site } from "@/lib/site";

export const metadata: Metadata = { title: "Terms & Conditions", description: "The terms that apply when you shop with AUREVA." };

export default function TermsPage() {
  return (
    <Policy
      title="Terms & conditions"
      updated="29 December 2026"
      sections={[
        { title: "About these terms", body: <p>These terms apply when you use this website or buy from {site.legalEntity}. By placing an order you accept them.</p> },
        { title: "Products", body: <p>We photograph and describe every piece as faithfully as we can. Colours vary between screens, and natural fibres vary between lengths of cloth. Where a piece is offered in several colours, the photographs show the colour named on the product page.</p> },
        { title: "Prices", body: <p>Prices are in Indian rupees and include applicable taxes. Delivery is shown separately before you pay. If a price is wrong because of an obvious error, we will contact you before taking the order further.</p> },
        { title: "Orders", body: <p>An order is accepted once your payment is confirmed. If a piece becomes unavailable after that, we will tell you and refund it in full.</p> },
        { title: "Payment", body: <p>Payment is taken by Razorpay or Stripe under their own terms. An order that is not paid for is not reserved.</p> },
        {
          title: "Delivery and returns",
          body: (
            <p>
              Timelines, charges and the returns window are set out in <TextLink href="/shipping-returns">Shipping &amp; Returns</TextLink>, which forms part of these terms.
            </p>
          ),
        },
        { title: "Your account", body: <p>Keep your password to yourself and tell us if you think someone else has used your account.</p> },
        { title: "Our content", body: <p>The AUREVA name, wordmark, photographs, film and text on this site belong to {site.legalEntity} or its licensors and may not be used commercially without written permission.</p> },
        { title: "Law", body: <p>These terms are governed by the laws of India. Nothing here limits rights you have as a consumer that cannot be limited by law.</p> },
      ]}
    />
  );
}
