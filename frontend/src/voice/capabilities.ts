// S0 capability detection (docs/08 S0, docs/03 §6). Pure helpers + small browser probes.
import { VOICE } from "./config";
import { getSpeechRecognitionCtor } from "./speechDom";
import type { Capabilities, InputMode } from "./types";

export interface ProviderInfo {
  stt: string; // "browser" | "sarvam"
  tts: string; // "prerendered" | "sarvam" | ...
  degraded: string[];
}

export const NO_PROVIDERS: ProviderInfo = { stt: "browser", tts: "prerendered", degraded: [] };

/** Breaker names from the server look like "sarvam_stt" / "sarvam_tts" (providers/base.py). */
export function isDegraded(p: ProviderInfo, cap: "stt" | "tts"): boolean {
  return p.degraded.some((d) => d === cap || d === "sarvam" || d.endsWith(`_${cap}`));
}

/**
 * Input mode choice in one place.
 * Default order (docs/08 S0, docs/03 §6): webspeech → recorder (server has the Sarvam key and it is
 * not degraded/failing) → tiles-only. `preferSarvam` flips the first two (docs/03 §2 reading);
 * the conflict is reported to the main session.
 */
export function chooseInputMode(
  c: { recognition: boolean; mediaRecorder: boolean; getUserMedia: boolean; micDenied: boolean; sttFailed?: boolean },
  p: ProviderInfo,
  preferSarvam: boolean = VOICE.preferSarvamStt,
): InputMode {
  if (c.micDenied) return "tiles-only";
  const recorderOk = p.stt === "sarvam" && !isDegraded(p, "stt") && !c.sttFailed && c.mediaRecorder && c.getUserMedia;
  if (preferSarvam && recorderOk) return "recorder";
  if (c.recognition) return "webspeech";
  if (recorderOk) return "recorder";
  return "tiles-only";
}

export function hasMediaRecorder(): boolean {
  return typeof window !== "undefined" && typeof (window as { MediaRecorder?: unknown }).MediaRecorder === "function";
}

export function hasGetUserMedia(): boolean {
  return typeof navigator !== "undefined" && !!navigator.mediaDevices && typeof navigator.mediaDevices.getUserMedia === "function";
}

export function isAndroid(): boolean {
  return typeof navigator !== "undefined" && /Android/i.test(navigator.userAgent);
}

export function isIOS(): boolean {
  if (typeof navigator === "undefined") return false;
  const ua = navigator.userAgent;
  return /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
}

/** Initial (pre-unlock) capabilities. `hindiVoice` stays false until the real check after unlock. */
export function detectInitial(): Capabilities & { getUserMedia: boolean } {
  // iOS Safari exposes webkitSpeechRecognition but it is unreliable (docs/03 §6): treat as absent;
  // iOS uses the recorder path when Sarvam is set, otherwise tiles.
  const recognition = !!getSpeechRecognitionCtor() && !isIOS();
  const mediaRecorder = hasMediaRecorder();
  const getUserMedia = hasGetUserMedia();
  const online = typeof navigator === "undefined" ? true : navigator.onLine !== false;
  const inputMode = chooseInputMode({ recognition, mediaRecorder, getUserMedia, micDenied: false }, NO_PROVIDERS);
  return { recognition, mediaRecorder, getUserMedia, hindiVoice: false, online, inputMode };
}

export async function fetchProviders(): Promise<ProviderInfo> {
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), VOICE.providersFetchMs);
  try {
    const res = await fetch("/api/providers", { signal: ac.signal });
    if (!res.ok) return NO_PROVIDERS;
    const j = (await res.json()) as Partial<ProviderInfo>;
    return { stt: j.stt ?? "browser", tts: j.tts ?? "prerendered", degraded: j.degraded ?? [] };
  } catch {
    return NO_PROVIDERS;
  } finally {
    clearTimeout(timer);
  }
}

// ---- Hindi speechSynthesis voice ----

let voicesCache: SpeechSynthesisVoice[] = [];

function synth(): SpeechSynthesis | null {
  return typeof window !== "undefined" && "speechSynthesis" in window ? window.speechSynthesis : null;
}

/** Start loading voices early (Chrome fills the list asynchronously). */
export function warmVoices(): void {
  const s = synth();
  if (!s) return;
  try {
    voicesCache = s.getVoices();
    s.addEventListener?.("voiceschanged", () => {
      voicesCache = s.getVoices();
    });
  } catch {
    /* ignore */
  }
}

export function pickVoice(lang: "hi" | "en"): SpeechSynthesisVoice | null {
  const s = synth();
  const list = voicesCache.length ? voicesCache : s ? s.getVoices() : [];
  const norm = (v: SpeechSynthesisVoice) => v.lang.replace("_", "-").toLowerCase();
  const want = lang === "hi" ? ["hi-in", "hi"] : ["en-in", "en-gb", "en-us", "en"];
  for (const w of want) {
    const local = list.find((v) => norm(v).startsWith(w) && v.localService);
    if (local) return local;
    const any = list.find((v) => norm(v).startsWith(w));
    if (any) return any;
  }
  return null;
}

let hindiProbe: Promise<boolean> | null = null;

/**
 * Real Hindi voice check. MUST start synchronously inside the unlock gesture.
 * Memoized per page: speechSynthesis is page-global, so a second controller must not probe again
 * (a new probe would cancel live speech). A negative result is retried once voices have loaded.
 * Android may list hi-IN voices that are not installed and then speak English or nothing,
 * so a listed voice only counts if a (silent) test utterance actually starts within ~1.5 s.
 * Never rejects, never hangs.
 */
export function checkHindiVoiceSync(sample: string): Promise<boolean> {
  if (!hindiProbe) {
    const p = probeHindiVoice(sample);
    hindiProbe = p;
    void p.then((ok) => {
      if (!ok && !pickVoice("hi")) hindiProbe = null; // voices may not have loaded yet
    });
  }
  return hindiProbe;
}

function probeHindiVoice(sample: string): Promise<boolean> {
  const s = synth();
  const voice = pickVoice("hi");
  if (!s || !voice || typeof SpeechSynthesisUtterance === "undefined") return Promise.resolve(false);
  return new Promise<boolean>((resolve) => {
    let settled = false;
    const done = (ok: boolean) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      try {
        s.cancel();
      } catch {
        /* ignore */
      }
      resolve(ok);
    };
    const timer = setTimeout(() => done(false), VOICE.voiceCheckMs);
    try {
      const u = new SpeechSynthesisUtterance(sample);
      u.voice = voice;
      u.lang = voice.lang;
      u.volume = 0;
      u.rate = 2;
      u.onstart = () => done(true);
      u.onerror = () => done(false);
      s.speak(u);
    } catch {
      done(false);
    }
  });
}
