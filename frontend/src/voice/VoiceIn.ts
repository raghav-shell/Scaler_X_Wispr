// One interface for every input channel (docs/03 §6). Only VoiceController calls these.
import type { Heard, VoiceLang } from "./types";

export interface ListenHooks {
  /** RMS level 0..1 for the level meter (synthetic pulses when the channel has no analyser). */
  onLevel(rms: number): void;
  /** Speech started (used for barge-in bookkeeping and the "listening" UI). */
  onSpeechStart(): void;
  /** Utterance ended; the result is being produced (→ processing). */
  onSpeechEnd(): void;
  /** Live (redaction happens server-side; UI should show it only as a hint). */
  onInterim(text: string): void;
  /** Steady loud background for ~3 s. */
  onNoise(): void;
}

export interface VoiceIn {
  readonly kind: "webspeech" | "recorder" | "demo" | "tap";
  /**
   * Listen for one utterance. Resolves null on silence/no-speech/network/aborted.
   * Rejects with Error("mic_denied") when the microphone is not allowed.
   */
  listen(lang: VoiceLang, hooks: ListenHooks): Promise<Heard | null>;
  /** Stop listening now; a pending listen() resolves (with what was heard, or null). */
  stop(): void;
}

export class MicDeniedError extends Error {
  constructor() {
    super("mic_denied");
    this.name = "MicDeniedError";
  }
}

export function isMicDenied(e: unknown): boolean {
  return e instanceof Error && e.message === "mic_denied";
}

/** getUserMedia error names that mean "no permission / no device we may use". */
export function isPermissionError(e: unknown): boolean {
  const name = (e as { name?: string } | null)?.name ?? "";
  return name === "NotAllowedError" || name === "SecurityError" || name === "PermissionDeniedError";
}

/** BCP-47 tag for Web Speech / Sarvam. */
export function langTag(lang: VoiceLang): string {
  return lang === "kn" ? "kn-IN" : lang === "en" ? "en-IN" : "hi-IN";
}
