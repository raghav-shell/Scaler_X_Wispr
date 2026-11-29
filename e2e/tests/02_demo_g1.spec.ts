// (2) Demo G1 plays through the real engine and UI to the slip, and the slip PDF downloads.
import { expect, test } from "@playwright/test";
import { openHome } from "../support/flow";
import { sel } from "../support/selectors";
import { installStubs } from "../support/stubs";

test.beforeEach(async ({ page }) => installStubs(page));

test("Demo G1 reaches the slip with the Why panel and the PDF downloads", async ({ page, request }) => {
  test.setTimeout(150_000);
  await openHome(page);
  await page.locator(sel.demoButton).click();
  await expect(page.locator(sel.demoCard("G1"))).toBeVisible();
  await page.locator(sel.demoCard("G1")).click();
  await expect(page.locator(sel.screenNamed("slip"))).toBeVisible({ timeout: 120_000 });

  await expect(page.locator(sel.why).first(), "demo ends with Why this answer? open (docs/08 §8)").toBeVisible();
  const pdfButton = page.locator(sel.action("pdf")).first();
  await expect(pdfButton).toBeVisible();
  const [outcome] = await Promise.all([
    Promise.race([
      page.waitForEvent("download", { timeout: 20_000 }).then((d) => ({ kind: "download" as const, d })),
      page.context().waitForEvent("page", { timeout: 20_000 }).then((p) => ({ kind: "page" as const, p })),
      page.waitForResponse((r) => /slip\.pdf/.test(r.url()), { timeout: 20_000 }).then((r) => ({ kind: "response" as const, r })),
    ]),
    pdfButton.click(),
  ]);
  let url: string;
  if (outcome.kind === "download") {
    url = outcome.d.url();
    expect(outcome.d.suggestedFilename()).toMatch(/\.pdf$/i);
  } else if (outcome.kind === "page") {
    url = outcome.p.url();
  } else {
    url = outcome.r.url();
  }
  expect(url).toMatch(/\/api\/case\/[^/]+\/slip\.pdf/);
  const pdf = await request.get(url);
  expect(pdf.status()).toBe(200);
  expect(pdf.headers()["content-type"]).toContain("application/pdf");
  expect((await pdf.body()).subarray(0, 5).toString()).toBe("%PDF-");
});
