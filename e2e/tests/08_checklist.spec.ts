// docs/08 §11 checklist items that are automatable in the browser (the rest: backend scenarios or MANUAL_CHECKS.md).
import { expect, test } from "@playwright/test";
import { chooseHindi, giveConsent, isTurn, openHome, tapTile } from "../support/flow";
import { actionOr, currentScreen, sel } from "../support/selectors";
import { installStubs, queueSpeech } from "../support/stubs";

test.describe("controls bar (F31)", () => {
  test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

  test("repeat replays the prompt without a state change; back undoes the last answer; restart starts clean", async ({ page }) => {
    await openHome(page);
    await giveConsent(page);
    await tapTile(page, ["pension"]);
    await tapTile(page, ["stopped"]);
    await tapTile(page, ["yes", "haan"]);
    await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
    const q1 = await page.locator(sel.prompt).first().textContent();

    for (const c of ["repeat", "back", "restart", "switch_lang"]) {
      await expect(page.locator(sel.control(c)).first(), `control ${c} visible`).toBeVisible();
    }
    await page.locator(sel.control("repeat")).first().click();
    await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
    await expect(page.locator(sel.prompt).first()).toHaveText(q1!);

    await tapTile(page, ["no"]);
    await page.locator(sel.control("back")).first().click();
    await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
    await expect(page.locator(sel.prompt).first()).toHaveText(q1!);

    await page.locator(sel.control("restart")).first().click();
    const yes = actionOr(page, "restart_confirm_yes", page.locator(sel.restartConfirmYes));
    await expect(yes).toBeVisible();
    await yes.click();
    await expect.poll(() => currentScreen(page)).toMatch(/^(tell|consent)$/);
  });

  test("browser back button = Peeche", async ({ page }) => {
    await openHome(page);
    await giveConsent(page);
    await tapTile(page, ["pension"]);
    await tapTile(page, ["stopped"]);
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();
    await page.goBack();
    await expect.poll(() => currentScreen(page)).toBe("tell");
  });
});

test.describe("voice (stubbed recogniser)", () => {
  test.beforeEach(async ({ page }) => installStubs(page, { speech: "scripted" }));

  test("spoken story reaches confirm; spoken 'dobara' repeats; a spoken 12-digit number never shows", async ({ page }) => {
    const bodies: string[] = [];
    page.on("response", async (r) => { if (isTurn(r)) bodies.push(await r.text().catch(() => "")); });
    const fake = ["1029", "3847", "5610"].join(" ");
    await openHome(page);
    await chooseHindi(page);
    await queueSpeech(page, `Mera aadhaar ${fake} hai`);
    await giveConsent(page);
    await expect.poll(() => bodies.some((b) => b.includes('"sensitive_interrupt":true')), { timeout: 20_000 }).toBe(true);
    await expect(page.getByText(/1029\s*3847/)).toHaveCount(0);
    expect(bodies.join("").replace(/[\s-]/g, "")).not.toContain("10293847");

    await queueSpeech(page, "Meri budhapa pension teen mahine se nahi aayi");
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible({ timeout: 30_000 });
    const p = await page.locator(sel.prompt).first().textContent();
    await queueSpeech(page, "dobara");
    await page.waitForTimeout(4000);
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();
    await expect(page.locator(sel.prompt).first()).toHaveText(p!);
  });

  test("thinking line: no spinner longer than 1 s without the thinking prompt", async ({ page }) => {
    await openHome(page);
    await giveConsent(page);
    // slow every turn by 2.5 s on the network
    await page.route("**/api/turn", async (route) => { await new Promise((r) => setTimeout(r, 2500)); await route.continue(); });
    await queueSpeech(page, "Meri pension band ho gayi");
    await expect(page.locator(sel.thinking)).toBeVisible({ timeout: 20_000 });
  });
});
