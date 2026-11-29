import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { DemoScriptInfo, DemoTurn, TurnResponse } from "./api/client";
import { Ctx, type AppCtx, type DemoStatus, type View } from "./conversation/AppContext";
import { loadAudioManifest } from "./conversation/localPrompts";
import { ScreenRouter } from "./conversation/ScreenRouter";
import { useConversation } from "./conversation/useConversation";
import { useVoiceDriver } from "./conversation/useVoiceDriver";
import { VoiceHub } from "./conversation/voiceHub";
import { LangContext, pick, t, type Lang } from "./i18n";
import { DemoPicker } from "./screens/DemoPicker";
import { Providers } from "./screens/Providers";
import { Saved } from "./screens/Saved";

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const NO_DEMO: DemoStatus = { running: false, finished: false, scriptId: null, caption: null };

function caption(lang: Lang, turn: DemoTurn, resp: TurnResponse | null): string {
  if (lang === "en" && turn.caption_en) return turn.caption_en;
  if (turn.kind === "tile") {
    const tile = (resp?.options ?? []).find((o) => o.id === turn.tile_id);
    return `${t(lang, "demo_user_tapped")} ${tile ? pick(lang, tile.label_hi, tile.label_en) : turn.tile_id}`;
  }
  if (turn.kind === "control") return `${t(lang, "demo_user_tapped")} ${turn.control}`;
  return `${t(lang, "demo_user_said")} “${turn.text ?? ""}”`;
}

export default function App() {
  const conv = useConversation();
  const hub = useMemo(() => new VoiceHub(conv.lang, conv.mode === "demo"), []); // eslint-disable-line react-hooks/exhaustive-deps
  const voice = useVoiceDriver(conv, hub);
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

  useEffect(() => {
    document.documentElement.lang = conv.lang;
    hub.setLang(conv.lang);
  }, [conv.lang, hub]);

  const ensureUnlocked = useCallback(() => {
    if (!hub.unlocked) void hub.unlock();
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

  const toggleLang = useCallback(() => {
    const next: Lang = convRef.current.lang === "hi" ? "en" : "hi";
    voice.stop();
    hub.setLang(next);
    convRef.current.setLang(next);
  }, [hub, voice]);

  // Browser back button = ⬅ Peeche (docs/08 §6). A guard history entry catches it.
  useEffect(() => {
    history.pushState({ hs: 1 }, "");
    const onPop = () => {
      const c = convRef.current;
      if (viewRef.current !== "flow") setView("flow");
      else if (c.response && (c.response.controls ?? []).includes("back") && !c.pending) {
        voice.stop();
        void c.sendControl("back");
      } else if (!c.response || c.response.screen === "consent") {
        history.back(); // nothing to undo: let the browser leave
        return;
      }
      history.pushState({ hs: 1 }, "");
    };
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, [voice]);

  // ── Demo player (docs/08 §8) ──────────────────────────────────────────
  const startDemo = useCallback(
    (script: DemoScriptInfo, misheard: boolean) => {
      void hub.unlock(); // the card tap is the user gesture
      hub.setDemo(true);
      const my = ++demoRun.current;
      const lang = convRef.current.lang;
      setDemo({ running: true, finished: false, scriptId: script.id, caption: null });
      setView("flow");
      (async () => {
        let resp = await convRef.current.start({ demoScriptId: script.id, lang, helper: false });
        const turns = (misheard && script.turns_misheard?.length ? script.turns_misheard : script.turns) ?? [];
        for (const raw of turns) {
          if (my !== demoRun.current || !resp) return;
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
          await sleep(1100);
          if (my !== demoRun.current) return;
          resp = await convRef.current.send(turn);
        }
        if (my !== demoRun.current) return;
        if (resp) await voice.speakResponse(resp);
        if (my === demoRun.current) setDemo((d) => ({ ...d, running: false, finished: true }));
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

  const ctx: AppCtx = { conv, voice, hub, view, setView, demo, tapTile, control, toggleLang, startDemo, stopDemo, tryLive };

  return (
    <LangContext.Provider value={conv.lang}>
      <Ctx.Provider value={ctx}>
        <div
          lang={conv.lang}
          data-input-mode={voice.micDenied ? "tiles-only" : hub.current.capabilities.inputMode}
          className="min-h-dvh w-full"
        >
          {view === "saved" ? <Saved /> : view === "demo" ? <DemoPicker /> : view === "providers" ? <Providers /> : <ScreenRouter />}
        </div>
      </Ctx.Provider>
    </LangContext.Provider>
  );
}
