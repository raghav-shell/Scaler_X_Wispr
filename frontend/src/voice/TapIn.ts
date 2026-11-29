// Tiles-only input: no microphone. listen() resolves null at once; the screen's tiles are the input.
import type { Heard } from "./types";
import type { VoiceIn } from "./VoiceIn";

export class TapIn implements VoiceIn {
  readonly kind = "tap" as const;
  listen(): Promise<Heard | null> {
    return Promise.resolve(null);
  }
  stop(): void {}
}
