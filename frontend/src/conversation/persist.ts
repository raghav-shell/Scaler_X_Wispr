// sessionStorage persistence for resume (docs/03 §3.4, docs/08 S0).
// Holds the session id and the client's own sent requests (for replay after a server
// restart). Privacy: text is stored only in its redacted form, and any digit run of 4+ is
// masked again here as a second line of defence (CLAUDE.md §4). Never raw audio.
import type { DemoTurn } from "../api/client";
import type { Lang } from "../i18n";

export interface StoredRequest extends DemoTurn {
  turn_id: string;
  /** control=switch_lang only: the language chosen (TurnRequest.lang_target). */
  lang_target?: Lang | null;
}

export interface Persisted {
  v: 1;
  sessionId: string | null;
  lang: Lang;
  helper: boolean;
  tester: string | null;
  demoScriptId: string | null;
  seq: number;
  requests: StoredRequest[];
  micExplained: boolean;
}

const KEY = "hs.conversation.v1";

export function maskDigits(text: string | null | undefined): string | null {
  if (text == null) return null;
  return text.replace(/\d[\d\s-]{2,}\d/g, (m) => (m.replace(/\D/g, "").length >= 4 ? "XXXX" : m));
}

/**
 * For showing what was heard: a run of 9+ digits (Aadhaar / account / mobile, spaces or dashes
 * allowed, words like "aur" between groups too) shows only its last 4 digits. Short numbers
 * ("3 mahine", "2000") stay readable. The server redacts properly; this covers the moment
 * before its reply (and a turn lost to the network).
 */
export function maskForDisplay(text: string): string {
  return text.replace(/\d(?:[\d\s\-.]|\s(?:aur|and|phir|और|फिर)\s)*\d/gi, (m) => {
    const d = m.replace(/\D/g, "");
    return d.length >= 9 ? `XXXX ${d.slice(-4)}` : m;
  });
}

export function loadPersisted(): Persisted | null {
  try {
    const raw = sessionStorage.getItem(KEY);
    if (!raw) return null;
    const p = JSON.parse(raw) as Persisted;
    return p && p.v === 1 ? p : null;
  } catch {
    return null;
  }
}

export function savePersisted(p: Persisted): void {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(p));
  } catch {
    /* storage full or disabled: resume just won't work */
  }
}

export function clearPersisted(): void {
  try {
    sessionStorage.removeItem(KEY);
  } catch {
    /* ignore */
  }
}

/** `?tester=T3` → "T3" (letters, digits, - and _ only; no names). */
export function testerTagFromUrl(): string | null {
  try {
    const v = new URLSearchParams(window.location.search).get("tester");
    if (!v) return null;
    const clean = v.replace(/[^A-Za-z0-9_-]/g, "").slice(0, 16);
    return clean || null;
  } catch {
    return null;
  }
}
