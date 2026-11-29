// F19 Kannada (DECISIONS #65/#66): the 3-way language choice on the consent screen switches the
// session to Kannada through the normal switch_lang control, the UI and prompts show Kannada
// script and the Kannada product name, the layout fits 360×800, and a reload stays in Kannada.
import { expect, test } from "@playwright/test";
import { brand, expectNoHorizontalScroll, giveConsent, openHome, tapTile } from "../support/flow";
import { currentScreen, sel } from "../support/selectors";
import { installStubs } from "../support/stubs";
import { join } from "node:path";

const KANNADA = /[ಀ-೿]/;
const productNameKn = (brand as unknown as { productNameKn?: string }).productNameKn ?? "ಹಕ್ ಸಾಥಿ";

test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

async function toConsent(page: import("@playwright/test").Page) {
  await openHome(page);
  if ((await currentScreen(page)) !== "consent") {
    const start = page.locator(sel.action("start")).first();
    if (await start.count()) await start.click();
  }
  await expect(page.locator(sel.screenNamed("consent"))).toBeVisible({ timeout: 15_000 });
}

test("consent: tapping ಕನ್ನಡ switches the session to Kannada, survives a reload", async ({ page }) => {
  await toConsent(page);
  const kn = page.locator('[data-lang="kn"]').first();
  await expect(kn, "3-way LangChoice shows ಕನ್ನಡ").toBeVisible();

  const [req] = await Promise.all([
    page.waitForRequest((r) => r.url().includes("/api/turn") && r.method() === "POST", { timeout: 15_000 }),
    kn.click(),
  ]);
  const body = req.postDataJSON();
  expect(body.kind).toBe("control");
  expect(body.control).toBe("switch_lang");
  expect(body.lang_target).toBe("kn");
  const resp = await req.response();
  expect(resp?.ok()).toBe(true);
  const json = await resp!.json();
  expect(json.lang, "server confirms the session language").toBe("kn");

  await expect(page.getByText(productNameKn).first(), "Kannada product name from brand.json").toBeVisible();
  await expect(page.locator(sel.prompt).first()).toHaveText(KANNADA);
  await expect(kn).toHaveAttribute("aria-pressed", "true");
  await expectNoHorizontalScroll(page);
  await page.screenshot({ path: join(__dirname, "..", "artifacts", "screenshots", "20_consent_kn.png"), fullPage: true });

  await page.reload();
  await expect(page.locator(sel.screenNamed("consent"))).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText(productNameKn).first(), "still Kannada after reload").toBeVisible();
  await expect(page.locator(sel.prompt).first()).toHaveText(KANNADA);
  await expect(page.locator('[data-lang="kn"]').first()).toHaveAttribute("aria-pressed", "true");
});

test("Kannada tiles-only G3 reaches the LPG_NOT_AUTHENTICATED slip with Kannada text on every screen", async ({ page }) => {
  const turns: any[] = [];
  page.on("response", async (r) => {
    if (r.url().includes("/api/turn") && r.request().method() === "POST" && r.ok()) turns.push(await r.json().catch(() => null));
  });
  await toConsent(page);
  await Promise.all([
    page.waitForResponse((r) => r.url().includes("/api/turn") && r.request().method() === "POST"),
    page.locator('[data-lang="kn"]').first().click(),
  ]);
  await giveConsent(page);
  await tapTile(page, ["lpg", "gas", "scheme.lpg"]);
  await tapTile(page, ["lpg_full_price", "symptom.lpg_full_price"]);
  await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();
  await expect(page.locator(sel.prompt).first()).toHaveText(KANNADA);
  await tapTile(page, ["yes"]);
  await tapTile(page, ["lpg_auth_done.no", "no"]);
  await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
  await expectNoHorizontalScroll(page);
  await page.screenshot({ path: join(__dirname, "..", "artifacts", "screenshots", "21_explanation_kn.png"), fullPage: true });
  await tapTile(page, ["make_slip"]);
  await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
  await expectNoHorizontalScroll(page);
  const decided = turns.find((t) => t?.decision);
  expect(decided?.decision?.cause_id).toBe("LPG_NOT_AUTHENTICATED");
  expect(turns.every((t) => !t || t.lang === "kn"), "every response after the switch is kn").toBe(true);
});
