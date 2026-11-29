// (1) Home loads at :3000 with the brand name, no horizontal scroll at 360 px, no keys needed.
import { expect, test } from "@playwright/test";
import { brand, expectNoHorizontalScroll, openHome } from "../support/flow";
import { sel } from "../support/selectors";
import { installStubs } from "../support/stubs";

test.beforeEach(async ({ page }) => installStubs(page));

test("home shows our app (brand name) at 360x800 with no horizontal scroll", async ({ page }) => {
  const res = await page.goto("/");
  expect(res?.status()).toBe(200);
  const name = new RegExp(`${brand.productNameHi}|${brand.productName}`);
  await expect(page.getByText(name).first()).toBeVisible();
  await expectNoHorizontalScroll(page);
});

test("health and providers answer with no keys (keyless degradation)", async ({ request }) => {
  const h = await request.get("/api/health");
  expect(h.ok()).toBeTruthy();
  expect((await h.json()).ok).toBe(true);
  const p = await request.get("/api/providers");
  expect(p.ok()).toBeTruthy();
  const prov = await p.json();
  expect(prov.llm).toBe("lexicon");
  expect(["browser", "demo"]).toContain(prov.stt);
});

test("home exposes the screen hook and the judge demo button", async ({ page }) => {
  await openHome(page);
  await expect(page.locator(sel.demoButton)).toBeVisible();
});
