// The only owner of the microphone and the speaker (docs/03 §6, docs/08 S0–S2, §6).
// Explicit FSM (fsm.ts): idle → speaking → listening → processing → idle.
import { getAudioContext, unlockAudioSync } from "./audio";
import {
  chooseInputMode,
  checkHindiVoiceSync,
  checkVoiceSync,
  detectInitial,
  fetchProviders,
  isAndroid,
  isDegraded,
  NO_PROVIDERS,
  warmVoices,
  type ProviderInfo,
} from "./capabilities";
import { VOICE } from "./config";
import { DemoIn } from "./DemoIn";
import { phraseOrder, phrasePauseMs, PRACTICE, splitPhrases } from "./practice";
import { pickSpokenText } from "./VoiceOut";
import { nextVoiceState, type VoiceEvent } from "./fsm";
import { RecorderIn } from "./RecorderIn";
import { TapIn } from "./TapIn";
import type {
  Capabilities,
  CreateVoiceControllerOptions,
  Heard,
  PracticeOptions,
  Prompt,
  VoiceControllerExt,
  VoiceLang,
  VoiceState,
} from "./types";
import { BargeInDetector, rmsOf } from "./vad";
import { isMicDenied, MicDeniedError, type ListenHooks, type VoiceIn } from "./VoiceIn";
import { VoiceOut } from "./VoiceOut";
import { WebSpeechIn } from "./WebSpeechIn";

// Inaudible probe text for the Hindi-voice check (volume 0, never shown): not a UI string.
const HI_PROBE = "नमस्ते";
const KN_PROBE = "ನಮಸ್ಕಾರ";

type Listener<T> = (v: T) => void;

class Emitter<T> {
  private set = new Set<Listener<T>>();
  on(cb: Listener<T>): () => void {
    this.set.add(cb);
    return () => this.set.delete(cb);
  }
  emit(v: T): void {
    for (const cb of [...this.set]) {
      try {
        cb(v);
      } catch {
        /* a UI listener must never break the voice loop */
      }
    }
  }
}

export class VoiceControllerImpl implements VoiceControllerExt {
  readonly capabilities: Capabilities;
  private _state: VoiceState = "idle";
  private lang: VoiceLang;
  private demo: boolean;
  private _rate: number;
  private readonly out = new VoiceOut();
  private readonly webspeech = new WebSpeechIn();
  private readonly recorder = new RecorderIn();
  private readonly demoIn = new DemoIn();
  private readonly tapIn = new TapIn();
  private getUserMediaOk: boolean;
  private micDenied = false;
  private micGranted = false;
  private sttFailures = 0;
  private sttFailed = false;
  private providers: ProviderInfo = NO_PROVIDERS;
  private readonly providersReady: Promise<void>;
  private unlocked = false;
  private gen = 0; // bumps on every play/listen/stop; stale async work checks it
  private pendingListen: Promise<Heard | null> | null = null;
  private activeIn: VoiceIn | null = null;
  private bargeStop: (() => void) | null = null;
  private processingTimer: ReturnType<typeof setTimeout> | null = null;
  /** Settles the current listen() with null on stop()/play()/listen(), even if the input hangs. */
  private cancelListen: (() => void) | null = null;

  private readonly stateEm = new Emitter<VoiceState>();
  private readonly levelEm = new Emitter<number>();
  private readonly interimEm = new Emitter<string>();
  private readonly noiseEm = new Emitter<void>();
  private readonly capsEm = new Emitter<Capabilities>();

  constructor(opts: CreateVoiceControllerOptions) {
    this.lang = opts.lang;
    this.demo = !!opts.demo;
    this._rate = opts.rate && opts.rate > 0 ? opts.rate : this.demo ? PRACTICE.demoRate : 1;
    const init = detectInitial();
    this.getUserMediaOk = init.getUserMedia;
    this.capabilities = {
      recognition: init.recognition,
      mediaRecorder: init.mediaRecorder,
      hindiVoice: false,
      kannadaVoice: false,
      online: init.online,
      inputMode: init.inputMode,
    };
    warmVoices();
    this.providersReady = fetchProviders().then((p) => {
      this.providers = p;
      this.out.sarvamTts = p.tts === "sarvam" && !isDegraded(p, "tts");
      this.recomputeMode();
    });
    if (typeof window !== "undefined") {
      window.addEventListener("online", this.onOnline);
      window.addEventListener("offline", this.onOffline);
    }
    void this.probeMicPermission();
  }

  get state(): VoiceState {
    return this._state;
  }

  private readonly onOnline = () => this.setCaps({ online: true });
  private readonly onOffline = () => this.setCaps({ online: false });
  private permStatus: PermissionStatus | null = null;

  /** Detach window/permission listeners (the hub replaces the controller on demo ↔ live). */
  dispose(): void {
    this.stop();
    if (typeof window !== "undefined") {
      window.removeEventListener("online", this.onOnline);
      window.removeEventListener("offline", this.onOffline);
    }
    if (this.permStatus) this.permStatus.onchange = null;
  }

  get lastOutput(): string {
    return this.out.lastPath;
  }

  // ---------- binding interface ----------

  unlock(): Promise<void> {
    // Synchronous part first: still inside the user gesture (docs/08 S1).
    const audio = unlockAudioSync();
    // The session language's voice is probed first, while still inside the gesture.
    const kannada = this.lang === "kn" ? this.probeKannada() : null;
    const voice = checkHindiVoiceSync(HI_PROBE);
    this.unlocked = true;
    return (async () => {
      const [, hindi] = await Promise.all([audio, voice, kannada, this.providersReady.catch(() => undefined)]);
      this.out.hindiVoice = hindi;
      this.setCaps({ hindiVoice: hindi });
    })();
  }

  /** Kannada speechSynthesis check (F19); result lands in out.kannadaVoice + capabilities. */
  private probeKannada(): Promise<boolean> {
    const p = checkVoiceSync("kn", KN_PROBE);
    void p.then((ok) => {
      this.out.kannadaVoice = ok;
      if (this.capabilities.kannadaVoice !== ok) this.setCaps({ kannadaVoice: ok });
    });
    return p;
  }

  async play(prompt: Prompt): Promise<void> {
    const my = this.begin();
    if (!prompt.speak || !this.unlocked) return;
    this.transition("play");
    this.startBargeInMonitor(my);
    try {
      await this.out.play(prompt, this.lang, { rate: this._rate });
    } finally {
      this.stopBargeInMonitor();
      if (my === this.gen && this._state === "speaking") this.transition("play_end");
    }
  }

  listen(): Promise<Heard | null> {
    if (this.pendingListen) return this.pendingListen; // e.g. already opened by barge-in
    const my = this.begin();
    return this.startListening(my);
  }

  stop(): void {
    this.begin();
    this.transition("stop");
  }

  onState(cb: (s: VoiceState) => void): () => void {
    return this.stateEm.on(cb);
  }

  onLevel(cb: (rms: number) => void): () => void {
    return this.levelEm.on(cb);
  }

  // ---------- extras ----------

  async playThenListen(prompt: Prompt): Promise<Heard | null> {
    await this.play(prompt);
    const g = this.gen;
    if (this.pendingListen) return this.pendingListen; // barge-in already listening
    if (this._state !== "idle" || (this.capabilities.inputMode === "tiles-only" && !this.demo)) return null;
    if (g !== this.gen) return null;
    return this.listen();
  }

  finishListening(): void {
    this.activeIn?.stop();
  }

  onInterim(cb: (text: string) => void): () => void {
    return this.interimEm.on(cb);
  }

  onNoise(cb: () => void): () => void {
    return this.noiseEm.on(() => cb());
  }

  onCapabilities(cb: (c: Capabilities) => void): () => void {
    return this.capsEm.on(cb);
  }

  setLang(lang: VoiceLang): void {
    this.lang = lang;
    // Switched to Kannada after the unlock: check for a real Kannada voice now (sticky activation).
    if (lang === "kn" && this.unlocked) void this.probeKannada();
  }

  setDemo(on: boolean): void {
    if (this.demo === on) return;
    this.begin(); // settle pending play/listen before switching input
    this.transition("stop");
    this.demo = on;
  }

  demoSay(text: string): void {
    this.demoIn.say(text);
  }

  get rate(): number {
    return this._rate;
  }

  setRate(rate: number): void {
    this._rate = rate > 0 ? rate : 1;
  }

  async playPractice(ask: Prompt, opts: PracticeOptions = {}): Promise<void> {
    const my = this.begin();
    const onPhrase = opts.onPhrase ?? (() => undefined);
    if (!this.unlocked) return;
    const rate = this._rate;
    const speakOne = async (p: Prompt, clipsAreSlow: boolean) => {
      this.transition("play");
      try {
        await this.out.play(p, this.lang, { rate, practice: true, clipsAreSlow });
      } finally {
        if (my === this.gen && this._state === "speaking") this.transition("play_end");
      }
    };
    if ((opts.mode ?? "whole") === "whole") {
      if (opts.slowClipUrl) await speakOne({ ...ask, speak: true, audio_sequence: [opts.slowClipUrl] }, true);
      else await speakOne({ ...ask, speak: true }, false);
      return;
    }
    const { text, speakLang } = pickSpokenText(ask, this.lang);
    const parts = splitPhrases(text);
    try {
      for (const i of phraseOrder(parts.length, { from: opts.from, only: opts.only })) {
        if (my !== this.gen) return;
        onPhrase(i);
        const t = parts[i];
        // Phrase prompt in the language the sentence is in; no clips (they are whole sentences).
        const phrase: Prompt = {
          key: "practice_phrase",
          speak: true,
          audio_sequence: [],
          text_hi: speakLang === "hi" ? t : "",
          text_en: speakLang === "en" ? t : "",
          text_kn: speakLang === "kn" ? t : null,
        };
        await speakOne(phrase, false);
        if (my !== this.gen) return;
        if (!(await this.out.pause(phrasePauseMs(rate)))) return;
        if (my !== this.gen) return;
      }
    } finally {
      onPhrase(null);
    }
  }

  preload(urls: string[]): Promise<void> {
    return this.out.preload(urls);
  }

  // ---------- internals ----------

  /** Cancel everything in flight; returns the new generation. */
  private begin(): number {
    this.gen++;
    if (this.processingTimer) clearTimeout(this.processingTimer);
    this.processingTimer = null;
    this.stopBargeInMonitor();
    this.out.stop();
    const a = this.activeIn;
    this.activeIn = null;
    this.pendingListen = null;
    const cancel = this.cancelListen;
    this.cancelListen = null;
    if (cancel) cancel();
    if (a instanceof RecorderIn) a.cancel();
    else a?.stop();
    return this.gen;
  }

  private transition(ev: VoiceEvent): void {
    const next = nextVoiceState(this._state, ev);
    if (next !== this._state) {
      this._state = next;
      this.stateEm.emit(next);
    }
  }

  private setCaps(p: Partial<Capabilities>): void {
    Object.assign(this.capabilities, p);
    this.capsEm.emit({ ...this.capabilities });
  }

  private recomputeMode(): void {
    const mode = chooseInputMode(
      {
        recognition: this.capabilities.recognition,
        mediaRecorder: this.capabilities.mediaRecorder,
        getUserMedia: this.getUserMediaOk,
        micDenied: this.micDenied,
        sttFailed: this.sttFailed,
      },
      this.providers,
    );
    if (mode !== this.capabilities.inputMode) this.setCaps({ inputMode: mode });
  }

  private inputFor(): VoiceIn {
    if (this.demo) return this.demoIn;
    switch (this.capabilities.inputMode) {
      case "recorder":
        return this.recorder;
      case "webspeech":
        return this.webspeech;
      default:
        return this.tapIn;
    }
  }

  private startListening(my: number): Promise<Heard | null> {
    if (this.micDenied && !this.demo) return Promise.reject(new MicDeniedError());
    const input = this.inputFor();
    if (input.kind === "tap") return Promise.resolve(null);
    this.activeIn = input;
    this.transition("listen");
    const hooks: ListenHooks = {
      onLevel: (r) => my === this.gen && this.levelEm.emit(r),
      onSpeechStart: () => undefined,
      onSpeechEnd: () => my === this.gen && this.transition("speech_end"),
      onInterim: (t) => my === this.gen && this.interimEm.emit(t),
      onNoise: () => my === this.gen && this.noiseEm.emit(),
    };
    const cancelled = new Promise<null>((resolve) => {
      this.cancelListen = () => resolve(null);
    });
    const p = Promise.race([input.listen(this.lang, hooks), cancelled])
      .then((heard) => {
        if (my !== this.gen) return null; // superseded by stop()/play(): settle quietly
        this.activeIn = null;
        this.pendingListen = null;
        if (input.kind !== "demo") this.micGranted = true;
        if (input instanceof RecorderIn) this.noteSttOutcome(input.lastUploadFailed);
        if (heard && heard.text.trim()) {
          if (this._state === "listening") this.transition("speech_end");
          this.transition("result");
          this.processingTimer = setTimeout(() => {
            if (my === this.gen && this._state === "processing") this.transition("nothing");
          }, VOICE.processingIdleMs);
          return heard;
        }
        this.transition("nothing");
        return null;
      })
      .catch((e: unknown) => {
        if (my === this.gen) {
          this.activeIn = null;
          this.pendingListen = null;
          this.transition("nothing");
        }
        if (isMicDenied(e)) {
          this.micDenied = true;
          this.recomputeMode();
          throw new MicDeniedError();
        }
        return null;
      });
    this.pendingListen = p;
    return p;
  }

  /** Sarvam upload failures look like silence to the user; after N in a row, drop the recorder path. */
  private noteSttOutcome(failed: boolean): void {
    this.sttFailures = failed ? this.sttFailures + 1 : 0;
    if (this.sttFailures >= VOICE.sttFailuresToDemote && !this.sttFailed) {
      this.sttFailed = true;
      this.recomputeMode(); // → webspeech if available, else tiles-only; emits capabilities
    }
  }

  private async probeMicPermission(): Promise<void> {
    try {
      const perms = (navigator as Navigator & { permissions?: Permissions }).permissions;
      if (!perms?.query) return;
      const st = await perms.query({ name: "microphone" as PermissionName });
      const apply = () => {
        this.micGranted = st.state === "granted";
        if (st.state === "denied" && !this.micDenied) {
          this.micDenied = true;
          this.recomputeMode();
        } else if (st.state !== "denied" && this.micDenied) {
          this.micDenied = false; // re-enabled in browser settings
          this.recomputeMode();
        }
      };
      apply();
      st.onchange = apply;
      this.permStatus = st;
    } catch {
      /* Firefox/Safari may not support "microphone" here */
    }
  }

  /**
   * Barge-in: while speaking, watch the mic (only if already granted, never to trigger the
   * permission prompt). Sustained speech-level energy stops playback and opens listening.
   * Not on Android in webspeech mode: the analyser stream and SpeechRecognition contend for the mic.
   */
  private startBargeInMonitor(my: number): void {
    if (!VOICE.bargeIn || this.demo || !this.micGranted || this.micDenied || !this.getUserMediaOk) return;
    const mode = this.capabilities.inputMode;
    if (mode === "tiles-only" || (mode === "webspeech" && isAndroid())) return;
    const ctx = getAudioContext();
    if (!ctx) return;
    let stopped = false;
    let stream: MediaStream | null = null;
    let timer: ReturnType<typeof setInterval> | null = null;
    let src: MediaStreamAudioSourceNode | null = null;
    const cleanup = () => {
      stopped = true;
      if (timer) clearInterval(timer);
      try {
        src?.disconnect();
      } catch {
        /* ignore */
      }
      stream?.getTracks().forEach((t) => t.stop());
    };
    this.bargeStop = cleanup;
    navigator.mediaDevices
      .getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: false } })
      .then((s) => {
        stream = s;
        if (stopped || my !== this.gen) return cleanup();
        src = ctx.createMediaStreamSource(s);
        const an = ctx.createAnalyser();
        an.fftSize = 1024;
        src.connect(an);
        const buf = new Float32Array(1024);
        let echoFloor = 0;
        const det = new BargeInDetector();
        timer = setInterval(() => {
          if (stopped || my !== this.gen || this._state !== "speaking") return cleanup();
          // Measure our own voice's echo only once sound has really started (clips decode / TTS fetch first).
          const since = this.out.playingSince;
          if (since === null || performance.now() < since) return;
          an.getFloatTimeDomainData(buf);
          const rms = rmsOf(buf);
          const t = performance.now() - since;
          if (t < 500) {
            echoFloor = Math.max(echoFloor, rms); // residual echo of our own voice
            return;
          }
          const level = rms > Math.max(VOICE.bargeInRms, echoFloor * 3) ? rms : 0;
          if (det.feed(level, t)) {
            cleanup();
            this.bargeIn(my);
          }
        }, VOICE.vadTickMs);
      })
      .catch(() => cleanup());
  }

  private stopBargeInMonitor(): void {
    const s = this.bargeStop;
    this.bargeStop = null;
    if (s) s();
  }

  private bargeIn(my: number): void {
    if (my !== this.gen || this._state !== "speaking") return;
    this.out.stop(); // play() resolves; its finally sees state "listening" and leaves it alone
    this.transition("barge_in");
    this.startListening(my).catch(() => null);
  }
}

export function createVoiceControllerImpl(opts: CreateVoiceControllerOptions): VoiceControllerExt {
  return new VoiceControllerImpl(opts);
}
