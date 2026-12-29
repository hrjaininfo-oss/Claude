import { z } from "zod";
import { MAX_QTY } from "./pricing";

const text = (label: string, max = 120) =>
  z.string().trim().min(1, `Enter your ${label}`).max(max, `That ${label} is too long`);

export const email = z.string().trim().toLowerCase().pipe(z.email("Enter a valid email address").max(200));

export const indianStates = [
  "Andaman and Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh",
  "Chhattisgarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Goa", "Gujarat", "Haryana",
  "Himachal Pradesh", "Jammu and Kashmir", "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep",
  "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Puducherry",
  "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
  "West Bengal",
] as const;

export const bagLineSchema = z.object({
  slug: z.string().max(100),
  colour: z.string().max(40),
  size: z.string().max(20),
  qty: z.number().int().min(1).max(MAX_QTY),
});

export const addressSchema = z.object({
  fullName: text("full name"),
  email,
  phone: z.string().trim().regex(/^(\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}$/, "Enter a 10-digit Indian mobile number"),
  line1: text("address", 200),
  line2: z.string().trim().max(200).default(""),
  city: text("city"),
  state: z.enum(indianStates, { error: "Choose a state" }),
  pin: z.string().trim().regex(/^[1-9]\d{5}$/, "Enter a 6-digit PIN code"),
});
export type Address = z.infer<typeof addressSchema>;

export const checkoutSchema = z.object({
  lines: z.array(bagLineSchema).min(1, "Your bag is empty").max(30),
  address: addressSchema,
  delivery: z.enum(["standard", "express"]),
  provider: z.enum(["razorpay", "stripe"]),
});

export const newsletterSchema = z.object({ email });

export const contactSchema = z.object({
  name: text("name"),
  email,
  topic: z.enum(["An order", "Sizing and styling", "Press", "Something else"]),
  message: z.string().trim().min(10, "Tell us a little more, at least 10 characters").max(4000),
});

export const loginSchema = z.object({ email, password: z.string().min(1, "Enter your password").max(200) });
export const registerSchema = z.object({
  name: text("name"),
  email,
  password: z.string().min(10, "Use at least 10 characters").max(200),
});

export type FieldErrors = Record<string, string>;
export const fieldErrors = (error: z.ZodError): FieldErrors => {
  const out: FieldErrors = {};
  for (const issue of error.issues) out[issue.path.join(".") || "form"] ??= issue.message;
  return out;
};
