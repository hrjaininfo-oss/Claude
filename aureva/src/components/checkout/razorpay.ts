/** Minimal typing for Razorpay's hosted checkout script. */
export interface RazorpayResult {
  razorpay_order_id: string;
  razorpay_payment_id: string;
  razorpay_signature: string;
}
interface RazorpayOptions {
  key: string;
  order_id: string;
  amount: number;
  currency: string;
  name: string;
  prefill: { name: string; email: string; contact: string };
  theme: { color: string };
  handler: (result: RazorpayResult) => void;
  modal: { ondismiss: () => void };
}
declare global {
  interface Window {
    Razorpay?: new (options: RazorpayOptions) => { open: () => void };
  }
}

const SRC = "https://checkout.razorpay.com/v1/checkout.js";

function load() {
  if (window.Razorpay) return Promise.resolve();
  return new Promise<void>((resolve, reject) => {
    const script = document.createElement("script");
    script.src = SRC;
    script.onload = () => resolve();
    script.onerror = () => {
      script.remove();
      reject(new Error("Razorpay could not be loaded"));
    };
    document.body.append(script);
  });
}

/** Resolves with the signed result, or null if the customer closes the window. */
export async function openRazorpay(options: Omit<RazorpayOptions, "handler" | "modal" | "theme">) {
  await load();
  return new Promise<RazorpayResult | null>((resolve) => {
    new window.Razorpay!({ ...options, theme: { color: "#111111" }, handler: resolve, modal: { ondismiss: () => resolve(null) } }).open();
  });
}
