// Browser stubs injected with page.addInitScript (docs/scout/playwright-e2e.md):
// real Web Speech needs Google's servers and does not work in headless CI, so the
// recogniser is replaced by a scripted fake that "hears" whatever the test queues.
import type { Page } from "@playwright/test";

export type SpeechMode = "scripted" | "absent" | "denied";

/** Queue an utterance the fake recogniser returns on its next start(). */
export async function queueSpeech(page: Page, text: string, confidence = 0.92): Promise<void> {
  await page.evaluate(([t, c]) => (window as any).__e2eSpeech.push({ text: t, confidence: c }), [text, confidence] as const);
}

export async function installStubs(page: Page, opts: { speech?: SpeechMode; fastAudio?: boolean } = {}): Promise<void> {
  const speech = opts.speech ?? "scripted";
  const fastAudio = opts.fastAudio ?? true;
  await page.addInitScript(
    ({ speech, fastAudio }) => {
      const w = window as any;
      w.__e2eSpeech = [] as { text: string; confidence: number }[];
      w.__e2eListenCount = 0;

      if (speech === "absent") {
        try { delete w.SpeechRecognition; } catch { /* ignore */ }
        try { delete w.webkitSpeechRecognition; } catch { /* ignore */ }
        Object.defineProperty(w, "SpeechRecognition", { value: undefined, configurable: true });
        Object.defineProperty(w, "webkitSpeechRecognition", { value: undefined, configurable: true });
      } else {
        class FakeRecognition extends EventTarget {
          lang = "hi-IN"; continuous = false; interimResults = false; maxAlternatives = 1;
          onresult: any = null; onerror: any = null; onend: any = null; onstart: any = null;
          onspeechstart: any = null; onsoundstart: any = null;
          private live = false;
          start() {
            this.live = true;
            w.__e2eListenCount++;
            setTimeout(() => {
              if (!this.live) return;
              this.onstart?.(new Event("start"));
              if (speech === "denied") {
                this.onerror?.(Object.assign(new Event("error"), { error: "not-allowed" }));
                return;
              }
              const next = w.__e2eSpeech.shift();
              if (!next) return; // silence: the app's own no-speech timer decides
              this.onsoundstart?.(new Event("soundstart"));
              this.onspeechstart?.(new Event("speechstart"));
              const alt = { transcript: next.text, confidence: next.confidence };
              const result = Object.assign([alt], { isFinal: true });
              const ev = Object.assign(new Event("result"), { resultIndex: 0, results: [result] });
              this.onresult?.(ev);
            }, 60);
          }
          stop() { this.end(); }
          abort() { this.end(); }
          private end() {
            if (!this.live) return;
            this.live = false;
            setTimeout(() => this.onend?.(new Event("end")), 0);
          }
        }
        w.SpeechRecognition = FakeRecognition;
        w.webkitSpeechRecognition = FakeRecognition;
      }

      if (speech === "denied" && navigator.mediaDevices) {
        navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException("Permission denied", "NotAllowedError"));
      }

      if (fastAudio) {
        // Headless has no Hindi voice and audio is slow; finish every utterance/clip quickly.
        const synth = w.speechSynthesis;
        if (synth) {
          synth.speak = (u: any) => {
            setTimeout(() => { u.onstart?.(new Event("start")); u.dispatchEvent?.(new Event("start")); }, 5);
            setTimeout(() => { u.onend?.(new Event("end")); u.dispatchEvent?.(new Event("end")); }, 40);
          };
          synth.getVoices = () => [{ lang: "hi-IN", name: "e2e Hindi", voiceURI: "e2e-hi", default: true, localService: true }];
        }
        const origPlay = HTMLMediaElement.prototype.play;
        HTMLMediaElement.prototype.play = function (this: HTMLMediaElement) {
          const el = this;
          setTimeout(() => { el.dispatchEvent(new Event("playing")); el.dispatchEvent(new Event("ended")); }, 40);
          return Promise.resolve();
        };
        void origPlay;
      }
    },
    { speech, fastAudio },
  );
}
