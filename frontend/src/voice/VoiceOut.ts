// Output chain (docs/03 §11–§12): pre-rendered audio_sequence → POST /api/tts (Sarvam) →
// speechSynthesis (only with a real Hindi voice) → text only. Every play() settles; stop() ends it.
import { getAudioContext, isUnlocked } from "./audio";
import { pickVoice } from "./capabilities";
import { VOICE } from "./config";
import type { Prompt } from "./types";

export type OutputPath = "clips" | "tts" | "synth" | "text" | "none";

export interface OutputPlan {
  text: string;
  clips: string[];
  steps: OutputPath[];
}

/** Pure: which outputs to try, in order, for this prompt. */
export function planOutput(
  prompt: Prompt,
  lang: "hi" | "en",
  o: { unlocked: boolean; webAudio: boolean; sarvamTts: boolean; hindiVoice: boolean; enVoice: boolean },
): OutputPlan {
  const text = (lang === "hi" ? prompt.text_hi : prompt.text_en) || prompt.text_hi || prompt.text_en || "";
  if (!prompt.speak || !o.unlocked) return { text, clips: [], steps: ["none"] };
  // Pre-rendered clips are Hindi (docs/03 §11); in English mode they are skipped.
  const clips = lang === "hi" ? (prompt.audio_sequence ?? []).filter(Boolean) : [];
  const steps: OutputPath[] = [];
  if (clips.length) steps.push("clips");
  if (o.sarvamTts && text) steps.push("tts");
  if (text && (lang === "hi" ? o.hindiVoice : o.enVoice)) steps.push("synth");
  steps.push("text");
  return { text, clips, steps };
}

export function textOnlyDelayMs(text: string): number {
  return Math.min(VOICE.textOnlyMaxMs, text.length * VOICE.textOnlyMsPerChar);
}

class LruCache<V> {
  private map = new Map<string, V>();
  constructor(private readonly max: number) {}
  get(k: string): V | undefined {
    const v = this.map.get(k);
    if (v !== undefined) {
      this.map.delete(k);
      this.map.set(k, v);
    }
    return v;
  }
  set(k: string, v: V): void {
    this.map.delete(k);
    this.map.set(k, v);
    while (this.map.size > this.max) this.map.delete(this.map.keys().next().value as string);
  }
}

async function fetchWithTimeout(url: string, init: RequestInit, ms: number, outer: AbortSignal): Promise<Response> {
  const ac = new AbortController();
  const onAbort = () => ac.abort();
  outer.addEventListener("abort", onAbort);
  const timer = setTimeout(() => ac.abort(), ms);
  try {
    return await fetch(url, { ...init, signal: ac.signal });
  } finally {
    clearTimeout(timer);
    outer.removeEventListener("abort", onAbort);
  }
}

function decode(ctx: AudioContext, data: ArrayBuffer): Promise<AudioBuffer> {
  // Promise form + callback form (old Safari).
  return new Promise((resolve, reject) => {
    const p = ctx.decodeAudioData(data, resolve, reject);
    if (p && typeof (p as Promise<AudioBuffer>).then === "function") (p as Promise<AudioBuffer>).then(resolve, reject);
  });
}

export class VoiceOut {
  private cache = new LruCache<AudioBuffer>(VOICE.clipCacheMax);
  private sources: AudioBufferSourceNode[] = [];
  private abort: AbortController | null = null;
  private wake: (() => void) | null = null;
  private synthActive = false;
  /** performance.now() when sound actually started for the current play(), else null (barge-in uses it). */
  playingSince: number | null = null;
  sarvamTts = false;
  hindiVoice = false;
  /** Last path actually used (for the helpers' status chip). */
  lastPath: OutputPath = "none";

  async play(prompt: Prompt, lang: "hi" | "en"): Promise<void> {
    this.stop();
    this.playingSince = null;
    const ac = new AbortController();
    this.abort = ac;
    const ctx = getAudioContext();
    const plan = planOutput(prompt, lang, {
      unlocked: isUnlocked(),
      webAudio: !!ctx,
      sarvamTts: this.sarvamTts,
      hindiVoice: this.hindiVoice,
      enVoice: !!pickVoice("en"),
    });
    for (const step of plan.steps) {
      if (ac.signal.aborted) return;
      this.lastPath = step;
      try {
        if (step === "none") return;
        if (step === "clips" && (await this.playClips(plan.clips, ac.signal))) return;
        if (step === "tts" && (await this.playTts(plan.text, lang, ac.signal))) return;
        if (step === "synth" && (await this.playSynth(plan.text, lang, ac.signal))) return;
        if (step === "text") {
          await this.sleep(textOnlyDelayMs(plan.text), ac.signal);
          return;
        }
      } catch {
        /* try next step */
      }
    }
  }

  /** Preload clips (e.g. tile labels) into the decoded cache. Never throws. */
  async preload(urls: string[]): Promise<void> {
    const ctx = getAudioContext();
    if (!ctx) return;
    const ac = new AbortController();
    await Promise.all(urls.map((u) => this.load(ctx, u, ac.signal).catch(() => null)));
  }

  stop(): void {
    this.abort?.abort();
    this.abort = null;
    for (const s of this.sources) {
      try {
        s.onended = null;
        s.stop();
      } catch {
        /* ignore */
      }
    }
    this.sources = [];
    this.playingSince = null;
    // speechSynthesis is page-global: only cancel what this instance started.
    if (this.synthActive) {
      this.synthActive = false;
      try {
        window.speechSynthesis.cancel();
      } catch {
        /* ignore */
      }
    }
    const w = this.wake;
    this.wake = null;
    if (w) w();
  }

  // ---- steps (true = played to the end or stopped; false = could not play → next step) ----

  private async load(ctx: AudioContext, url: string, signal: AbortSignal): Promise<AudioBuffer> {
    const hit = this.cache.get(url);
    if (hit) return hit;
    const res = await fetchWithTimeout(url, {}, VOICE.clipFetchMs, signal);
    if (!res.ok) throw new Error(`clip ${res.status}`);
    const buf = await decode(ctx, await res.arrayBuffer());
    this.cache.set(url, buf);
    return buf;
  }

  private async playClips(urls: string[], signal: AbortSignal): Promise<boolean> {
    const ctx = getAudioContext();
    if (!ctx || !urls.length) return false;
    // Decode the whole line first; if any part is missing, the whole line goes to TTS (docs/03 §11).
    let bufs: AudioBuffer[];
    try {
      bufs = await Promise.all(urls.map((u) => this.load(ctx, u, signal)));
    } catch {
      return false;
    }
    return this.playBuffers(ctx, bufs, signal);
  }

  private playBuffers(ctx: AudioContext, bufs: AudioBuffer[], signal: AbortSignal): Promise<boolean> {
    if (signal.aborted) return Promise.resolve(true);
    return new Promise<boolean>((resolve) => {
      let t = ctx.currentTime + 0.03;
      const gap = VOICE.clipGapMs / 1000;
      const srcs: AudioBufferSourceNode[] = [];
      bufs.forEach((b, i) => {
        const s = ctx.createBufferSource();
        s.buffer = b;
        s.connect(ctx.destination);
        s.start(t);
        t += b.duration + (i < bufs.length - 1 ? gap : 0);
        srcs.push(s);
      });
      this.sources = srcs;
      this.playingSince = performance.now() + Math.max(0, (srcs.length ? 0.03 : 0) * 1000);
      const total = (t - ctx.currentTime) * 1000;
      let settled = false;
      const done = () => {
        if (settled) return;
        settled = true;
        clearTimeout(watchdog);
        signal.removeEventListener("abort", done);
        resolve(true);
      };
      srcs[srcs.length - 1].onended = done;
      signal.addEventListener("abort", done);
      const watchdog = setTimeout(done, total + 1500); // suspended context etc.
    });
  }

  private async playTts(text: string, lang: "hi" | "en", signal: AbortSignal): Promise<boolean> {
    const ctx = getAudioContext();
    if (!ctx) return false;
    const key = `tts:${lang}:${text}`;
    let buf = this.cache.get(key);
    if (!buf) {
      const res = await fetchWithTimeout(
        "/api/tts",
        { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text, lang, slow: false }) },
        VOICE.ttsFetchMs,
        signal,
      );
      if (!res.ok) return false;
      buf = await decode(ctx, await res.arrayBuffer());
      this.cache.set(key, buf);
    }
    return this.playBuffers(ctx, [buf], signal);
  }

  private playSynth(text: string, lang: "hi" | "en", signal: AbortSignal): Promise<boolean> {
    const voice = pickVoice(lang);
    if (!voice || typeof SpeechSynthesisUtterance === "undefined") return Promise.resolve(false);
    const s = window.speechSynthesis;
    return new Promise<boolean>((resolve) => {
      let settled = false;
      let started = false;
      const done = (ok: boolean) => {
        if (settled) return;
        settled = true;
        clearTimeout(watchdog);
        clearTimeout(startTimer);
        signal.removeEventListener("abort", onAbort);
        resolve(ok);
      };
      const onAbort = () => done(true);
      signal.addEventListener("abort", onAbort);
      const u = new SpeechSynthesisUtterance(text);
      u.voice = voice;
      u.lang = voice.lang;
      u.rate = 0.9;
      u.onstart = () => {
        started = true;
        this.playingSince = performance.now();
      };
      u.onend = () => done(true);
      u.onerror = () => done(started);
      const watchdog = setTimeout(() => done(true), text.length * VOICE.synthMsPerChar + VOICE.synthExtraMs);
      // If it never starts, the voice is not really there: fall back to text.
      const startTimer = setTimeout(() => {
        if (!started) {
          try {
            s.cancel();
          } catch {
            /* ignore */
          }
          done(false);
        }
      }, VOICE.voiceCheckMs + 1000);
      try {
        this.synthActive = true;
        s.speak(u);
      } catch {
        done(false);
      }
    }).finally(() => {
      this.synthActive = false;
    });
  }

  private sleep(ms: number, signal: AbortSignal): Promise<void> {
    return new Promise((resolve) => {
      const timer = setTimeout(() => {
        this.wake = null;
        resolve();
      }, ms);
      const wake = () => {
        clearTimeout(timer);
        resolve();
      };
      this.wake = wake;
      signal.addEventListener("abort", wake, { once: true });
    });
  }
}
