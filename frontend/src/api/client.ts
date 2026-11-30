// Fetch wrapper for the API (docs/03 §3). Types come only from types.gen.ts.
// - every turn has a client turn_id; a network failure retries the SAME turn_id
//   (the server is idempotent by turn_id), up to 3 attempts in total;
// - non-2xx responses become ApiError carrying ErrorResponse.error (prompt_key → spoken line);
// - offline detection via navigator.onLine + online/offline events.
import type { components } from "./types.gen";

type S = components["schemas"];
export type TurnRequest = S["TurnRequest"];
export type TurnResponse = S["TurnResponse"];
export type SessionCreateRequest = S["SessionCreateRequest"];
export type Providers = S["Providers"];
export type Stats = S["Stats"];
export type DemoScriptInfo = S["DemoScriptInfo"];
export type OutcomeRequest = S["OutcomeRequest"];
export type ErrorDetail = S["ErrorDetail"];
export type Prompt = S["Prompt"];
export type Tile = S["Tile"];
export type Control = S["Control"];
export type Screen = S["Screen"];
export type Explanation = S["Explanation"];
export type Decision = S["Decision"];
export type RuleHit = S["RuleHit"];

/** A turn without the per-session ids (demo scripts, and what the UI hands to the conversation). */
export type DemoTurn = S["DemoTurn"];

export class ApiError extends Error {
  readonly status: number;
  readonly code: ErrorDetail["code"];
  readonly promptKey: string;
  readonly retryable: boolean;
  constructor(status: number, detail: ErrorDetail) {
    super(`${detail.code} (${status})`);
    this.status = status;
    this.code = detail.code;
    this.promptKey = detail.prompt_key;
    this.retryable = detail.retryable;
  }
}

/** The request never reached the server (offline, DNS, connection reset). */
export class NetworkError extends Error {
  constructor(message = "network") {
    super(message);
  }
}

export const MAX_ATTEMPTS = 3;

function isErrorDetail(x: unknown): x is ErrorDetail {
  if (!x || typeof x !== "object") return false;
  const d = x as Record<string, unknown>;
  return typeof d.code === "string" && typeof d.prompt_key === "string";
}

async function toApiError(res: Response): Promise<ApiError> {
  let body: unknown = null;
  try {
    body = await res.json();
  } catch {
    /* not JSON */
  }
  const err = (body as { error?: unknown } | null)?.error;
  if (isErrorDetail(err)) return new ApiError(res.status, err);
  const code: ErrorDetail["code"] =
    res.status === 404 ? "invalid_request" : res.status === 429 ? "rate_limited" : "internal";
  return new ApiError(res.status, { code, prompt_key: "error_generic", retryable: res.status >= 500 });
}

async function rawFetch(url: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(url, init);
  } catch (e) {
    if (e instanceof DOMException && e.name === "AbortError") throw e;
    throw new NetworkError(e instanceof Error ? e.message : "network");
  }
}

async function json<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await rawFetch(url, init);
  if (!res.ok) throw await toApiError(res);
  return (await res.json()) as T;
}

const post = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify(body),
});

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

export function newTurnId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  return `t-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

export interface RetryHooks {
  /** Called before each retry (attempt = 2, 3). */
  onRetry?: (attempt: number) => void;
}

/** POST /api/turn. Retries the same turn_id on network failure (and on retryable 5xx). */
export async function postTurn(req: TurnRequest, hooks: RetryHooks = {}): Promise<TurnResponse> {
  let lastErr: unknown = null;
  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
    if (attempt > 1) {
      hooks.onRetry?.(attempt);
      await sleep(600 * (attempt - 1));
    }
    try {
      return await json<TurnResponse>("/api/turn", post(req));
    } catch (e) {
      lastErr = e;
      const retry = e instanceof NetworkError || (e instanceof ApiError && e.retryable && e.status >= 500);
      if (!retry) throw e;
    }
  }
  throw lastErr;
}

export function createSession(body: SessionCreateRequest): Promise<TurnResponse> {
  return json<TurnResponse>("/api/session", post(body));
}

export function getSession(sessionId: string): Promise<TurnResponse> {
  return json<TurnResponse>(`/api/session/${encodeURIComponent(sessionId)}`);
}

export function getProviders(signal?: AbortSignal): Promise<Providers> {
  return json<Providers>("/api/providers", { signal });
}

export function getStats(signal?: AbortSignal): Promise<Stats> {
  return json<Stats>("/api/stats", { signal });
}

export function getDemoScripts(signal?: AbortSignal): Promise<DemoScriptInfo[]> {
  return json<DemoScriptInfo[]>("/api/demo-scripts", { signal });
}

/** POST /api/ocr response (redacted server-side; same shape as SttResult, source = OCR provider). */
export interface OcrResult {
  text: string;
  confidence: number | null;
  source: string;
  sensitive_found: boolean;
}

/** POST /api/ocr multipart (photo of an SMS / passbook). The image is not kept by the server. */
export async function postOcr(file: Blob, lang: "hi" | "en"): Promise<OcrResult> {
  const form = new FormData();
  form.append("file", file, (file as File).name || "photo.jpg");
  form.append("lang", lang);
  return json<OcrResult>("/api/ocr", { method: "POST", body: form });
}

export async function postOutcome(body: OutcomeRequest): Promise<void> {
  const res = await rawFetch("/api/outcome", post(body));
  if (!res.ok) throw await toApiError(res);
}

/** Fetch text (slip HTML, escalation letter). Throws ApiError / NetworkError. */
export async function getText(url: string): Promise<string> {
  const res = await rawFetch(url);
  if (!res.ok) throw await toApiError(res);
  return res.text();
}

export async function getBlob(url: string): Promise<Blob> {
  const res = await rawFetch(url);
  if (!res.ok) throw await toApiError(res);
  return res.blob();
}

// ── Offline detection ────────────────────────────────────────────────────
export function isOnline(): boolean {
  return typeof navigator === "undefined" ? true : navigator.onLine !== false;
}

export function onOnlineChange(cb: (online: boolean) => void): () => void {
  const on = () => cb(true);
  const off = () => cb(false);
  window.addEventListener("online", on);
  window.addEventListener("offline", off);
  return () => {
    window.removeEventListener("online", on);
    window.removeEventListener("offline", off);
  };
}
