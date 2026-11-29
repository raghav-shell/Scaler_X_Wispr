// (4) Mic denied → "Koi baat nahi, tasveer dabakar…" → tiles-only, and the session still completes (docs/08 S1, §11).
import { expect, test } from "@playwright/test";
import { giveConsent, openHome, tapTile, tilesUntilSlip } from "../support/flow";
import { sel } from "../support/selectors";
import { installStubs } from "../support/stubs";

test.use({ permissions: [] });
test.beforeEach(async ({ page }) => installStubs(page, { speech: "denied" }));

test("mic denied: switches to tiles-only and completes G1 by tiles", async ({ page }) => {
  await openHome(page);
  await giveConsent(page);
  await expect(page.locator(sel.inputMode).first()).toHaveAttribute("data-input-mode", "tiles-only", { timeout: 15_000 });
  await tapTile(page, ["pension", "scheme.pension_unknown", "scheme.pension_oldage"]);
  await tapTile(page, ["stopped", "symptom.stopped"]);
  await tilesUntilSlip(page, ["finger", "no"]);
  await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
});
