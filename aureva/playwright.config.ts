import { defineConfig, devices } from "@playwright/test";

const PORT = 3100;

/** Runs against the production build with its own throwaway database and no payment keys. */
export default defineConfig({
  testDir: "tests/e2e",
  fullyParallel: true,
  workers: 3,
  timeout: 45_000,
  use: { baseURL: `http://localhost:${PORT}` },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], viewport: { width: 1440, height: 900 } } },
    { name: "phone", use: { ...devices["iPhone 14"], defaultBrowserType: "chromium" } },
  ],
  webServer: {
    command: `rm -f .data/e2e.db* && next start -p ${PORT}`,
    url: `http://localhost:${PORT}/robots.txt`,
    env: { DATABASE_URL: "file:./.data/e2e.db", RAZORPAY_KEY_ID: "", RAZORPAY_KEY_SECRET: "", STRIPE_SECRET_KEY: "" },
  },
});
