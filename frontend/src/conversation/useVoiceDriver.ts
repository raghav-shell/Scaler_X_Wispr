// Speaks every new prompt, then opens the mic (docs/02 §13, docs/08 S2). Uses only the
// VoiceController API (via VoiceHub). Handles: mic pre-explanation before the first listen,
// mic denied → tiles-only, silence → repeat once → "tap the mic", the 0.8 s "thinking" filler,
// network-lost line, and sensitive_interrupt (stop first, then speak the warning).
import { useCallback, useEffect, useRef, useState } from "react";
import type { Prompt, TurnResponse } from "../api/client";
import type { PracticeOptions, VoiceState } from "../voice/types";
import type { Conversation } from "./useConversation";
import { localPrompt, textPrompt } from "./localPrompts";
import type { VoiceHub } from "./voiceHub";

export type MicHint = null | "tap_mic" | "mic_denied" | "no_speech_support" | "noise";

export interface VoiceDriver {
  state: VoiceState;
  level: number;
  /** Mic usable in this browser and not denied. */
  micAvailable: boolean;
  micDenied: boolean;
  hint: MicHint;
  lastHeard: string | null;
  /** Speak the current response again (local replay; no server call). */
  replay(): void;
  /** Open the mic now (MicButton tap; barge-in over speech). */
  listenNow(): void;
  /** Stop speaking and listening. */
  stop(): void;
  /** Mic stop button: end the listen and send what was heard (stop() discards it). */
  finishListening(): void;
  /** Speak one prompt (cards, documents, practice). Stops whatever was playing. */
  say(prompt: Prompt, lang?: "hi" | "en"): Promise<void>;
  /** F25 practice of the counter sentence: slow, whole or phrase by phrase. Stops whatever was playing. */
  practice(ask: Prompt, opts?: PracticeOptions): Promise<void>;
  /** Speak a whole response in order (explanation cards first). Used by the demo player. */
  speakResponse(resp: TurnResponse): Promise<void>;
}

const NO_AUTOLISTEN = new Set(["consent", "done"]);

/** The explanation screen speaks its cards in order (docs/08 S6), then the closing prompt. */
export function responsePrompts(resp: TurnResponse): Prompt[] {
  const ex = resp.explanation;
  const out: Prompt[] = [];
  if (resp.screen === "explanation" && ex) {
    out.push(ex.explain);
    out.push(textPrompt("office", ex.office_hi, ex.office_en, null, ex.office_kn));
    out.push(ex.ask);
    const dup = out.some((p) => p.key === resp.prompt.key || (p.text_hi && resp.prompt.text_hi.includes(p.text_hi)));
    if (!dup) out.push(resp.prompt);
  } else {
    out.push(resp.prompt);
  }
  return out.filter((p) => p.speak !== false && (p.text_hi || p.text_en || (p.audio_sequence ?? []).length));
}

export function useVoiceDriver(conv: Conversation, hub: VoiceHub): VoiceDriver {
  const [state, setState] = useState<VoiceState>("idle");
  const [level, setLevel] = useState(0);
  const [micDenied, setMicDenied] = useState(false);
  const [hint, setHint] = useState<MicHint>(null);
  const [lastHeard, setLastHeard] = useState<string | null>(null);
  const gen = useRef(0);
  const silences = useRef(0);
  const convRef = useRef(conv);
  convRef.current = conv;

  useEffect(() => hub.onState(setState), [hub]);
  useEffect(() => hub.onLevel(setLevel), [hub]);

  // Steady background noise (VoiceControllerExt.onNoise): show + say the hint once per screen.
  const noiseSaidFor = useRef(-1);
  const listenLoopRef = useRef<((g: number) => Promise<void>) | null>(null);
  useEffect(
    () =>
      hub.onNoise(() => {
        setHint("noise");
        if (noiseSaidFor.current === convRef.current.version) return;
        noiseSaidFor.current = convRef.current.version;
        // Speaking interrupts the open listen, so end that loop (new gen), say the hint, then listen
        // again. Before, the cancelled listen counted as silence and the prompt cut the hint off.
        const my = ++gen.current;
        void hub.play(localPrompt("noise_hint")).then(() => {
          if (my === gen.current) void listenLoopRef.current?.(my);
        });
      }),
    [hub],
  );

  const inputMode = hub.current.capabilities.inputMode;
  const micAvailable = !micDenied && inputMode !== "tiles-only";

  const speakResponse = useCallback(
    async (resp: TurnResponse) => {
      const prompts = responsePrompts(resp);
      for (let i = 0; i < prompts.length; i++) {
        const my = gen.current;
        // barge-in: the person started speaking over an EARLIER card of this same response; don't
        // start the next card (its play() would cancel that listen). Never skip the first card:
        // a listen left open from the previous screen must not silence the new prompt.
        if (i > 0 && hub.state === "listening") return;
        await hub.play(prompts[i]);
        if (my !== gen.current) return;
      }
    },
    [hub],
  );

  const listenLoop = useCallback(
    async (my: number) => {
      const c = convRef.current;
      const resp = c.response;
      if (!resp || my !== gen.current) return;
      if (!c.micExplained) {
        c.setMicExplained();
        await hub.play(localPrompt("mic_explain"));
        if (my !== gen.current) return;
      }
      try {
        const heard = await hub.listen();
        if (my !== gen.current) return;
        if (heard && heard.text.trim()) {
          silences.current = 0;
          setMicDenied(false); // permission was re-granted
          setHint(null);
          setLastHeard(heard.text);
          await convRef.current.sendHeard(heard, resp.screen === "status_text" ? "status_text" : "speech");
          return;
        }
        silences.current += 1;
        if (silences.current === 1) {
          await speakResponse(resp); // repeat the prompt once (docs/08 §6)
          if (my !== gen.current) return;
          await listenLoop(my);
        } else {
          setHint("tap_mic");
          await hub.play(localPrompt("tap_mic"));
        }
      } catch (e) {
        if (my !== gen.current) return;
        if (e instanceof Error && e.message === "mic_denied") {
          setMicDenied(true);
          setHint("mic_denied");
          await hub.play(localPrompt("mic_denied"));
        } else {
          setHint("tap_mic");
        }
      }
    },
    [hub, speakResponse],
  );
  listenLoopRef.current = listenLoop;

  const canAutoListen = useCallback(
    (resp: TurnResponse) =>
      resp.allow_voice && !NO_AUTOLISTEN.has(resp.screen) && micAvailable && hub.unlocked,
    [hub, micAvailable],
  );

  // Every new response: stop, speak, then open the mic. Demo mode is driven by the demo player.
  useEffect(() => {
    const resp = conv.response;
    if (!resp || conv.mode === "demo") return;
    const my = ++gen.current;
    hub.stopAll();
    setLastHeard(resp.transcript_redacted ?? null);
    if (resp.screen === "consent") silences.current = 0;
    (async () => {
      await speakResponse(resp);
      if (my !== gen.current) return;
      if (canAutoListen(resp)) {
        silences.current = 0;
        await listenLoop(my);
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [conv.version]);

  // "Ek second, dekh rahi hoon…" when a turn takes longer than 0.8 s.
  useEffect(() => {
    if (conv.slow && hub.unlocked) void hub.play(localPrompt("thinking"));
  }, [conv.slow, hub]);

  // Network lost: say it once per outage.
  const saidNet = useRef(false);
  useEffect(() => {
    if (conv.net.kind === "ok") saidNet.current = false;
    else if (!saidNet.current && hub.unlocked) {
      saidNet.current = true;
      void hub.play(localPrompt("network_lost"));
    }
  }, [conv.net, hub]);

  // Every action below starts from a tap. After a page refresh audio is still locked (only tile and
  // control taps used to unlock it), so the mic / replay / practice buttons unlock it too, inside the
  // same user gesture (iOS/Chrome autoplay rules).
  const unlockOnTap = useCallback(() => {
    if (!hub.unlocked) void hub.unlock();
  }, [hub]);

  const replay = useCallback(() => {
    unlockOnTap();
    const resp = convRef.current.response;
    if (!resp) return;
    const my = ++gen.current;
    hub.stopAll();
    void speakResponse(resp).then(() => {
      if (my === gen.current && canAutoListen(resp)) void listenLoop(my);
    });
  }, [canAutoListen, hub, listenLoop, speakResponse, unlockOnTap]);

  const listenNow = useCallback(() => {
    unlockOnTap();
    const my = ++gen.current;
    hub.stopAll();
    silences.current = 1; // a manual tap: on silence just show the hint
    setHint(null);
    void listenLoop(my);
  }, [hub, listenLoop, unlockOnTap]);

  const stop = useCallback(() => {
    gen.current++;
    hub.stopAll();
  }, [hub]);

  const say = useCallback(
    async (prompt: Prompt, lang?: "hi" | "en") => {
      unlockOnTap();
      ++gen.current;
      hub.stopAll();
      await hub.play(prompt, lang);
    },
    [hub, unlockOnTap],
  );

  const practice = useCallback(
    async (ask: Prompt, opts?: PracticeOptions) => {
      unlockOnTap();
      ++gen.current;
      hub.stopAll();
      await hub.playPractice(ask, opts);
    },
    [hub, unlockOnTap],
  );

  const finishListening = useCallback(() => hub.finishListening(), [hub]);

  return { state, level, micAvailable, micDenied, hint, lastHeard, replay, listenNow, stop, finishListening, say, practice, speakResponse };
}
