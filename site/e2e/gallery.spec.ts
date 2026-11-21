import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("gallery filters and the 3D viewer loads a model", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto("./");
  await expect(page.locator("#grid li")).toHaveCount(64);
  await page.getByRole("button", { name: "Nature", exact: true }).click();
  await expect(page.locator("#grid li")).toHaveCount(22);
  await page.getByRole("button", { name: "Modules", exact: true }).click();
  await expect(page.locator("#grid li")).toHaveCount(6);
  await page.locator("#grid .card").first().click();
  await expect(page.locator("model-viewer")).toBeVisible();
  await expect.poll(async () => page.locator("model-viewer").evaluate((el) => (el as unknown as { loaded: boolean }).loaded), { timeout: 20_000 }).toBe(true);
  await page.getByRole("button", { name: "Variant b", exact: true }).click();
  await expect(page.locator("#facts")).toContainText("Seed");
  expect(errors).toEqual([]);
});

test("a search with no match says so", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("searchbox", { name: "Search assets" }).fill("zzz");
  await expect(page.locator("#grid li")).toHaveCount(0);
  await expect(page.locator("#empty")).toContainText("No assets match");
});

test("scene buttons switch the cover", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("button", { name: "Forest", exact: true }).click();
  await expect(page.getByRole("button", { name: "Forest", exact: true })).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("#cover")).toHaveAttribute("src", /forest\.webp$/);
});

for (const scheme of ["light", "dark"] as const) {
  test(`no axe violations (${scheme})`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.goto("./");
    await expect(page.locator("#grid li")).toHaveCount(64);
    const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    expect(r.violations.map((v) => `${v.id}: ${v.nodes.length}`)).toEqual([]);
    await page.screenshot({ path: `../docs/img/gallery-${scheme}.png` });
    await page.locator("#grid .card").first().click();
    await expect(page.locator("model-viewer")).toBeVisible();
    const d = await new AxeBuilder({ page }).include("#viewer").withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    expect(d.violations.map((v) => `${v.id}: ${v.nodes.length}`)).toEqual([]);
  });
}
