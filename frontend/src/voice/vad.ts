// Own RMS energy VAD + noise detector (DECISIONS #39, docs/scout/browser-vad.md).
// Pure: feed it (rms, elapsedMs) samples; it tells you what happened. Unit-testable with arrays.
import { VOICE } from "./config";

export function rmsOf(buf: Float32Array): number {
  let s = 0;
  for (let i = 0; i < buf.length; i++) s += buf[i] * buf[i];
  return Math.sqrt(s / Math.max(1, buf.length));
}

export type VadEvent = "none" | "speech_start" | "speech_end" | "no_speech" | "max_length";

export interface VadOptions {
  floorMs: number;
  floorMax: number;
  floorFactor: number;
  minRms: number;
  silenceEndMs: number;
  noSpeechMs: number;
  maxMs: number;
}

export const DEFAULT_VAD: VadOptions = {
  floorMs: VOICE.vadFloorMs,
  floorMax: VOICE.vadFloorMax,
  floorFactor: VOICE.vadFloorFactor,
  minRms: VOICE.vadMinRms,
  silenceEndMs: VOICE.silenceEndMs,
  noSpeechMs: VOICE.noSpeechMs,
  maxMs: VOICE.maxUtteranceMs,
};

export class EnergyVad {
  private floor = 0;
  private started = false;
  private lastLoudAt = 0;
  private done = false;

  constructor(private readonly o: VadOptions = DEFAULT_VAD) {}

  get speaking(): boolean {
    return this.started;
  }

  threshold(): number {
    return Math.max(this.floor * this.o.floorFactor, this.o.minRms);
  }

  /** Feed one sample. Returns the event this sample caused (at most one terminal event, once). */
  feed(rms: number, t: number): VadEvent {
    if (this.done) return "none";
    if (t < this.o.floorMs && !this.started) {
      this.floor = Math.min(this.o.floorMax, Math.max(this.floor, rms));
      return "none";
    }
    if (t >= this.o.maxMs) return this.finish(this.started ? "max_length" : "no_speech");
    if (rms > this.threshold()) {
      this.lastLoudAt = t;
      if (!this.started) {
        this.started = true;
        return "speech_start";
      }
      return "none";
    }
    if (this.started && t - this.lastLoudAt >= this.o.silenceEndMs) return this.finish("speech_end");
    if (!this.started && t >= this.o.noSpeechMs) return this.finish("no_speech");
    return "none";
  }

  private finish(e: VadEvent): VadEvent {
    this.done = true;
    return e;
  }
}

/** "Level high for 3 s" → noise (docs/08 §6). Speech has gaps between words; steady noise does not. */
export class NoiseDetector {
  private samples: { t: number; loud: boolean }[] = [];
  private fired = false;

  constructor(
    private readonly rmsThreshold: number = VOICE.noiseRms,
    private readonly windowMs: number = VOICE.noiseWindowMs,
    private readonly fraction: number = VOICE.noiseFraction,
  ) {}

  /** Returns true exactly once, when the last `windowMs` were mostly loud. */
  feed(rms: number, t: number): boolean {
    if (this.fired) return false;
    this.samples.push({ t, loud: rms >= this.rmsThreshold });
    while (this.samples.length && t - this.samples[0].t > this.windowMs) this.samples.shift();
    if (this.samples.length < 2 || t - this.samples[0].t < this.windowMs * 0.95) return false;
    const loud = this.samples.filter((s) => s.loud).length / this.samples.length;
    if (loud >= this.fraction) {
      this.fired = true;
      return true;
    }
    return false;
  }
}

/** Barge-in: energy above `rms` sustained for `sustainMs`. */
export class BargeInDetector {
  private loudSince: number | null = null;
  constructor(
    private readonly rms: number = VOICE.bargeInRms,
    private readonly sustainMs: number = VOICE.bargeInSustainMs,
  ) {}
  feed(level: number, t: number): boolean {
    if (level < this.rms) {
      this.loudSince = null;
      return false;
    }
    if (this.loudSince === null) this.loudSince = t;
    return t - this.loudSince >= this.sustainMs;
  }
}
