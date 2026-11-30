// Thin holder around the voice-engineer's VoiceController (frontend/src/voice). No audio code
// here. ONE controller is active for the page (speechSynthesis and the mic are page-wide):
// language switches use `setLang()`; the clerk's English line switches language for one
// play and back. Demo pacing needs a controller built with `demo: true`, so entering/leaving
// a demo stops the old controller before the other one is used (never two at once).
import { createVoiceController } from "../voice";
import type { Heard, PracticeOptions, Prompt, VoiceControllerExt, VoiceState } from "../voice/types";
import type { Lang } from "../i18n";
import { setLocalPromptLang } from "./localPrompts";

type Listener<T> = (v: T) => void;
// The voice layer's language type. Kannada ("kn", F19) is passed through as-is; the cast
// keeps this compiling whether or not the voice layer's type already lists "kn".
type VoiceLang = Parameters<VoiceControllerExt["setLang"]>[0];
const vl = (l: Lang) => l as VoiceLang;

export class VoiceHub {
  private ctl: VoiceControllerExt;
  private offs: Array<() => void> = [];
  private stateListeners = new Set<Listener<VoiceState>>();
  private levelListeners = new Set<Listener<number>>();
  private noiseListeners = new Set<() => void>();
  private capListeners = new Set<() => void>();
  private _unlocked = false;
  lang: Lang;
  demo: boolean;
  state: VoiceState = "idle";

  constructor(lang: Lang, demo = false) {
    this.lang = lang;
    setLocalPromptLang(lang);
    this.demo = demo;
    this.ctl = this.build();
  }

  private build(): VoiceControllerExt {
    // voice/index.ts returns the extended controller (VoiceControllerExt).
    const c = createVoiceController({ lang: vl(this.lang), demo: this.demo }) as VoiceControllerExt;
    this.offs.forEach((off) => off());
    this.offs = [
      c.onState((s) => {
        this.state = s;
        this.stateListeners.forEach((l) => l(s));
      }),
      c.onLevel((rms) => this.levelListeners.forEach((l) => l(rms))),
      c.onNoise(() => this.noiseListeners.forEach((l) => l())),
      c.onCapabilities(() => this.capListeners.forEach((l) => l())),
    ];
    this.capListeners.forEach((l) => l()); // a new controller = new capabilities
    return c;
  }

  get unlocked(): boolean {
    return this._unlocked;
  }

  get current(): VoiceControllerExt {
    return this.ctl;
  }

  /** MUST run synchronously inside a tap handler (consent "Haan", demo card...), before any await. */
  unlock(): Promise<void> {
    this._unlocked = true;
    return this.ctl.unlock();
  }

  setLang(lang: Lang): void {
    if (lang === this.lang) return;
    this.lang = lang;
    setLocalPromptLang(lang);
    this.ctl.setLang(vl(lang));
  }

  setDemo(demo: boolean): void {
    if (demo === this.demo) return;
    this.ctl.stop();
    this.ctl.dispose?.();   // otherwise its window/permission listeners stay attached
    this.demo = demo;
    this.ctl = this.build();
    if (this._unlocked) void this.ctl.unlock();
  }

  /** End the current listen and deliver what was heard so far (mic stop button). */
  finishListening(): void {
    this.ctl.finishListening();
  }

  /** Play one prompt; `lang` plays it once in another language (clerk's English line). */
  async play(prompt: Prompt, lang?: Lang): Promise<void> {
    if (!this._unlocked) return;
    if (!lang || lang === this.lang) return this.ctl.play(prompt);
    this.ctl.setLang(vl(lang));
    try {
      await this.ctl.play(prompt);
    } finally {
      this.ctl.setLang(vl(this.lang));
    }
  }

  /** F25 practice (slow, phrase by phrase). Plays in the hub language; never auto-listens. */
  async playPractice(ask: Prompt, opts?: PracticeOptions): Promise<void> {
    if (!this._unlocked) return;
    return this.ctl.playPractice(ask, opts);
  }

  listen(): Promise<Heard | null> {
    return this.ctl.listen();
  }

  stopAll(): void {
    this.ctl.stop();
  }

  onState(cb: Listener<VoiceState>): () => void {
    this.stateListeners.add(cb);
    return () => this.stateListeners.delete(cb);
  }

  onLevel(cb: Listener<number>): () => void {
    this.levelListeners.add(cb);
    return () => this.levelListeners.delete(cb);
  }

  onNoise(cb: () => void): () => void {
    this.noiseListeners.add(cb);
    return () => this.noiseListeners.delete(cb);
  }

  /** Input mode / voices / online changed (providers loaded, STT demoted, mic re-enabled…). */
  onCapabilities(cb: () => void): () => void {
    this.capListeners.add(cb);
    return () => this.capListeners.delete(cb);
  }
}
