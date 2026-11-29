// (7) 360×800 screenshots of every screen (docs/02 §6, docs/08), each checked for horizontal overflow.
// Output: e2e/artifacts/screenshots/<screen>.png (gitignored; copy chosen ones to docs/submission/ by hand).
import { expect, test, type Page } from "@playwright/test";
import { expectNoHorizontalScroll, giveConsent, openHome, tapTile } from "../support/flow";
import { currentScreen, sel } from "../support/selectors";
import { installStubs, queueSpeech } from "../support/stubs";
import { join } from "node:path";

const OUT = join(__dirname, "..", "artifacts", "screenshots");

async function shot(page: Page, name: string) {
  await page.waitForTimeout(300);
  await expectNoHorizontalScroll(page);
  await page.screenshot({ path: join(OUT, `${name}.png`), fullPage: true });
}

test.describe("screenshots (tiles)", () => {
  test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

  test("home → consent → tell → confirm → question → explanation → slip", async ({ page }) => {
    await openHome(page);
    await shot(page, `00_${(await currentScreen(page)) ?? "home"}`);
    if ((await currentScreen(page)) !== "consent") {
      const start = page.locator(sel.action("start")).first();
      if (await start.count()) await start.click();
    }
    await expect(page.locator(sel.screenNamed("consent"))).toBeVisible();
    await shot(page, "01_consent");
    await giveConsent(page);
    await shot(page, "02_tell");
    await tapTile(page, ["pension"]);
    await shot(page, "03_tell_symptom");
    await tapTile(page, ["never_started"]);
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();
    await shot(page, "04_confirm");
    await tapTile(page, ["yes", "haan"]);
    await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
    await shot(page, "05_question");
    for (let i = 0; i < 4 && (await currentScreen(page)) !== "explanation"; i++) {
      const s = await currentScreen(page);
      if (s === "status_text") await tapTile(page, ["no", "nahi"]);
      else await tapTile(page, ["aadhaar", "no", "unknown"]);
    }
    await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
    await shot(page, "06_explanation");
    await tapTile(page, ["slip", "parchi", "make_slip", "yes"]);
    await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
    await shot(page, "07_slip");
  });

  test("confirm 'Nahi' → choose (what is wrong)", async ({ page }) => {
    await openHome(page);
    await giveConsent(page);
    await tapTile(page, ["lpg", "gas"]);
    await tapTile(page, ["lpg_full_price"]);
    await tapTile(page, ["no", "nahi"]);
    await expect(page.locator(sel.screenNamed("choose"))).toBeVisible();
    await shot(page, "08_choose_confirm_fix");
  });

  test("consent 'Nahi' → done", async ({ page }) => {
    await openHome(page);
    if ((await currentScreen(page)) !== "consent") {
      const start = page.locator(sel.action("start")).first();
      if (await start.count()) await start.click();
    }
    await tapTile(page, ["no", "consent_no", "nahi"]);
    await expect(page.locator(sel.screenNamed("done"))).toBeVisible();
    await shot(page, "09_done");
  });

  test("demo picker", async ({ page }) => {
    await openHome(page);
    await page.locator(sel.demoButton).click();
    await expect(page.locator(sel.demoCard("G1"))).toBeVisible();
    await shot(page, "10_demo_picker");
  });

  test("helper mode → status_text screen", async ({ page }) => {
    await openHome(page);
    await page.locator(sel.action("helper")).first().click();
    await giveConsent(page);
    await tapTile(page, ["pm_kisan", "kisan"]);
    await tapTile(page, ["stopped", "never_started"]);
    await tapTile(page, ["yes", "haan"]);
    await expect(page.locator(sel.screenNamed("status_text"))).toBeVisible();
    await shot(page, "11_status_text_helper");
  });
});

test.describe("screenshots (scripted speech)", () => {
  test.beforeEach(async ({ page }) => installStubs(page, { speech: "scripted" }));

  test("out-of-scope story → info", async ({ page }) => {
    await openHome(page);
    await queueSpeech(page, "Mera ration card nahi ban raha");
    await giveConsent(page);
    await expect(page.locator(sel.screenNamed("info"))).toBeVisible({ timeout: 20_000 });
    await shot(page, "12_info_out_of_scope");
  });

  test("scheme missing → choose (ask scheme)", async ({ page }) => {
    await openHome(page);
    await queueSpeech(page, "Paisa nahi aaya");
    await giveConsent(page);
    await expect(page.locator(sel.screenNamed("choose"))).toBeVisible({ timeout: 20_000 });
    await shot(page, "13_choose_scheme");
  });
});
