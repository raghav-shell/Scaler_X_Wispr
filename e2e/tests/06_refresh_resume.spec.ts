// (6) Refreshing the page on any screen resumes the same screen (docs/08 S0 resume, §11).
import { expect, test } from "@playwright/test";
import { giveConsent, openHome, tapTile } from "../support/flow";
import { currentScreen, sel } from "../support/selectors";
import { installStubs } from "../support/stubs";

test.beforeEach(async ({ page }) => installStubs(page, { speech: "absent" }));

async function reloadSame(page: import("@playwright/test").Page) {
  const before = await currentScreen(page);
  const prompt = await page.locator(sel.prompt).first().textContent().catch(() => null);
  await page.reload();
  await expect(page.locator(sel.screenNamed(before!))).toBeVisible({ timeout: 15_000 });
  if (prompt) await expect(page.locator(sel.prompt).first()).toHaveText(prompt);
  return before;
}

test("refresh on tell, confirm, question, explanation and slip resumes the same screen", async ({ page }) => {
  await openHome(page);
  await giveConsent(page);
  expect(await reloadSame(page)).toBe("tell");
  await tapTile(page, ["pension"]);
  await tapTile(page, ["stopped"]);
  expect(await reloadSame(page)).toBe("confirm");
  await tapTile(page, ["yes", "haan"]);
  expect(await reloadSame(page)).toBe("question");
  // others_affected = yes → state-side decision, the shortest way to the explanation
  await tapTile(page, ["yes"]);
  await expect(page.locator(sel.screenNamed("explanation"))).toBeVisible();
  expect(await reloadSame(page)).toBe("explanation");
  await tapTile(page, ["slip", "parchi", "make_slip", "yes"]);
  await expect(page.locator(sel.screenNamed("slip"))).toBeVisible();
  expect(await reloadSame(page)).toBe("slip");
});
