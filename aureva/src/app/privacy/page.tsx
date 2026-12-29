import type { Metadata } from "next";
import { Policy } from "@/components/content/Policy";
import { site } from "@/lib/site";

export const metadata: Metadata = { title: "Privacy Policy", description: "What AUREVA collects, why, and the choices you have." };

export default function PrivacyPage() {
  return (
    <Policy
      title="Privacy policy"
      updated="29 December 2026"
      sections={[
        {
          title: "What we collect",
          body: (
            <>
              <p>{site.legalEntity} collects only what it needs to run the store:</p>
              <ul>
                <li>Orders: your name, email, mobile number, delivery address and the pieces you bought.</li>
                <li>Accounts: your name, email and a one-way scrambled version of your password.</li>
                <li>Messages and newsletter sign-ups: the details you type into those forms.</li>
              </ul>
            </>
          ),
        },
        { title: "Payments", body: <p>Payments are handled by Razorpay or Stripe on their own secure pages. We receive confirmation that a payment succeeded and a reference number. We never see or store your card, UPI or bank credentials.</p> },
        { title: "Why we use it", body: <p>To deliver orders, answer messages, keep required business records, prevent fraud and, if you ask for it, send the newsletter. We do not sell personal data.</p> },
        { title: "Stored on your device", body: <p>Your bag and wishlist are kept in your browser’s local storage. If you sign in, one essential cookie keeps you signed in for up to 30 days. This site sets no advertising or analytics cookies.</p> },
        { title: "Who else sees it", body: <p>Couriers receive the delivery details for your order. Payment providers receive what they need to take payment. Our hosting and database providers store data on our behalf. Authorities may receive data where the law requires it.</p> },
        { title: "How long we keep it", body: <p>Order records are kept for as long as tax and company law requires. Account data is kept until you ask us to close the account. Newsletter addresses are kept until you unsubscribe.</p> },
        {
          title: "Your choices",
          body: (
            <p>
              You can ask to see, correct or erase your personal data, or withdraw consent, by writing to{" "}
              <a href={`mailto:${site.email}`} data-active="true" className="draw-line">{site.email}</a>. We may need to keep some records the law obliges us to hold.
            </p>
          ),
        },
      ]}
    />
  );
}
