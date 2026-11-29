// docs/08 §11.5: spoken "dobara" / "wapas" / "shuru se" work in every listening state.
// 08_checklist covers confirm; backend scenarios cover confirm/question/explanation. This spec
// covers the tell and status-text screens in the browser, plus the Kannada equivalents from
// lexicon.yaml (ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ / ಹಿಂದೆ / ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ) on tell and a question.
import { expect, test, type Page } from "@playwright/test";
import { giveConsent, isTurn, openHome, tapTile } from "../support/flow";
import { currentScreen, sel } from "../support/selectors";
import { installStubs, queueSpeech } from "../support/stubs";

test.beforeEach(async ({ page }) => installStubs(page, { speech: "scripted" }));

/** Queue one utterance and return the /api/turn response it produces. */
async function say(page: Page, text: string): Promise<any> {
  const resp = page.waitForResponse((r) => isTurn(r) && (r.request().postDataJSON()?.text ?? "") === text, { timeout: 40_000 });
  await queueSpeech(page, text);
  return (await resp).json();
}

const promptKey = (r: any) => r?.prompt?.key as string | undefined;

test("tell screen: spoken dobara repeats, wapas is harmless, shuru se gives a clean tell", async ({ page }) => {
  const first = page.waitForResponse((r) => isTurn(r));
  await openHome(page);
  await giveConsent(page);
  const tell = await (await first).json(); // the consent tap's answer: the tell prompt
  await expect(page.locator(sel.screenNamed("tell"))).toBeVisible();

  const rep = await say(page, "dobara");
  expect(rep.screen).toBe("tell");
  expect(promptKey(rep)).toBe(promptKey(tell));

  const back = await say(page, "wapas");
  expect(back.screen).toMatch(/^(tell|consent)$/);

  if ((await currentScreen(page)) === "consent") await giveConsent(page);
  const story = await say(page, "Meri pension band ho gayi");
  expect(story.screen).toBe("confirm");
  await tapTile(page, ["yes"]);
  await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
  const restart = await say(page, "shuru se");
  expect(restart.screen).toMatch(/^(tell|consent)$/);
  // a clean tell offers the scheme tiles again (nothing kept from the old story)
  if (restart.screen === "tell") expect((restart.options ?? []).map((o: any) => o.id)).toContain("scheme.pension");
});

test("status-text screen (helper): spoken dobara repeats, wapas returns to confirm, shuru se restarts", async ({ page }) => {
  await openHome(page);
  await page.locator(sel.action("helper")).first().click();
  await giveConsent(page);
  const story = await say(page, "Inka kisan samman nidhi ka paisa nahi aaya");
  expect(story.screen).toBe("confirm");
  await tapTile(page, ["yes"]);
  await expect(page.locator(sel.screenNamed("status_text"))).toBeVisible();
  const statusKey = await page.locator(sel.prompt).first().textContent();

  const rep = await say(page, "dobara");
  expect(rep.screen).toBe("status_text");
  await expect(page.locator(sel.prompt).first()).toHaveText(statusKey!);

  const back = await say(page, "wapas");
  expect(back.screen).toBe("confirm");
  await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();

  await tapTile(page, ["yes"]);
  await expect(page.locator(sel.screenNamed("status_text"))).toBeVisible();
  const restart = await say(page, "shuru se");
  expect(restart.screen).toMatch(/^(tell|consent)$/);
  // a clean tell offers the scheme tiles again (nothing kept from the old story)
  if (restart.screen === "tell") expect((restart.options ?? []).map((o: any) => o.id)).toContain("scheme.pension");
});

test("Kannada: ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ repeats on tell, ಹಿಂದೆ undoes a question answer, ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ restarts", async ({ page }) => {
  await openHome(page);
  await expect(page.locator(sel.screenNamed("consent"))).toBeVisible({ timeout: 15_000 });
  await Promise.all([page.waitForResponse(isTurn), page.locator('[data-lang="kn"]').first().click()]);
  const first = page.waitForResponse((r) => isTurn(r));
  await giveConsent(page);
  const tell = await (await first).json();
  expect(tell.lang).toBe("kn");

  const rep = await say(page, "ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ");
  expect(rep.screen).toBe("tell");
  expect(promptKey(rep)).toBe(promptKey(tell));

  const story = await say(page, "ನನ್ನ ವೃದ್ಧಾಪ್ಯ ವೇತನ ಮೂರು ತಿಂಗಳಿಂದ ಬಂದಿಲ್ಲ");
  expect(story.screen).toBe("confirm");
  await tapTile(page, ["yes"]);
  await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
  const q1 = await page.locator(sel.prompt).first().textContent();
  const a1 = await say(page, "ನನ್ನದು ಮಾತ್ರ");
  expect(a1.screen).toBe("question");
  await expect(page.locator(sel.prompt).first()).not.toHaveText(q1!);

  const back = await say(page, "ಹಿಂದೆ");
  expect(back.screen).toBe("question");
  await expect(page.locator(sel.prompt).first()).toHaveText(q1!);

  const restart = await say(page, "ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ");
  expect(restart.screen).toMatch(/^(tell|consent)$/);
  expect(restart.lang).toBe("kn");
});
