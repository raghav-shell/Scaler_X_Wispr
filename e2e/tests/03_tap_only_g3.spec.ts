// (3) Tap-only G3: no speech recognition at all → tiles-only; gas → full price → not authenticated → slip.
import { expect, test } from "@playwright/test";
import { giveConsent, isTurn, openHome, tapTile } from "../support/flow";
import { sel } from "../support/selectors";
import { installStubs } from "../support/stubs";

test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

test("G3 by tiles only ends on the LPG_NOT_AUTHENTICATED slip in ≤6 turns after consent", async ({ page }) => {
  const turns: any[] = [];
  page.on("response", async (r) => {
    if (isTurn(r) && r.ok()) turns.push(await r.json().catch(() => null));
  });
  await openHome(page);
  await giveConsent(page);
  await tapTile(page, ["lpg", "gas", "scheme.lpg"]);
  await tapTile(page, ["lpg_full_price", "symptom.lpg_full_price"]);
  // mirror backend scenario G3_tap: confirm yes → lpg_auth_done no → make_slip
  await expect(page.locator(sel.screenNamed("confirm"))).toBeVisible();
  await tapTile(page, ["yes"]);
  await expect(page.locator(sel.screenNamed("question"))).toBeVisible();
  await tapTile(page, ["lpg_auth_done.no", "no"]);
  await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
  await tapTile(page, ["make_slip"]);
  await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
  const decided = turns.find((t) => t?.decision);
  expect(decided?.decision?.cause_id).toBe("LPG_NOT_AUTHENTICATED");
  const idx = turns.indexOf(decided); // turns[0] is the consent tap
  expect(idx, "user turns after consent to the decision").toBeLessThanOrEqual(6);
});
