// F25 "Practice what to say" pacing (docs/02 F25, DECISIONS #71). Pure: no imports, no DOM,
// so `node --test` can run it directly (frontend/tests/practice.test.mjs).

export const PRACTICE = {
  /** speechSynthesis rate for practice lines (normal speech uses 0.9). */
  synthRate: 0.8,
  /** playbackRate for any normal-speed clip / TTS buffer played as practice (pre-rendered ask_slow is already slow). */
  clipPlaybackRate: 0.85,
  /** Pause after each phrase so the person can repeat it aloud. */
  pauseMs: 1200,
  /** A phrase longer than this many words is cut into even chunks. */
  maxWords: 7,
  /** Judge demo speed (DECISIONS #71: demos play at 1.5×). */
  demoRate: 1.5,
  /**
   * Web Audio buffers have no pitch correction: above this, voices sound sped-up/chipmunk,
   * so buffer playback is capped here while speechSynthesis and pauses use the full rate.
   */
  maxBufferRate: 1.25,
} as const;

// Phrase breaks: comma, semicolon, colon, full stop, ?, !, Devanagari danda/double danda,
// full-width comma. Only when followed by whitespace or the end, so "1.5", "PM-KISAN" or
// "e-KYC" never split. Kannada uses the same Latin punctuation (and sometimes the danda).
const BREAK = /([,;:.?!।॥，])(?=\s|$)/u;

function words(s: string): string[] {
  return s.split(/\s+/).filter(Boolean);
}

function chunk(phrase: string, maxWords: number): string[] {
  const w = words(phrase);
  if (w.length <= maxWords) return [phrase];
  const n = Math.ceil(w.length / maxWords);
  const size = Math.ceil(w.length / n);
  const out: string[] = [];
  for (let i = 0; i < w.length; i += size) out.push(w.slice(i, i + size).join(" "));
  return out;
}

/**
 * Split the counter sentence into short phrases to rehearse one by one.
 * - breaks at Hindi/Kannada/Latin punctuation (kept on the phrase, so TTS pauses naturally);
 * - a one-word phrase ("Ji,") is joined to the next one;
 * - phrases longer than `maxWords` are cut into even chunks;
 * - whitespace collapsed; empty input → [].
 */
export function splitPhrases(text: string, maxWords: number = PRACTICE.maxWords): string[] {
  const clean = (text ?? "").replace(/\s+/g, " ").trim();
  if (!clean) return [];
  const raw: string[] = [];
  let cur = "";
  for (const piece of clean.split(BREAK)) {
    if (BREAK.test(piece) && piece.length === 1) {
      cur += piece;
      raw.push(cur.trim());
      cur = "";
    } else cur += piece;
  }
  if (cur.trim()) raw.push(cur.trim());
  const parts = raw.filter((p) => /[\p{L}\p{N}]/u.test(p));
  const merged: string[] = [];
  for (let i = 0; i < parts.length; i++) {
    if (words(parts[i]).length === 1 && i < parts.length - 1) {
      parts[i + 1] = `${parts[i]} ${parts[i + 1]}`;
      continue;
    }
    merged.push(parts[i]);
  }
  return merged.flatMap((p) => chunk(p, maxWords));
}

/** Pause after a phrase, shortened by the demo rate (never below 300 ms). */
export function phrasePauseMs(rate: number = 1, base: number = PRACTICE.pauseMs): number {
  const r = rate > 0 ? rate : 1;
  return Math.max(300, Math.round(base / r));
}

/** Which phrase indexes to play: all from `from`, or just `only` (the replay of one phrase). */
export function phraseOrder(count: number, opts: { from?: number; only?: number } = {}): number[] {
  if (count <= 0) return [];
  if (opts.only !== undefined) return opts.only >= 0 && opts.only < count ? [opts.only] : [];
  const from = Math.min(Math.max(0, opts.from ?? 0), count);
  return Array.from({ length: count - from }, (_, i) => from + i);
}

/** Buffer playbackRate for a play: practice slow-down × demo speed, capped (no pitch correction). */
export function bufferRate(rate: number, practice: boolean): number {
  const r = (rate > 0 ? rate : 1) * (practice ? PRACTICE.clipPlaybackRate : 1);
  return Math.min(PRACTICE.maxBufferRate, Math.max(0.5, Math.round(r * 100) / 100));
}

/** speechSynthesis rate: 0.9 normal, 0.8 practice, × demo speed (browser range 0.1–10; keep ≤2). */
export function synthRate(rate: number, practice: boolean): number {
  const base = practice ? PRACTICE.synthRate : 0.9;
  return Math.min(2, Math.max(0.5, Math.round(base * (rate > 0 ? rate : 1) * 100) / 100));
}
