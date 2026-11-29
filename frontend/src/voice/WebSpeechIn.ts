// Browser Web Speech input, hi-IN / kn-IN / en-IN (docs/03 §6, docs/08 S2, §6; F19).
// - no-speech / network / aborted → resolve null (the conversation re-asks or offers tiles)
// - not-allowed / service-not-allowed → reject Error("mic_denied")
// - Android auto-stop: Chrome on Android ends recognition after a short pause even mid-sentence;
//   we restart and keep the text until our own 2.5 s silence timer (from the last result) fires.
import { VOICE } from "./config";
import { isAndroid } from "./capabilities";
import { getSpeechRecognitionCtor, type SpeechRec, type SpeechRecEvent } from "./speechDom";
import type { Heard, VoiceLang } from "./types";
import { langTag, MicDeniedError, type ListenHooks, type VoiceIn } from "./VoiceIn";

export function joinFinals(parts: string[]): string {
  return parts.map((p) => p.trim()).filter(Boolean).join(" ").replace(/\s+/g, " ").trim();
}

/** Chrome Android often reports confidence 0 for good results: treat 0 as "unknown". */
export function averageConfidence(values: number[]): number | null {
  const good = values.filter((v) => typeof v === "number" && v > 0 && v <= 1);
  if (!good.length) return null;
  return Math.round((good.reduce((a, b) => a + b, 0) / good.length) * 100) / 100;
}

export class WebSpeechIn implements VoiceIn {
  readonly kind = "webspeech" as const;
  private rec: SpeechRec | null = null;
  private finish: (() => void) | null = null;

  listen(lang: VoiceLang, hooks: ListenHooks): Promise<Heard | null> {
    const Ctor = getSpeechRecognitionCtor();
    if (!Ctor) return Promise.resolve(null);
    this.stop();
    const android = isAndroid();

    return new Promise<Heard | null>((resolve, reject) => {
      const finals: string[] = [];
      const confs: number[] = [];
      let interim = "";
      let heardAnything = false;
      let ended = false;
      let restarts = 0;
      let silenceTimer: ReturnType<typeof setTimeout> | null = null;
      // No analyser in this mode (Android cannot share the mic with recognition), so "noise" is
      // approximated as: sound detected but nothing recognisable for ~3 s.
      let noiseTimer: ReturnType<typeof setTimeout> | null = null;
      let noiseFired = false;
      const startedAt = Date.now();

      const noSpeechTimer = setTimeout(() => {
        if (!heardAnything) settle(null);
      }, VOICE.noSpeechMs);
      const capTimer = setTimeout(() => settle(currentHeard()), VOICE.maxUtteranceMs);

      const currentHeard = (): Heard | null => {
        const text = joinFinals([...finals, interim]);
        return text ? { text, confidence: averageConfidence(confs), source: "webspeech" } : null;
      };

      const cleanup = () => {
        clearTimeout(noSpeechTimer);
        clearTimeout(capTimer);
        if (silenceTimer) clearTimeout(silenceTimer);
        if (noiseTimer) clearTimeout(noiseTimer);
        const r = this.rec;
        this.rec = null;
        this.finish = null;
        if (r) {
          r.onresult = r.onerror = r.onend = r.onstart = r.onspeechstart = r.onsoundstart = null;
          try {
            r.abort();
          } catch {
            /* ignore */
          }
        }
        hooks.onLevel(0);
      };

      const settle = (value: Heard | null, err?: Error) => {
        if (ended) return;
        ended = true;
        if (value) hooks.onSpeechEnd();
        cleanup();
        if (err) reject(err);
        else resolve(value);
      };

      const armSilence = () => {
        if (silenceTimer) clearTimeout(silenceTimer);
        silenceTimer = setTimeout(() => settle(currentHeard()), VOICE.silenceEndMs);
      };

      const startRec = () => {
        const r = new Ctor();
        r.lang = langTag(lang);
        r.interimResults = true;
        r.maxAlternatives = 1;
        // Android Chrome's continuous mode duplicates results; use single-shot + restart there.
        r.continuous = !android;
        r.onsoundstart = () => {
          hooks.onLevel(0.15);
          if (!noiseFired && !noiseTimer && !finals.length && !interim) {
            noiseTimer = setTimeout(() => {
              noiseTimer = null;
              if (!finals.length && !interim) {
                noiseFired = true;
                hooks.onNoise();
              }
            }, VOICE.noiseWindowMs);
          }
        };
        r.onspeechstart = () => {
          heardAnything = true;
          hooks.onSpeechStart();
          hooks.onLevel(0.3);
        };
        r.onresult = (e: SpeechRecEvent) => {
          heardAnything = true;
          interim = "";
          for (let i = e.resultIndex; i < e.results.length; i++) {
            const res = e.results[i];
            const alt = res[0];
            if (!alt) continue;
            if (res.isFinal) {
              finals.push(alt.transcript);
              confs.push(alt.confidence);
            } else {
              interim += alt.transcript;
            }
          }
          hooks.onLevel(0.25 + Math.random() * 0.25);
          hooks.onInterim(joinFinals([...finals, interim]));
          armSilence();
        };
        r.onerror = (ev) => {
          const code = ev.error;
          if (code === "not-allowed" || code === "service-not-allowed") settle(null, new MicDeniedError());
          else if (code === "no-speech" || code === "aborted") {
            /* onend follows; restart logic decides */
          } else if (code === "audio-capture") settle(null, new MicDeniedError());
          else settle(currentHeard()); // "network", "language-not-supported", …: give back what we have
        };
        r.onend = () => {
          if (ended) return;
          const elapsed = Date.now() - startedAt;
          // Auto-stop before our timers decided: restart (keeps accumulated text).
          if (elapsed < VOICE.maxUtteranceMs && restarts < 12) {
            restarts++;
            try {
              startRec();
              return;
            } catch {
              /* fall through */
            }
          }
          settle(currentHeard());
        };
        this.rec = r;
        try {
          r.start();
        } catch {
          settle(null);
        }
      };

      this.finish = () => settle(currentHeard());
      startRec();
    });
  }

  stop(): void {
    const f = this.finish;
    if (f) f();
  }
}
