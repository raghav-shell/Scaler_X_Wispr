// Feature-audit walks (qa-evaluator, Phase 3; docs/submission/feature_audit.md).
// Each test asserts behaviour the audit marks DONE and was previously untested in the browser:
// helper mode + typed status text, two-problem queue, contradiction, saved slip + "Did it work?",
// demo with "Simulate mishearing", Providers/stats, Practice button, bank form + escalation letter,
// silence → repeat once → "tap the mic", low-confidence re-ask. 360×800 screenshots go to
// e2e/artifacts/audit/ (gitignored).
import { expect, test, type Page } from "@playwright/test";
import { chooseHindi, expectNoHorizontalScroll, giveConsent, isTurn, openHome, tapTile } from "../support/flow";
import { actionOr, currentScreen, sel, tileIds } from "../support/selectors";
import { installStubs, queueSpeech } from "../support/stubs";
import { join } from "node:path";

const OUT = join(__dirname, "..", "artifacts", "audit");

async function shot(page: Page, name: string) {
  await page.waitForTimeout(250);
  await expectNoHorizontalScroll(page);
  await page.screenshot({ path: join(OUT, `${name}.png`), fullPage: true });
}

/** Collect every /api/turn JSON response on the page. */
function recordTurns(page: Page): any[] {
  const out: any[] = [];
  page.on("response", async (r) => {
    if (isTurn(r) && r.ok()) out.push(await r.json().catch(() => null));
  });
  return out;
}

const decidedCause = (turns: any[]) => turns.filter((t) => t?.decision).map((t) => t.decision.cause_id);

/** Stay under the 60 turns/min/IP limit across the suite (docs/03 §12). */
test.beforeEach(async () => {
  await new Promise((r) => setTimeout(r, 1500));
});

test.describe("tiles only", () => {
  test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

  test("helper mode: typed story, status text offered after confirm, typed status decodes to PMK_EKYC_PENDING, helper footer on slip", async ({ page, request }) => {
    const turns = recordTurns(page);
    await openHome(page);
    await page.locator(sel.action("helper")).first().click();
    await giveConsent(page);
    await expect(page.locator(sel.screenNamed("tell"))).toBeVisible();
    await expect(page.locator("#typebox"), "helpers may type (docs/08 §7)").toBeVisible();
    await page.locator("#typebox").fill("Inka PM Kisan ka paisa nahi aaya");
    await Promise.all([page.waitForResponse(isTurn), page.locator("form button[type=submit]").click()]);
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();
    await shot(page, "helper_confirm");
    await tapTile(page, ["yes"]);
    await expect(page.locator(sel.screenNamed("status_text")), "S4b offered right after confirm in helper mode").toBeVisible();
    await page.locator("#typebox").fill("e-KYC Status: No");
    await Promise.all([page.waitForResponse(isTurn), page.locator("form button[type=submit]").click()]);
    for (let i = 0; i < 4 && (await currentScreen(page)) !== "explanation"; i++) {
      await tapTile(page, ["unknown", "no"]);
    }
    await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
    expect(decidedCause(turns)).toContain("PMK_EKYC_PENDING");
    await expect(page.locator(sel.why).first(), "Why panel visible by default for helpers").toBeVisible();
    await shot(page, "helper_explanation");
    await tapTile(page, ["make_slip"]);
    await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
    const sid = turns.find((t) => t?.session_id)?.session_id;
    const html = await (await request.get(`/api/case/${sid}/slip.html`)).text();
    expect(html, "slip footer names the helper type (docs/02 §9)").toMatch(/Prepared with help of/i);
  });

  test("saved slip → 'Did it work?' → Nahi shows the escalation letter and the outcome is counted in /api/stats", async ({ page, request }) => {
    const before = await (await request.get("/api/stats")).json();
    const turns = recordTurns(page);
    await openHome(page);
    await giveConsent(page);
    await tapTile(page, ["pension"]);
    await tapTile(page, ["stopped"]);
    await tapTile(page, ["yes"]);
    await tapTile(page, ["others_affected.yes", "yes"]); // G2: whole village → state-side
    for (let i = 0; i < 3 && (await currentScreen(page)) !== "explanation"; i++) await tapTile(page, ["yes"]);
    await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
    expect(decidedCause(turns)).toContain("STATE_SIDE_BLOCK");
    await tapTile(page, ["make_slip"]);
    await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
    // escalation letter section exists on state-side slips and its text downloads
    const sid = turns.find((t) => t?.session_id)?.session_id;
    const esc = await request.get(`/api/case/${sid}/escalation.txt`);
    expect(esc.status()).toBe(200);
    expect((await esc.text()).length).toBeGreaterThan(100);
    const saveBtn = page.locator(sel.action("save"));
    const label0 = (await saveBtn.textContent()) ?? "";
    await saveBtn.click();
    await expect(saveBtn, "button flips to the 'saved' state").not.toHaveText(label0, { timeout: 10_000 });
    // back home, open saved slips
    // A refresh resumes the slip (docs/08 §6), so leave the session the way a returning user would: new tab.
    await page.evaluate(() => sessionStorage.clear());
    await page.goto("/");
    await expect(page.locator(sel.screen).first()).toBeVisible();
    const savedLink = actionOr(page, "saved", page.getByRole("button", { name: /सेव की हुई|saved slips/i }));
    await savedLink.click();
    await expect(page.locator(sel.screenNamed("saved"))).toBeVisible();
    await page.locator('[data-screen="saved"] li button').first().click();
    await shot(page, "saved_did_it_work");
    // the saved slip preview (srcDoc iframe) actually contains the slip
    const frameText = await page.frameLocator('[data-screen="saved"] iframe').locator("body").innerText();
    expect(frameText.length, "saved slip preview is not blank").toBeGreaterThan(200);
    const outcomeReq = page.waitForRequest((r) => r.url().includes("/api/outcome") && r.method() === "POST");
    await actionOr(page, "outcome_no", page.locator('[data-screen="saved"] .grid-cols-3 button').nth(1)).click(); // Nahi
    await outcomeReq;
    await expect(page.locator('[data-screen="saved"] pre'), "escalation letter shown after Nahi (S9)").toBeVisible();
    await shot(page, "saved_outcome_no");
    await expect
      .poll(async () => ((await (await request.get("/api/stats")).json()).outcomes?.not_resolved ?? 0))
      .toBeGreaterThan(before.outcomes?.not_resolved ?? 0);
  });

  test("G5 by tiles: bank form button opens a real consent-form PDF; explanation says the form is ready", async ({ page, request, context }) => {
    const turns = recordTurns(page);
    await openHome(page);
    await giveConsent(page);
    await tapTile(page, ["pension"]);
    await tapTile(page, ["never_started"]);
    await tapTile(page, ["yes"]);
    for (let i = 0; i < 5 && (await currentScreen(page)) !== "explanation"; i++) {
      const s = await currentScreen(page);
      if (s === "status_text") await tapTile(page, ["no"]);
      else await tapTile(page, ["bank_said.aadhaar", "aadhaar", "no"]);
    }
    await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
    expect(decidedCause(turns)).toContain("AADHAAR_NOT_SEEDED_NPCI");
    await expect(page.locator(sel.action("practice"))).toBeVisible();
    await shot(page, "g5_explanation");
    await tapTile(page, ["make_slip"]);
    await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
    await expect(page.locator(sel.bankForm)).toBeVisible();
    // Headless Chromium has no PDF viewer, so the new tab may stay blank; check the request it makes.
    const formReq = context.waitForEvent("request", { predicate: (r) => /consent_form\.(pdf|html)/.test(r.url()), timeout: 15_000 });
    await page.locator(sel.bankForm).click();
    const url = (await formReq).url().replace(/\.html$/, ".pdf");
    const pdf = await request.get(url);
    expect(pdf.status()).toBe(200);
    expect((await pdf.body()).subarray(0, 5).toString()).toBe("%PDF-");
    const last = turns.filter((t) => t?.form_url).pop();
    expect(last?.form_url).toBeTruthy();
    await shot(page, "g5_slip");
  });

  test("Practice button speaks the counter sentence", async ({ page }) => {
    await page.addInitScript(() => {
      const w = window as any;
      w.__spoken = [] as { text: string; lang: string }[];
      const synth = w.speechSynthesis;
      const orig = synth.speak.bind(synth);
      synth.speak = (u: any) => { w.__spoken.push({ text: u.text, lang: u.lang }); orig(u); };
      // the stubbed voice list holds plain objects; let the real setter accept them
      Object.defineProperty(SpeechSynthesisUtterance.prototype, "voice", { configurable: true, get() { return null; }, set() { /* stub */ } });
    });
    await openHome(page);
    await chooseHindi(page);
    await giveConsent(page);
    await tapTile(page, ["lpg", "gas"]);
    await tapTile(page, ["lpg_full_price"]);
    await tapTile(page, ["yes"]);
    await tapTile(page, ["lpg_auth_done.no", "no"]);
    await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
    await page.waitForTimeout(1500);
    const n0 = await page.evaluate(() => (window as any).__spoken.length);
    // With pre-rendered clips the slow practice clip plays (F25); without them, speechSynthesis speaks.
    let slowClip = false;
    page.on("request", (r) => { if (/ask_slow\.mp3|practice\.mp3/.test(r.url())) slowClip = true; });
    await page.locator(sel.action("practice")).click();
    await expect.poll(async () => slowClip || (await page.evaluate(() => (window as any).__spoken.length)) > n0).toBe(true);
    if (!slowClip) {
      const sayHi = await page.evaluate(() => (window as any).__spoken.at(-1).text as string);
      expect(sayHi.length).toBeGreaterThan(10);
    }
  });
});

test.describe("scripted speech", () => {
  test.beforeEach(async ({ page }) => installStubs(page, { speech: "scripted" }));

  test("two problems in one story: pension first, gas offered at 'Another problem?'", async ({ page }) => {
    const turns = recordTurns(page);
    await openHome(page);
    await queueSpeech(page, "Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi");
    await giveConsent(page);
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible({ timeout: 30_000 });
    const confirmTurn = turns.find((t) => t?.screen === "confirm");
    expect(JSON.stringify(confirmTurn?.prompt ?? {}), "multi_problem line before the confirm").toMatch(/multi_problem|पहले|pehle|first/i);
    await tapTile(page, ["yes"]);
    await tapTile(page, ["others_affected.yes", "yes"]);
    for (let i = 0; i < 3 && (await currentScreen(page)) !== "explanation"; i++) await tapTile(page, ["yes"]);
    await tapTile(page, ["make_slip"]);
    await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
    await shot(page, "two_problem_slip");
    await tapTile(page, ["another.yes"]);
    await expect.poll(() => currentScreen(page)).toMatch(/^(tell|confirm|choose)$/);
    expect(turns.some((t) => /lpg/.test(t?.queued_problem ?? "")), "gas queued as the second problem").toBe(true);
    // the queued scheme is pre-selected: the next screen offers the gas symptom tiles
    await expect.poll(() => tileIds(page)).toContain("symptom.lpg_full_price");
    await shot(page, "two_problem_second");
  });

  test("contradiction: 'never came' then 'used to come' → the contradiction question", async ({ page }) => {
    const turns = recordTurns(page);
    await openHome(page);
    await queueSpeech(page, "Meri pension kabhi nahi aayi");
    await giveConsent(page);
    await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible({ timeout: 30_000 });
    await queueSpeech(page, "haan");
    await expect(page.locator(sel.screenNamed("question"))).toBeVisible({ timeout: 30_000 });
    await queueSpeech(page, "Pehle to aati thi, ab band ho gayi");
    await expect.poll(() => turns.some((t) => t?.state === "contradiction"), { timeout: 30_000 }).toBe(true);
    await shot(page, "contradiction");
  });

  test("silence: no speech → prompt repeated once → 'tap the mic' hint", async ({ page }) => {
    test.setTimeout(60_000);
    await openHome(page);
    await giveConsent(page);
    await expect(page.locator(sel.screenNamed("tell"))).toBeVisible();
    // empty speech queue = silence; WebSpeechIn's 8 s no-speech timer runs twice, then hint_tap_mic
    await expect(page.getByText(/माइक दबाइए|Tap the mic/i).first()).toBeVisible({ timeout: 40_000 });
    const listens = await page.evaluate(() => (window as any).__e2eListenCount);
    expect(listens, "listened twice (prompt repeated once) before the hint").toBeGreaterThanOrEqual(2);
    await shot(page, "silence_tap_mic");
  });

  test("low ASR confidence → shorter re-ask (retry_1), then tiles", async ({ page }) => {
    const turns = recordTurns(page);
    await openHome(page);
    await queueSpeech(page, "pension ... aayi", 0.35);
    await giveConsent(page);
    await expect.poll(() => turns.some((t) => t?.prompt?.key === "retry_1"), { timeout: 30_000 }).toBe(true);
    await queueSpeech(page, "mmm pension", 0.4);
    await expect.poll(() => turns.some((t) => t?.prompt?.key === "retry_tiles"), { timeout: 30_000 }).toBe(true);
  });
});

test.describe("judge flow", () => {
  test.beforeEach(async ({ page }) => installStubs(page));

  test("demo G1 with 'Simulate mishearing' reaches the same cause; Try it live is offered", async ({ page }) => {
    test.setTimeout(150_000);
    const turns = recordTurns(page);
    await openHome(page);
    await page.locator(sel.demoButton).click();
    await expect(page.locator(sel.demoCard("G1"))).toBeVisible();
    await page.locator('[data-screen="demo_picker"] input[type=checkbox]').check();
    const t0 = Date.now();
    await page.locator(sel.demoCard("G1")).click();
    await expect(page.locator(sel.screenNamed("slip"))).toBeVisible({ timeout: 120_000 });
    test.info().annotations.push({ type: "demo_g1_misheard_seconds", description: String(Math.round((Date.now() - t0) / 1000)) });
    expect(decidedCause(turns)).toContain("PEN_BIOMETRIC_FAIL_VERIFICATION");
    expect(turns.some((t) => /retry|check\.|readback/.test(t?.prompt?.key ?? "")), "a recovery step happened").toBe(true);
    await expect(page.locator(sel.action("try_live"))).toBeVisible();
    await shot(page, "demo_g1_misheard_slip");
  });

  test("Providers screen shows keyless providers and live stats", async ({ page }) => {
    await openHome(page);
    await actionOr(page, "providers", page.getByRole("button", { name: /क्या चल रहा है|What is running|provider/i })).click();
    await expect(page.locator(sel.screenNamed("providers"))).toBeVisible();
    await expect(page.getByText(/SARVAM_API_KEY not set/)).toBeVisible();
    await expect(page.locator('[data-testid="stats"]')).toBeVisible();
    await expect(page.locator('[data-testid="stats"] dd').first()).toHaveText(/\d+/);
    await shot(page, "providers_stats");
  });
});
