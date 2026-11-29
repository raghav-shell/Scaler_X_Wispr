// ALL e2e selectors live here. Proposed hook contract for interface-engineer (QA report):
//   [data-screen="<TurnResponse.screen>"]  root of the current screen; "home" and "demo_picker" for client-only screens
//   [data-tile-id="<Tile.id>"]             every answer tile (exactly the server's tile id)
//   [data-control="<Control>"]             global controls bar buttons (repeat/back/restart/switch_lang)
//   [data-action="<name>"]                 big actions: start, pdf, print, photo, share, save, form, practice, retry, try_live
//   [data-demo-id="G1"]                    demo picker cards;  [data-testid="demo-link"] the "60-second demo" link
//   [data-testid="prompt-text"]            the shown app line;  [data-testid="network-status"] network banner
//   [data-testid="why-panel"]           "Why this answer?" panel;  [data-testid="thinking"] the spoken "Ek second…" indicator
//   [data-action="helper"]               "Madad kar rahe hain?" helper-mode link on Home
//   [data-testid="mic"]                    the mic button;  [data-input-mode="webspeech|recorder|tiles-only"] on <body> or app root
import type { Locator, Page } from "@playwright/test";

export const sel = {
  screen: "[data-screen]",
  screenNamed: (name: string) => `[data-screen="${name}"]`,
  // interface-engineer ships data-tile (Tile.tsx, Consent.tsx); data-tile-id also accepted
  tile: "[data-tile-id], [data-tile]",
  tileId: (id: string) => `[data-tile-id="${id}"], [data-tile="${id}"]`,
  control: (c: string) => `[data-control="${c}"]`,
  action: (a: string) => `[data-action="${a}"]`,
  demoButton: '[data-testid="demo-link"]', // shipped by interface-engineer (Consent.tsx)
  // restart asks first (prompt restart_confirm, docs/08); the dialog has role=alertdialog, "yes" is its first button
  restartConfirmYes: '[role="alertdialog"] button >> nth=0',
  demoCard: (id: string) => `[data-demo="${id}"], [data-demo-id="${id}"]`,
  bankForm: '[data-testid="bank-form"]',
  prompt: '[data-testid="prompt-text"]',
  network: '[data-testid="network-status"]',
  mic: '[data-testid="mic"]',
  inputMode: "[data-input-mode]",
  why: '[data-testid="why-panel"]',
  thinking: '[data-testid="thinking"]',
};

/**
 * Prefer the data-action hook (interface-engineer, DECISIONS #71: saved, providers, escalation,
 * outcome_yes/outcome_no/outcome_not_visited, restart_confirm_yes); fall back to the old text/role
 * locator until the hook ships. Once every hook is live, drop the fallbacks.
 */
export function actionOr(page: Page, action: string, fallback: Locator): Locator {
  return page.locator(`[data-action="${action}"]`).or(fallback).first();
}

export async function currentScreen(page: Page): Promise<string | null> {
  const loc = page.locator(sel.screen).first();
  if ((await loc.count()) === 0) return null;
  return loc.getAttribute("data-screen");
}

/** Visible tile ids on the page, in DOM order. */
export async function tileIds(page: Page): Promise<string[]> {
  return page.locator(sel.tile).filter({ visible: true }).evaluateAll((els) => els.map((e) => e.getAttribute("data-tile-id") ?? e.getAttribute("data-tile") ?? ""));
}

/** Same resolution as backend/tests/test_scenarios.py: exact → ".tok" suffix → id segment → substring. */
export function resolveTile(tokens: string[], ids: string[]): string | null {
  const matchers = [
    (t: string, i: string) => i === t,
    (t: string, i: string) => i.endsWith("." + t),
    (t: string, i: string) => i.split(".").includes(t),
    (t: string, i: string) => i.includes(t),
  ];
  for (const m of matchers) for (const t of tokens) for (const i of ids) if (m(t, i)) return i;
  return null;
}

export function tileLocator(page: Page, id: string): Locator {
  return page.locator(sel.tileId(id)).first();
}
