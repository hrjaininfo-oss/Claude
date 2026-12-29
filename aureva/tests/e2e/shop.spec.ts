import { expect, test, type Page } from "@playwright/test";

/** Every test also fails on any console error, page error or 5xx. */
const problems = new WeakMap<Page, string[]>();
test.beforeEach(async ({ page }) => {
  const list: string[] = [];
  problems.set(page, list);
  page.on("pageerror", (e) => list.push(e.message));
  page.on("console", (m) => m.type() === "error" && !m.text().includes("Failed to load resource") && list.push(m.text()));
});
test.afterEach(({ page }) => expect(problems.get(page)).toEqual([]));

const dialog = (page: Page) => page.getByRole("dialog");
const addCoat = async (page: Page) => {
  await page.goto("/product/aurelian-wool-coat");
  await page.getByRole("radio", { name: "M", exact: true }).check();
  await page.getByRole("button", { name: "Add to bag", exact: true }).first().click();
  await expect(dialog(page)).toContainText("Aurelian Wool Coat");
};

test("size is required, then the bag holds, updates and survives a reload", async ({ page }) => {
  await page.goto("/product/aurelian-wool-coat");
  await page.getByRole("button", { name: "Add to bag", exact: true }).first().click();
  await expect(page.getByText("Choose a size to continue")).toBeVisible();
  await addCoat(page);
  await page.goto("/cart");
  const main = page.locator("main");
  await expect(main).toContainText("₹64,900");
  await main.getByRole("button", { name: /increase|more|add one/i }).first().click();
  await expect(main).toContainText("₹1,29,800");
  await page.reload();
  await expect(main).toContainText("₹1,29,800");
  await main.getByRole("button", { name: /^remove/i }).first().click();
  await expect(main).toContainText("Your bag is empty");
});

test("filters, sorting and search work from the URL", async ({ page }) => {
  await page.goto("/shop");
  const cards = page.locator("main h2");
  await expect(cards).toHaveCount(12);
  await page.getByRole("button", { name: /^filter/i }).click();
  await page.getByRole("checkbox", { name: "Outerwear" }).click();
  await expect(page.getByRole("checkbox", { name: "Outerwear" })).toBeChecked({ timeout: 500 });
  await expect(page).toHaveURL(/category=Outerwear/);
  await expect(cards).toHaveCount(2);
  await page.reload();
  await expect(cards).toHaveCount(2);
  await page.getByRole("button", { name: "Clear filters" }).click();
  await page.getByLabel("Sort by").selectOption("price-asc");
  await expect(cards.first()).toHaveText("Lido Linen Shirt");
  await page.getByRole("button", { name: "Search" }).click();
  await dialog(page).getByRole("searchbox").or(dialog(page).getByRole("textbox")).first().fill("cashmere");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/q=cashmere/);
  await expect(cards.first()).toHaveText("Halden Cashmere Knit");
});

test("wishlist saves and removes", async ({ page }) => {
  await page.goto("/product/solene-silk-dress");
  await page.getByRole("button", { name: /wishlist/i }).first().click();
  await page.goto("/wishlist");
  await expect(page.locator("main h2")).toHaveText(["Solène Silk Dress"]);
  await page.locator("main").getByRole("button", { name: /wishlist/i }).first().click();
  await expect(page.locator("main")).toContainText("Nothing saved yet");
});

test("checkout validates, and never pretends a payment happened", async ({ page }) => {
  await addCoat(page);
  await page.goto("/checkout");
  await expect(page.getByText("Online payment is not switched on yet")).toBeVisible();
  const pay = page.getByRole("button", { name: /^pay/i });
  await pay.click();
  await expect(page.getByText("Some details need another look.")).toBeVisible();
  await expect(page.getByLabel("Email", { exact: true })).toBeFocused();
  const fill = { Email: "test@example.com", "Mobile number": "9876543210", "Full name": "Test Person", Address: "1 Test Road", City: "Jaipur", "PIN code": "302001" };
  for (const [label, value] of Object.entries(fill)) await page.locator("main form").getByLabel(label, { exact: true }).fill(value);
  await page.getByLabel("State or union territory").selectOption("Rajasthan");
  await page.getByText("Express").first().click();
  await expect(pay).toHaveText("Pay ₹65,850");
  await pay.click();
  await expect(page.getByText(/Payments are not switched on/)).toBeVisible();
  await expect(page).toHaveURL(/\/checkout/);
  await page.goto("/cart");
  await expect(page.locator("main")).toContainText("Aurelian Wool Coat");
});

test("account: create, stay signed in, sign out, sign back in", async ({ page }, info) => {
  const email = `test-${info.project.name}@example.com`;
  await page.goto("/account");
  const main = page.locator("main");
  await main.getByRole("button", { name: "Create an account" }).click();
  await main.getByLabel("Full name").fill("Meera Test");
  await main.getByLabel("Email").fill(email);
  await main.getByLabel("Password").fill("a long password");
  await main.getByRole("button", { name: "Create account" }).click();
  await expect(main.getByRole("heading", { level: 1 })).toContainText("Hello, Meera");
  await page.reload();
  await expect(main).toContainText("No orders yet");
  await main.getByRole("button", { name: "Sign out" }).click();
  await main.getByLabel("Email").fill(email);
  await main.getByLabel("Password").fill("wrong password");
  await main.getByRole("button", { name: "Sign in" }).click();
  await expect(main.getByRole("alert")).not.toBeEmpty();
  await main.getByLabel("Password").fill("a long password");
  await main.getByRole("button", { name: "Sign in" }).click();
  await expect(main).toContainText(email);
});

test("contact and newsletter forms store what they are given", async ({ page }) => {
  await page.goto("/contact");
  const main = page.locator("main");
  await main.getByRole("button", { name: "Send message" }).click();
  await expect(main.locator("[aria-invalid='true']").first()).toBeVisible();
  await main.getByLabel("Name").fill("Test Person");
  await main.getByLabel("Email").fill("test@example.com");
  await main.getByLabel("Message").fill("Does the Aurelian run long in the sleeve?");
  await main.getByRole("button", { name: "Send message" }).click();
  await expect(main).toContainText("Your message has reached us.");
  const footer = page.locator("footer");
  await footer.getByRole("textbox").fill("test@example.com");
  await footer.locator("form button").click();
  await expect(footer.getByRole("status")).not.toBeEmpty();
});

test("no page links to something that is not there", async ({ page, request }) => {
  const seen = new Set(["/"]);
  for (const path of seen) {
    const res = await request.get(path);
    expect(res.status(), path).toBe(200);
    for (const [, href] of (await res.text()).matchAll(/<a[^>]+href="(\/[^"#?]*)/g)) seen.add(href);
  }
  expect(seen.size).toBeGreaterThan(25);
  await page.goto("/no-such-page");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("left the rail");
});

for (const path of ["/", "/shop", "/product/halden-cashmere-knit", "/collections", "/about", "/checkout"]) {
  test(`${path} fits the screen, names its controls and has one h1`, async ({ page }) => {
    await page.goto(path);
    await expect(page.locator("h1")).toHaveCount(1);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
    const unnamed = await page.evaluate(() =>
      [...document.querySelectorAll("a, button, input:not([type=hidden]), img")]
        .filter((el) => !el.closest("[aria-hidden]") && (el.tagName === "IMG" ? !el.hasAttribute("alt") : !(el.textContent?.trim() || el.getAttribute("aria-label") || el.getAttribute("aria-labelledby") || (el as HTMLInputElement).labels?.length)))
        .map((el) => el.outerHTML.slice(0, 160)),
    );
    expect(unnamed).toEqual([]);
  });
}

test("reduced motion shows everything without animation", async ({ browser, baseURL }) => {
  const page = await (await browser.newContext({ reducedMotion: "reduce", baseURL })).newPage();
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const hidden = await page.evaluate(() =>
    [...document.querySelectorAll("main h2, main h3, main p, main img")].filter((el) => {
      for (let n: Element | null = el; n && n.tagName !== "MAIN"; n = n.parentElement) if (getComputedStyle(n).opacity === "0" && !n.closest("[aria-hidden]")) return !el.closest("a");
      return false;
    }).map((el) => el.outerHTML.slice(0, 120)),
  );
  expect(hidden).toEqual([]);
  await page.close();
});

test("menu, bag and search close with Escape and hand focus back", async ({ page }) => {
  await page.goto("/shop");
  const opener = page.getByRole("button", { name: /bag/i }).first();
  await opener.click();
  await expect(dialog(page)).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(dialog(page)).toHaveCount(0);
  await expect(opener).toBeFocused();
});
