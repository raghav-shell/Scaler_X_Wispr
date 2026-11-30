// The conversation state: the last TurnResponse plus the plumbing to send turns.
// No business rules here: the server decides the next screen (DECISIONS #25).
// - seq counter + new turn_id per turn; network retries reuse the same turn_id (client.ts);
// - sessionStorage keeps session_id + the client's own sent requests (redacted);
// - refresh → GET /api/session/{id}; 404 session_not_found → new session + replay (docs/03 §3.4).
import { useCallback, useEffect, useRef, useState } from "react";
import {
  ApiError,
  NetworkError,
  createSession,
  getSession,
  isOnline,
  newTurnId,
  onOnlineChange,
  postTurn,
  type Control,
  type DemoTurn,
  type TurnRequest,
  type TurnResponse,
} from "../api/client";
import type { Lang } from "../i18n";
import type { Heard } from "../voice/types";
import {
  clearPersisted,
  loadPersisted,
  maskDigits,
  savePersisted,
  testerTagFromUrl,
  type Persisted,
  type StoredRequest,
} from "./persist";

export type NetState =
  | { kind: "ok" }
  | { kind: "retrying"; attempt: number }
  | { kind: "failed"; promptKey: string };

export type Mode = "live" | "demo";

export interface StartOptions {
  helper?: boolean;
  demoScriptId?: string | null;
  lang?: Lang;
}

export interface Conversation {
  response: TurnResponse | null;
  /** Increments on every new response (drives playback). */
  version: number;
  lang: Lang;
  helper: boolean;
  mode: Mode;
  booting: boolean;
  bootFailed: boolean;
  pending: boolean;
  /** A turn has been in flight for more than 0.8 s (docs/08 S5). */
  slow: boolean;
  net: NetState;
  offline: boolean;
  /** prompt_key of a non-network API error to show/speak. */
  errorKey: string | null;
  micExplained: boolean;
  start(opts?: StartOptions): Promise<TurnResponse | null>;
  send(turn: DemoTurn): Promise<TurnResponse | null>;
  sendTile(tileId: string): Promise<TurnResponse | null>;
  sendControl(control: Control): Promise<TurnResponse | null>;
  sendHeard(heard: Heard, kind: "speech" | "status_text"): Promise<TurnResponse | null>;
  sendTyped(text: string, kind: "text" | "status_text"): Promise<TurnResponse | null>;
  retry(): Promise<TurnResponse | null>;
  setLang(lang: Lang): void;
  setMode(mode: Mode): void;
  setMicExplained(): void;
  clearError(): void;
}

const SLOW_MS = 800;
const NO_REPLAY: ReadonlySet<string> = new Set(["repeat", "switch_lang"]);

function freshPersisted(lang: Lang, helper: boolean, demoScriptId: string | null): Persisted {
  return {
    v: 1,
    sessionId: null,
    lang,
    helper,
    tester: testerTagFromUrl(),
    demoScriptId,
    seq: 0,
    requests: [],
    micExplained: false,
  };
}

function toRequest(r: StoredRequest, sessionId: string, seq: number): TurnRequest {
  return {
    session_id: sessionId,
    turn_id: r.turn_id,
    seq,
    kind: r.kind,
    text: r.text ?? null,
    confidence: r.confidence ?? null,
    stt_source: r.stt_source ?? null,
    tile_id: r.tile_id ?? null,
    control: r.control ?? null,
    dtmf: r.dtmf ?? null,
    lang_target: r.lang_target ?? null,
  };
}

const isLang = (x: unknown): x is Lang => x === "hi" || x === "en" || x === "kn";

export function useConversation(): Conversation {
  const initial = useRef<Persisted | null>(null);
  if (initial.current === null) initial.current = loadPersisted() ?? freshPersisted("en", false, null);
  const p = useRef<Persisted>(initial.current);

  const [response, setResponse] = useState<TurnResponse | null>(null);
  const [version, setVersion] = useState(0);
  const [lang, setLangState] = useState<Lang>(p.current.lang);
  const [helper, setHelper] = useState(p.current.helper);
  const [mode, setModeState] = useState<Mode>(p.current.demoScriptId ? "demo" : "live");
  const [booting, setBooting] = useState(true);
  const [bootFailed, setBootFailed] = useState(false);
  const [pending, setPending] = useState(false);
  const [slow, setSlow] = useState(false);
  const [net, setNet] = useState<NetState>({ kind: "ok" });
  const [offline, setOffline] = useState(!isOnline());
  const [errorKey, setErrorKey] = useState<string | null>(null);
  const [micExplained, setMicExplainedState] = useState(p.current.micExplained);

  const inflight = useRef(false);
  const failed = useRef<{ req: StoredRequest; seq: number } | null>(null);
  const booted = useRef(false);
  const langQueued = useRef<Lang | null>(null);
  const startGen = useRef(0);

  const persist = useCallback(() => savePersisted(p.current), []);

  const show = useCallback((resp: TurnResponse, adoptLang = false) => {
    // The session language is the server's (TurnResponse.lang). We adopt it on resume and
    // on a switch_lang reply; other replies keep the local choice so a tap that races a
    // language switch cannot flip the UI back.
    if (adoptLang && isLang(resp.lang) && resp.lang !== p.current.lang) {
      p.current.lang = resp.lang;
      savePersisted(p.current);
      setLangState(resp.lang);
    }
    setResponse(resp);
    setVersion((v) => v + 1);
  }, []);

  const newSession = useCallback(async (): Promise<TurnResponse> => {
    const cur = p.current;
    const resp = await createSession({
      lang: cur.lang,
      helper_mode: cur.helper,
      channel: "web",
      demo_script_id: cur.demoScriptId,
      tester_tag: cur.tester,
    });
    cur.sessionId = resp.session_id;
    cur.seq = resp.seq ?? 0;
    persist();
    return resp;
  }, [persist]);

  /** Server lost the session: create a new one and replay our own requests in order. */
  const recover = useCallback(async (): Promise<TurnResponse> => {
    let last = await newSession();
    const cur = p.current;
    for (const r of cur.requests) {
      const seq = cur.seq + 1;
      r.turn_id = newTurnId();
      last = await postTurn(toRequest(r, cur.sessionId!, seq));
      cur.seq = seq;
    }
    persist();
    return last;
  }, [newSession, persist]);

  const commit = useCallback(
    (req: StoredRequest, seq: number, resp: TurnResponse) => {
      const cur = p.current;
      cur.seq = Math.max(seq, resp.seq ?? seq);
      if (!(req.kind === "control" && req.control && NO_REPLAY.has(req.control))) {
        const text = req.text == null ? null : maskDigits(resp.transcript_redacted ?? req.text);
        cur.requests.push({ ...req, text });
        if (cur.requests.length > 80) cur.requests.splice(0, cur.requests.length - 80);
      }
      persist();
      show(resp, req.kind === "control" && req.control === "switch_lang");
    },
    [persist, show],
  );

  const doSend = useCallback(
    async (req: StoredRequest, fixedSeq?: number): Promise<TurnResponse | null> => {
      if (inflight.current) return null;
      inflight.current = true;
      // A new session started (demo card, restart) while this turn was in flight must not get this
      // turn's reply written into it (it belonged to the old session).
      const gen0 = startGen.current;
      setPending(true);
      setErrorKey(null);
      const timer = setTimeout(() => setSlow(true), SLOW_MS);
      try {
        if (!p.current.sessionId) show(await newSession());
        const seq = fixedSeq ?? p.current.seq + 1;
        let resp: TurnResponse;
        try {
          resp = await postTurn(toRequest(req, p.current.sessionId!, seq), {
            onRetry: (attempt) => setNet({ kind: "retrying", attempt }),
          });
        } catch (e) {
          if (e instanceof ApiError && e.code === "session_not_found") {
            await recover();
            const s2 = p.current.seq + 1;
            resp = await postTurn(toRequest(req, p.current.sessionId!, s2));
            if (gen0 !== startGen.current) return null;
            failed.current = null;
            setNet({ kind: "ok" });
            commit(req, s2, resp);
            return resp;
          }
          throw e;
        }
        if (gen0 !== startGen.current) return null;
        failed.current = null;
        setNet({ kind: "ok" });
        commit(req, seq, resp);
        return resp;
      } catch (e) {
        if (gen0 !== startGen.current) return null; // the old session's error is not this one's
        if (e instanceof ApiError && e.code === "stale_turn") {
          // A duplicate tap: resync with the server's latest response.
          try {
            const latest = await getSession(p.current.sessionId!);
            p.current.seq = Math.max(p.current.seq, latest.seq ?? 0);
            persist();
            show(latest);
            setNet({ kind: "ok" });
            return latest;
          } catch {
            return null;
          }
        }
        if (e instanceof NetworkError || (e instanceof ApiError && e.retryable)) {
          failed.current = { req, seq: fixedSeq ?? p.current.seq + 1 };
          setNet({ kind: "failed", promptKey: e instanceof ApiError ? e.promptKey : "network_retry" });
          return null;
        }
        setErrorKey(e instanceof ApiError ? e.promptKey : "error_generic");
        return null;
      } finally {
        clearTimeout(timer);
        if (gen0 === startGen.current) {   // a newer session owns the flags now
          inflight.current = false;
          setPending(false);
          setSlow(false);
        }
      }
    },
    [commit, newSession, persist, recover, show],
  );

  const send = useCallback(
    (turn: DemoTurn & { lang_target?: Lang | null }) => doSend({ ...turn, turn_id: newTurnId() }),
    [doSend],
  );

  const sendTile = useCallback((tileId: string) => send({ kind: "tile", tile_id: tileId, stt_source: null }), [send]);

  const sendControl = useCallback(
    (control: Control) => send({ kind: "control", control, stt_source: null }),
    [send],
  );

  const sendHeard = useCallback(
    (heard: Heard, kind: "speech" | "status_text") =>
      send({ kind, text: heard.text, confidence: heard.confidence, stt_source: heard.source }),
    [send],
  );

  const sendTyped = useCallback(
    (text: string, kind: "text" | "status_text") =>
      send({ kind, text, confidence: null, stt_source: "typed" }),
    [send],
  );

  const retry = useCallback(async () => {
    const f = failed.current;
    if (!f) return null;
    setNet({ kind: "retrying", attempt: 1 });
    return doSend(f.req, f.seq); // same turn_id → idempotent on the server
  }, [doSend]);

  const start = useCallback(
    async (opts: StartOptions = {}): Promise<TurnResponse | null> => {
      const my = ++startGen.current;
      inflight.current = false; // an old session's turn still in flight must not block this one
      setPending(false);
      const cur = p.current;
      const l = opts.lang ?? cur.lang;
      const h = opts.helper ?? cur.helper;
      clearPersisted();
      p.current = freshPersisted(l, h, opts.demoScriptId ?? null);
      p.current.micExplained = cur.micExplained;
      setHelper(h);
      setLangState(l);
      setModeState(opts.demoScriptId ? "demo" : "live");
      failed.current = null;
      setNet({ kind: "ok" });
      setErrorKey(null);
      // A start superseded by a newer one (e.g. the boot session still loading on a cold
      // server when a demo card is tapped) must not overwrite the newer session's screen.
      try {
        const resp = await newSession();
        if (my !== startGen.current) return null;
        setBootFailed(false);
        show(resp);
        return resp;
      } catch {
        if (my !== startGen.current) return null;
        setBootFailed(true);
        setResponse(null);
        return null;
      } finally {
        if (my === startGen.current) setBooting(false);
      }
    },
    [newSession, show],
  );

  // Boot: resume a stored session, else create one. Guarded for StrictMode double effects.
  useEffect(() => {
    if (booted.current) return;
    booted.current = true;
    const cur = p.current;
    if (!cur.sessionId) {
      void start();
      return;
    }
    (async () => {
      try {
        show(await getSession(cur.sessionId!), true);
      } catch (e) {
        if (e instanceof ApiError && e.code === "session_not_found") {
          try {
            show(await recover());
          } catch {
            await start();
            return;
          }
        } else {
          setBootFailed(true);
        }
      }
      setBooting(false);
    })();
  }, [recover, show, start]);

  useEffect(() => onOnlineChange((on) => setOffline(!on)), []);

  const setLang = useCallback(
    (l: Lang) => {
      if (l === p.current.lang) return;
      p.current.lang = l;
      persist();
      setLangState(l);
      if (!p.current.sessionId) return; // the next session is created in `l`
      if (inflight.current) langQueued.current = l; // sent when the current turn returns
      else void send({ kind: "control", control: "switch_lang", stt_source: null, lang_target: l });
    },
    [persist, send],
  );

  // A language chosen while a turn was in flight is sent as soon as it returns.
  useEffect(() => {
    const l = langQueued.current;
    if (pending || !l) return;
    langQueued.current = null;
    if (p.current.sessionId && l === p.current.lang)
      void send({ kind: "control", control: "switch_lang", stt_source: null, lang_target: l });
  }, [pending, send]);

  const setMode = useCallback((m: Mode) => setModeState(m), []);

  const setMicExplained = useCallback(() => {
    p.current.micExplained = true;
    persist();
    setMicExplainedState(true);
  }, [persist]);

  const clearError = useCallback(() => setErrorKey(null), []);

  return {
    response,
    version,
    lang,
    helper,
    mode,
    booting,
    bootFailed,
    pending,
    slow,
    net,
    offline,
    errorKey,
    micExplained,
    start,
    send,
    sendTile,
    sendControl,
    sendHeard,
    sendTyped,
    retry,
    setLang,
    setMode,
    setMicExplained,
    clearError,
  };
}
