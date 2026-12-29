import Razorpay from "razorpay";
import { z } from "zod";
import { fail, handled, readBody } from "@/lib/server/http";
import { markPaid } from "@/lib/server/orders";
import { razorpayKeys, verifyRazorpayPayment } from "@/lib/server/payments";

const schema = z.object({
  razorpay_order_id: z.string().max(100),
  razorpay_payment_id: z.string().max(100),
  razorpay_signature: z.string().max(200),
});

export const POST = (request: Request) =>
  handled("razorpay-verify", async () => {
    const { data, response } = await readBody(request, schema);
    if (response) return response;
    const keys = razorpayKeys();
    if (!keys || !verifyRazorpayPayment(data.razorpay_order_id, data.razorpay_payment_id, data.razorpay_signature)) {
      return fail(400, "The payment could not be verified.");
    }
    // The signature proves the payment belongs to the order. Ask Razorpay what was actually captured.
    const payment = await new Razorpay({ key_id: keys.keyId, key_secret: keys.keySecret }).payments.fetch(data.razorpay_payment_id);
    if (payment.status !== "captured" || payment.order_id !== data.razorpay_order_id) {
      return Response.json({ status: "processing" }); // the webhook settles it
    }
    const status = await markPaid("razorpay", data.razorpay_order_id, payment.id, Number(payment.amount), payment.currency);
    if (status === "mismatch" || status === "unknown") {
      console.error("[razorpay-verify] order", data.razorpay_order_id, status);
      return fail(409, "This payment needs a manual check. Please write to us with your order number.");
    }
    return Response.json({ status: "paid" });
  });
