// Shared flow helpers. Flows follow docs/08 §4 (S0 → S1 consent → S2 tell → S3 confirm → S4 → S6 → S7).
import { expect, type Page } from "@playwright/test";
import { currentScreen, resolveTile, sel, tileIds, tileLocator } from "./selectors";
import { readFileSync } from "node:fs";
import { join } from "node:path";

export const brand = JSON.parse(readFileSync(join(__dirname, "..", "..", "shared", "brand.json"), "utf-8")) as {
  productName: string;
  productNameHi: string;
};

export const isTurn = (r: { url(): string; request(): { method(): string } }) =>
  r.url().includes("/api/turn") && r.request().method() === "POST";

export async function openHome(page: Page): Promise<void> {
  await page.goto("/");
  await expect(page.locator(sel.screen).first()).toBeVisible({ timeout: 15_000 });
}

/** The app starts in English (DECISIONS #82); Hindi-speaker flows pick हिंदी on the consent card first. */
export async function chooseHindi(page: Page): Promise<void> {
  const hi = page.locator('[data-lang="hi"]').first();
  await hi.click();
  await expect(hi).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(sel.screenNamed("consent"))).toBeVisible({ timeout: 15_000 });
}

/** From Home, reach the consent screen and tap "Haan" (also the audio-unlock tap). */
export async function giveConsent(page: Page): Promise<void> {
  if ((await currentScreen(page)) !== "consent") {
    const start = page.locator(sel.action("start")).first();
    if (await start.count()) await start.click();
  }
  await expect(page.locator(sel.screenNamed("consent"))).toBeVisible({ timeout: 15_000 });
  await tapTile(page, ["yes", "consent_yes", "haan"]);
  await expect(page.locator(sel.screenNamed("consent"))).toHaveCount(0, { timeout: 15_000 });
}

/** Wait for a visible tile matching one of the tokens, click it and wait for the /api/turn answer. */
export async function tapTile(page: Page, tokens: string[], opts: { waitTurn?: boolean; timeout?: number } = {}): Promise<string> {
  const deadline = Date.now() + (opts.timeout ?? 15_000);
  let id: string | null = null;
  let ids: string[] = [];
  while (Date.now() < deadline) {
    ids = await tileIds(page);
    id = resolveTile(tokens, ids);
    if (id) break;
    await page.waitForTimeout(200);
  }
  if (!id) throw new Error(`no tile matching ${JSON.stringify(tokens)}; visible tiles: ${JSON.stringify(ids)}`);
  const loc = tileLocator(page, id);
  if (opts.waitTurn === false) {
    await loc.click();
  } else {
    await Promise.all([page.waitForResponse(isTurn, { timeout: 15_000 }), loc.click()]);
  }
  return id;
}

/**
 * Finish the flow by tiles only, from wherever it is, until the slip screen.
 * `prefer` lists tokens tried first on question screens (e.g. ["finger","no"]).
 */
export async function tilesUntilSlip(page: Page, prefer: string[] = [], maxSteps = 14): Promise<string[]> {
  const seen: string[] = [];
  for (let i = 0; i < maxSteps; i++) {
    const screen = await currentScreen(page);
    seen.push(screen ?? "?");
    if (screen === "slip") return seen;
    if (screen === "confirm") await tapTile(page, ["yes", "haan"]);
    else if (screen === "question") await tapTile(page, [...prefer, "unknown", "no"]);
    else if (screen === "status_text") await tapTile(page, ["no", "nahi", "skip"]);
    else if (screen === "explanation") await tapTile(page, ["slip", "parchi", "make_slip", "yes"]);
    else throw new Error(`tilesUntilSlip: unexpected screen ${screen} (seen ${seen.join(" → ")})`);
    await page.waitForTimeout(150);
  }
  throw new Error(`slip not reached in ${maxSteps} steps: ${seen.join(" → ")}`);
}

export async function expectNoHorizontalScroll(page: Page): Promise<void> {
  const { sw, cw } = await page.evaluate(() => ({
    sw: document.documentElement.scrollWidth,
    cw: document.documentElement.clientWidth,
  }));
  expect(sw, `horizontal overflow: scrollWidth ${sw} > clientWidth ${cw}`).toBeLessThanOrEqual(cw);
}

export async function sessionId(page: Page): Promise<string | null> {
  return page.evaluate(() => {
    for (let i = 0; i < sessionStorage.length; i++) {
      const k = sessionStorage.key(i)!;
      const v = sessionStorage.getItem(k) ?? "";
      if (/session/i.test(k)) {
        try {
          const j = JSON.parse(v);
          if (typeof j === "string") return j;
          if (j && typeof j.session_id === "string") return j.session_id;
          if (j && typeof j.id === "string") return j.id;
        } catch {
          return v;
        }
      }
    }
    return null;
  });
}
