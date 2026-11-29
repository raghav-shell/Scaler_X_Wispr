// Minimal typings for the Web Speech recognition API (not in TypeScript's lib.dom).
// Only the members we use. Spec: https://webaudio.github.io/web-speech-api/
export interface SpeechAlt {
  transcript: string;
  confidence: number;
}
export interface SpeechResult {
  readonly isFinal: boolean;
  readonly length: number;
  [index: number]: SpeechAlt;
}
export interface SpeechResultList {
  readonly length: number;
  [index: number]: SpeechResult;
}
export interface SpeechRecEvent extends Event {
  readonly resultIndex: number;
  readonly results: SpeechResultList;
}
export interface SpeechRecErrorEvent extends Event {
  readonly error: string;
}
export interface SpeechRec extends EventTarget {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  maxAlternatives: number;
  start(): void;
  stop(): void;
  abort(): void;
  onresult: ((e: SpeechRecEvent) => void) | null;
  onerror: ((e: SpeechRecErrorEvent) => void) | null;
  onend: (() => void) | null;
  onstart: (() => void) | null;
  onspeechstart: (() => void) | null;
  onsoundstart: (() => void) | null;
}
export type SpeechRecCtor = new () => SpeechRec;

export function getSpeechRecognitionCtor(): SpeechRecCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as { SpeechRecognition?: SpeechRecCtor; webkitSpeechRecognition?: SpeechRecCtor };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}
