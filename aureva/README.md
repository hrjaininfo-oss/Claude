# AUREVA

A fashion storefront built with Next.js 16, React 19, TypeScript and Tailwind 4. Motion uses GSAP ScrollTrigger, Lenis and Framer Motion, with one small Three.js scene.

## Run it

Needs Node 22 or newer.

```bash
npm install
cp .env.example .env.local
npm run dev            # http://localhost:3000
```

The database creates itself on first use (`.data/aureva.db`). Checkout works up to the point of payment; it stays closed until you add gateway keys.

## Before you launch

| What | Where |
| --- | --- |
| Site address | `NEXT_PUBLIC_SITE_URL`, set before building. On Vercel it defaults to the project's own domain |
| Email, legal entity, social links, delivery rates, return window | `src/lib/site.ts` |
| Products, prices, materials, sizes | `src/lib/products.ts` |
| Size guide measurements | `src/components/product/SizeGuideSheet.tsx` |
| Photography (AI-generated placeholders) | `public/media`, same file names |
| Campaign film | `public/video/campaign.webm` and `.mp4` |
| Stock (every variant starts at 12) | `npm run store stock:set <variant-id> <quantity>` |
| Shipping, privacy and terms pages | `src/app/{shipping-returns,privacy,terms}`; have them reviewed |

## Payments

An order becomes **paid** only when a signature from Razorpay or Stripe checks out and the amount matches. Nothing in the browser can mark it paid.

**Razorpay**
1. Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`. Turn on automatic capture in the Razorpay dashboard.
2. Add a webhook to `https://your-domain/api/webhooks/razorpay` for `payment.captured`, and set `RAZORPAY_WEBHOOK_SECRET`.

**Stripe**
1. Set `STRIPE_SECRET_KEY`.
2. Add a webhook to `https://your-domain/api/webhooks/stripe` for `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed` and `checkout.session.expired`, and set `STRIPE_WEBHOOK_SECRET`.

Use test keys first and place one order with each gateway. Refunds are made in the gateway's dashboard.

## Look after the store

```bash
npm run store orders        # paid orders; "review" marks a stock shortfall or amount mismatch
npm run store messages      # contact form
npm run store subscribers   # newsletter
npm run store stock aurelian-wool-coat
```

The site does not send email yet: no order confirmations, contact alerts or password resets. Contact messages and sign-ups are only saved, so check them with the commands above until an email service is connected.

## Deploy

**A server or container with a disk:** `npm ci && npm run build && npm start`. Back up `.data`.

**Vercel or another serverless host:** local files do not last there, so set `DATABASE_URL` to a hosted libSQL database (such as Turso) and `DATABASE_AUTH_TOKEN`. If this folder sits inside a larger repository, set the project root to `aureva`.

The built-in rate limiter counts per server process and trusts `X-Forwarded-For`, so run behind a proxy that sets that header. Add a shared limiter if you run several instances.

## Tests

```bash
npm test                    # pricing, catalogue, orders, webhooks, accounts
npm run build && npm run test:e2e   # browser tests, desktop and phone
npm run typecheck && npm run lint
```

On a new machine, run `npx playwright install chromium` once before the browser tests.

## Where things are

```
src/app            pages, API routes, sitemap, robots
src/components     home, product, cart, checkout, layout, motion, brand, ui
src/lib            catalogue, pricing, validation, site details
src/lib/server     database, sessions, orders, payments
src/store          bag, wishlist and open panels (Zustand)
```
