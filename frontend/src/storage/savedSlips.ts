// Saved slips live on the device only (CLAUDE.md §4), in IndexedDB via idb-keyval.
// Every call is wrapped in try/catch: private mode / disabled storage falls back to memory.
// We store the content (slip HTML, escalation text, explanation), not just URLs, because
// server sessions expire after 24 h.
import { get, set } from "idb-keyval";
import type { Decision, Explanation } from "../api/client";

/** Next-likely cause with its counter question (Decision.alternatives item). */
export type Alternative = NonNullable<Decision["alternatives"]>[number];

export interface SavedSlip {
  id: string;
  ref: string | null;
  causeId: string;
  titleHi: string;
  titleEn: string;
  /** Kannada title (kn sessions, F19); absent on slips saved before it existed. */
  titleKn?: string | null;
  savedAt: string; // ISO
  explanation: Explanation;
  slipHtml: string | null;
  escalationText: string | null;
  /** Next likely causes (check_* questions) for "Did it work? → Nahi"; absent on older slips. */
  alternatives?: Alternative[];
  outcome: "resolved" | "not_resolved" | "not_visited" | null;
}

const KEY = "saved-slips-v1";
let memory: SavedSlip[] = [];
let storageOk = true;

export function storageAvailable(): boolean {
  return storageOk;
}

export async function listSlips(): Promise<SavedSlip[]> {
  try {
    const v = (await get<SavedSlip[]>(KEY)) ?? [];
    memory = v;
    return [...v].sort((a, b) => b.savedAt.localeCompare(a.savedAt));
  } catch {
    storageOk = false;
    return [...memory];
  }
}

async function write(list: SavedSlip[]): Promise<boolean> {
  memory = list;
  try {
    await set(KEY, list);
    return true;
  } catch {
    storageOk = false;
    return false;
  }
}

/** Upsert by id. Returns false if it could only be kept in memory. */
export async function saveSlip(slip: SavedSlip): Promise<boolean> {
  const list = (await listSlips()).filter((s) => s.id !== slip.id);
  list.push(slip);
  return write(list);
}

export async function updateOutcome(id: string, outcome: SavedSlip["outcome"]): Promise<void> {
  const list = await listSlips();
  await write(list.map((s) => (s.id === id ? { ...s, outcome } : s)));
}

export async function deleteSlip(id: string): Promise<void> {
  const list = await listSlips();
  await write(list.filter((s) => s.id !== id));
}
