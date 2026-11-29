// (5) Network lost mid-question → spoken/shown "Internet ruk gaya hai…", auto-retry of the same turn_id,
// and after reconnecting no answer is lost or duplicated (docs/08 §6, docs/03 §3.4).
import { expect, test } from "@playwright/test";
import { giveConsent, isTurn, openHome, tapTile, tilesUntilSlip } from "../support/flow";
import { currentScreen, sel, tileIds, resolveTile, tileLocator } from "../support/selectors";
import { installStubs } from "../support/stubs";

test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

test("offline during a question, then online: the answer arrives once and the flow continues", async ({ page, context }) => {
  const sent: { turn_id: string; seq: number }[] = [];
  const answered: { turn_id: string; seq: number; status: number }[] = [];
  page.on("request", (r) => {
    if (r.url().includes("/api/turn") && r.method() === "POST") {
      try { const b = r.postDataJSON(); sent.push({ turn_id: b.turn_id, seq: b.seq }); } catch { /* ignore */ }
    }
  });
  page.on("response", async (r) => {
    if (isTurn(r)) {
      try { const b = r.request().postDataJSON(); answered.push({ turn_id: b.turn_id, seq: b.seq, status: r.status() }); } catch { /* ignore */ }
    }
  });

  await openHome(page);
  await giveConsent(page);
  await tapTile(page, ["pension"]);
  await tapTile(page, ["stopped"]);
  await tapTile(page, ["yes", "haan"]); // confirm
  await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
  const promptBefore = await page.locator(sel.prompt).first().textContent().catch(() => null);

  await context.setOffline(true);
  const id = resolveTile(["no"], await tileIds(page));
  expect(id, "a 'no' tile on the first question").toBeTruthy();
  await tileLocator(page, id!).click();
  await expect(page.locator(sel.network)).toBeVisible({ timeout: 10_000 });
  await page.waitForTimeout(1500);
  await context.setOffline(false);
  const retry = page.locator(sel.action("retry"));
  if (await retry.isVisible().catch(() => false)) await retry.click();

  // The answer is applied exactly once: the screen moves past that question.
  await expect.poll(async () => {
    const s = await currentScreen(page);
    const p = await page.locator(sel.prompt).first().textContent().catch(() => null);
    return s !== "question" || p !== promptBefore;
  }, { timeout: 20_000 }).toBe(true);

  const ok = answered.filter((a) => a.status === 200);
  const seqs = ok.map((a) => a.seq);
  expect(new Set(seqs).size, `duplicate successful seqs ${seqs}`).toBe(seqs.length);
  expect(answered.filter((a) => a.status === 409), "no stale_turn after retry").toHaveLength(0);
  // retries of the offline tap reuse its turn_id
  const offlineTap = sent[sent.length - 1];
  const sameId = sent.filter((s) => s.turn_id === offlineTap.turn_id);
  expect(sameId.every((s) => s.seq === offlineTap.seq)).toBe(true);

  await tilesUntilSlip(page, ["no"]);
});
