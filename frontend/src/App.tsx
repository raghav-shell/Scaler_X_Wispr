import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { DemoScriptInfo, DemoTurn, TurnResponse } from "./api/client";
import { Ctx, type AppCtx, type DemoStatus, type View } from "./conversation/AppContext";
import { loadAudioManifest } from "./conversation/localPrompts";
import { ScreenRouter } from "./conversation/ScreenRouter";
import { useConversation } from "./conversation/useConversation";
import { useVoiceDriver } from "./conversation/useVoiceDriver";
import { VoiceHub } from "./conversation/voiceHub";
import { hasKey, LangContext, pick, t, type Lang } from "./i18n";
import { DemoPicker } from "./screens/DemoPicker";
import { Providers } from "./screens/Providers";
import { Saved } from "./screens/Saved";

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
// Demo pacing at 1.5x (DECISIONS #71): the caption pause between turns is 1100 ms / 1.5.
// Speech speed itself is the voice controller's demo mode.
const DEMO_PAUSE_MS = 730;
const NO_DEMO: DemoStatus = { running: false, finished: false, scriptId: null, caption: null };

function caption(lang: Lang, turn: DemoTurn, resp: TurnResponse | null): string {
  if (lang === "en" && turn.caption_en) return turn.caption_en;
  if (turn.kind === "tile") {
    const tile = (resp?.options ?? []).find((o) => o.id === turn.tile_id);
    return `${t(lang, "demo_user_tapped")} ${tile ? pick(lang, tile.label_hi, tile.label_en, tile.label_kn) : turn.tile_id}`;
  }
  if (turn.kind === "control") {
    const key = `ctl_${turn.control}`;   // "Dobara" / "Peeche"… not the raw control id
    return `${t(lang, "demo_user_tapped")} ${hasKey(key) ? t(lang, key) : turn.control}`;
  }
  return `${t(lang, "demo_user_said")} “${turn.text ?? ""}”`;
}

export default function App() {
  const conv = useConversation();
  const hub = useMemo(() => new VoiceHub(conv.lang, conv.mode === "demo"), []); // eslint-disable-line react-hooks/exhaustive-deps
  const voice = useVoiceDriver(conv, hub);
  const [uiLang, setUiLang] = useState<Lang>(conv.lang);
  const [view, setView] = useState<View>("flow");
  const [demo, setDemo] = useState<DemoStatus>(NO_DEMO);
  const demoRun = useRef(0);
  const convRef = useRef(conv);
  convRef.current = conv;
  const viewRef = useRef(view);
  viewRef.current = view;

  useEffect(() => {
    void loadAudioManifest();
  }, []);

  // Speech always follows the session language. The on-screen language (uiLang) follows it
  // too, except in helper mode with English UI chosen (W2): text-only English, voice stays hi/kn.
  useEffect(() => {
    hub.setLang(conv.lang);
    if (!(conv.helper && uiLang === "en")) setUiLang(conv.lang);
  }, [conv.lang, conv.helper, uiLang, hub]);

  useEffect(() => {
    document.documentElement.lang = uiLang;
  }, [uiLang]);

  const ensureUnlocked = useCallback(() => {
    if (!hub.unlocked) void hub.unlock();
  }, [hub]);

  // ANY tap unlocks audio (capture phase, inside the user gesture). After a page refresh audio is
  // locked again, and some buttons (e.g. Repeat in the controls bar) send their turn directly, so
  // per-button unlocks missed them and the app stayed silent (found in a real Chrome run, 30 Nov).
  useEffect(() => {
    const onTap = () => {
      if (!hub.unlocked) void hub.unlock();
    };
    document.addEventListener("click", onTap, { capture: true });
    document.addEventListener("touchend", onTap, { capture: true });
    return () => {
      document.removeEventListener("click", onTap, { capture: true });
      document.removeEventListener("touchend", onTap, { capture: true });
    };
  }, [hub]);

  const tapTile = useCallback(
    (id: string) => {
      ensureUnlocked();
      voice.stop();
      void convRef.current.sendTile(id);
    },
    [ensureUnlocked, voice],
  );

  const control = useCallback<AppCtx["control"]>(
    (c) => {
      ensureUnlocked();
      voice.stop();
      void convRef.current.sendControl(c);
    },
    [ensureUnlocked, voice],
  );

  const chooseLang = useCallback(
    (next: Lang) => {
      voice.stop(); // no unlock here: nothing is spoken before consent (docs/08 S1)
      if (convRef.current.helper && next === "en") {
        // Helper reads English on screen; the person still hears hi/kn (W2).
        setUiLang("en");
        return;
      }
      setUiLang(next);
      hub.setLang(next);
      convRef.current.setLang(next);
    },
    [hub, voice],
  );

  // Browser back button = ⬅ Peeche (docs/08 §6). A guard history entry catches it.
  // Pushed ONCE: `voice` is a new object every render (the level meter re-renders ~20×/s while
  // listening), so depending on it flooded the history with guard entries. Read it via a ref.
  const voiceRef = useRef(voice);
  voiceRef.current = voice;
  useEffect(() => {
    history.pushState({ hs: 1 }, "");
    const onPop = () => {
      const c = convRef.current;
      if (viewRef.current !== "flow") setView("flow");
      else if (c.response && (c.response.controls ?? []).includes("back") && !c.pending) {
        voiceRef.current.stop();
        void c.sendControl("back");
      } else if (!c.response || c.response.screen === "consent") {
        history.back(); // nothing to undo: let the browser leave
        return;
      }
      history.pushState({ hs: 1 }, "");
    };
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);

  // ── Demo player (docs/08 §8) ──────────────────────────────────────────
  const startDemo = useCallback(
    (script: DemoScriptInfo, misheard: boolean) => {
      void hub.unlock(); // the card tap is the user gesture
      hub.setDemo(true);
      const my = ++demoRun.current;
      // The script decides its starting language (G1-KN starts in Kannada, DECISIONS #70).
      const lang: Lang = script.lang ?? convRef.current.lang;
      setDemo({ running: true, finished: false, scriptId: script.id, caption: null });
      setView("flow");
      (async () => {
       try {
        let resp = await convRef.current.start({ demoScriptId: script.id, lang, helper: false });
        const turns = (misheard && script.turns_misheard?.length ? script.turns_misheard : script.turns) ?? [];
        for (const raw of turns) {
          if (my !== demoRun.current) return;
          if (!resp) break; // a failed turn ends the demo visibly (Stop → finished), never hangs
          await voice.speakResponse(resp);
          if (my !== demoRun.current) return;
          // Scripts may start after consent: accept it with the first consent tile.
          if (resp.screen === "consent" && raw.kind !== "tile" && resp.options?.[0]) {
            resp = await convRef.current.sendTile(resp.options[0].id);
            if (!resp) break;
            await voice.speakResponse(resp);
          }
          const turn: DemoTurn = raw.kind === "speech" ? { ...raw, stt_source: raw.stt_source ?? "demo" } : raw;
          setDemo((d) => ({ ...d, caption: caption(convRef.current.lang, turn, resp) }));
          await sleep(DEMO_PAUSE_MS);
          if (my !== demoRun.current) return;
          resp = await convRef.current.send(turn);
          // A slow or dropped turn (e.g. a cold container) must not end the demo silently:
          // retry the same turn_id once (idempotent on the server).
          if (!resp && my === demoRun.current) {   // (net state may not have re-rendered yet: always retry once)
            await sleep(1000);
            resp = await convRef.current.retry();
          }
        }
        if (my !== demoRun.current) return;
        if (resp) await voice.speakResponse(resp);
       } finally {
        if (my === demoRun.current) setDemo((d) => ({ ...d, running: false, finished: true }));
       }
      })();
    },
    [hub, voice],
  );

  const stopDemo = useCallback(() => {
    demoRun.current++;
    voice.stop();
    setDemo((d) => ({ ...d, running: false, finished: true }));
  }, [voice]);

  const tryLive = useCallback(() => {
    demoRun.current++;
    voice.stop();
    hub.setDemo(false);
    void hub.unlock();
    setDemo(NO_DEMO);
    setView("flow");
    void convRef.current.start({ demoScriptId: null });
  }, [hub, voice]);

  // A page refreshed in the middle of a demo resumes in demo mode with no player running
  // (no speech, demo input that never hears anything). Go back to a normal live session.
  useEffect(() => {
    if (convRef.current.mode === "demo" && demoRun.current === 0) {
      hub.setDemo(false);
      void convRef.current.start({ demoScriptId: null });
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // The input mode and voice support are read from hub.current.capabilities while rendering;
  // re-render when they change (they load asynchronously after the first paint).
  const [, setCapsTick] = useState(0);
  useEffect(() => hub.onCapabilities(() => setCapsTick((n) => n + 1)), [hub]);

  const ctx: AppCtx = { conv, voice, hub, view, setView, demo, tapTile, control, chooseLang, startDemo, stopDemo, tryLive };

  return (
    <LangContext.Provider value={uiLang}>
      <Ctx.Provider value={ctx}>
        <div
          lang={uiLang}
          data-input-mode={voice.micDenied ? "tiles-only" : hub.current.capabilities.inputMode}
          className="min-h-dvh w-full"
        >
          {view === "saved" ? <Saved /> : view === "demo" ? <DemoPicker /> : view === "providers" ? <Providers /> : <ScreenRouter />}
        </div>
      </Ctx.Provider>
    </LangContext.Provider>
  );
}
