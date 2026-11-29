// Voice layer public types (docs/PHASE1_INTERFACES.md §5 — binding).
// The interface-engineer codes against these; change only via the main session.
import type { components } from "../api/types.gen";

export type Prompt = components["schemas"]["Prompt"];

export type VoiceState = "idle" | "speaking" | "listening" | "processing";
export type InputMode = "webspeech" | "recorder" | "tiles-only";

export interface Capabilities {
  recognition: boolean;
  mediaRecorder: boolean;
  hindiVoice: boolean;
  online: boolean;
  inputMode: InputMode;
}

export interface Heard {
  text: string;
  confidence: number | null;
  source: "webspeech" | "sarvam" | "demo";
}

export interface VoiceController {
  capabilities: Capabilities;
  unlock(): Promise<void>; // call inside the consent tap handler
  play(prompt: Prompt): Promise<void>; // audio_sequence → /api/tts → speechSynthesis → none; resolves when done or stopped
  listen(): Promise<Heard | null>; // null on silence/no-speech; rejects on mic-denied with Error("mic_denied")
  stop(): void; // stop speaking and listening
  onState(cb: (s: VoiceState) => void): () => void;
  onLevel(cb: (rms: number) => void): () => void; // for the level meter
}

export interface CreateVoiceControllerOptions {
  lang: "hi" | "en";
  demo?: boolean;
}

/** Signature of `createVoiceController` exported from `voice/index.ts`. */
export type CreateVoiceController = (opts: CreateVoiceControllerOptions) => VoiceController;

// ---- Optional extras (not part of the binding §5 interface; proposed to the main session) ----
// The object returned by createVoiceController() implements these too. Use them via
// `VoiceControllerExt` if you need them; the binding `VoiceController` stays sufficient.
export interface VoiceControllerExt extends VoiceController {
  /** play(prompt) then, unless stopped or tiles-only, listen() — the "auto-listen" step (docs/08 S2). */
  playThenListen(prompt: Prompt): Promise<Heard | null>;
  /** End the current utterance now and submit what was heard (the big "done speaking" tap). */
  finishListening(): void;
  /** Live transcript while listening (show redacted/hint only). Returns unsubscribe. */
  onInterim(cb: (text: string) => void): () => void;
  /** Steady background noise for ~3 s → UI shows/speaks the noise hint (docs/08 §6). */
  onNoise(cb: () => void): () => void;
  /** Capabilities changed (after unlock, after mic denied). */
  onCapabilities(cb: (c: Capabilities) => void): () => void;
  /** Language toggle (अ/A) without losing the audio unlock. */
  setLang(lang: "hi" | "en"): void;
  /** Enter/leave demo mode (DemoIn input, no mic) without a second controller. Stops anything in flight. */
  setDemo(on: boolean): void;
  /** Demo mode only: the next listen() "hears" this text. */
  demoSay(text: string): void;
  /** Warm the decoded-clip cache (e.g. the tile label clips of the current screen). */
  preload(urls: string[]): Promise<void>;
  /** Which output path the last play() used: clips | tts | synth | text | none. */
  readonly lastOutput: string;
  readonly state: VoiceState;
}
