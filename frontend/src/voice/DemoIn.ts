// Demo input: "hears" text pushed by the demo player (no mic). Resolves null after the no-speech window.
import { VOICE } from "./config";
import type { Heard, VoiceLang } from "./types";
import type { ListenHooks, VoiceIn } from "./VoiceIn";

export class DemoIn implements VoiceIn {
  readonly kind = "demo" as const;
  private queue: string[] = [];
  private waiting: ((text: string | null) => void) | null = null;

  /** Feed one utterance (e.g. the next scripted line). */
  say(text: string): void {
    if (this.waiting) {
      const w = this.waiting;
      this.waiting = null;
      w(text);
    } else this.queue.push(text);
  }

  async listen(_lang: VoiceLang, hooks: ListenHooks): Promise<Heard | null> {
    const text =
      this.queue.shift() ??
      (await new Promise<string | null>((resolve) => {
        const timer = setTimeout(() => {
          this.waiting = null;
          resolve(null);
        }, VOICE.noSpeechMs);
        this.waiting = (t) => {
          clearTimeout(timer);
          resolve(t);
        };
      }));
    if (!text) return null;
    hooks.onSpeechStart();
    hooks.onInterim(text);
    hooks.onSpeechEnd();
    return { text, confidence: 0.95, source: "demo" };
  }

  stop(): void {
    const w = this.waiting;
    this.waiting = null;
    if (w) w(null);
  }
}
