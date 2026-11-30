// Shared app context: the conversation, the voice driver and a few UI flags.
import { createContext, useContext } from "react";
import type { DemoScriptInfo } from "../api/client";
import type { Lang } from "../i18n";
import type { Conversation } from "./useConversation";
import type { VoiceDriver } from "./useVoiceDriver";
import type { VoiceHub } from "./voiceHub";

export type View = "flow" | "saved" | "demo" | "providers";

export interface DemoStatus {
  running: boolean;
  finished: boolean;
  scriptId: string | null;
  caption: string | null;
}

export interface AppCtx {
  conv: Conversation;
  voice: VoiceDriver;
  hub: VoiceHub;
  view: View;
  setView(v: View): void;
  demo: DemoStatus;
  /** Tap a server tile: stop audio first (barge-in by touch), then send. */
  tapTile(tileId: string): void;
  /** Send a global control (stops audio first). */
  control(c: Parameters<Conversation["sendControl"]>[0]): void;
  /** Language choice (kn/hi/en): switches UI + voice + server (session stays).
   *  Exception (helper mode, "en"): changes on-screen text only; speech and the server stay in the session language. */
  chooseLang(lang: Lang): void;
  /** Demo player (docs/08 §8): call inside the card tap (it unlocks audio). */
  startDemo(script: DemoScriptInfo, misheard: boolean): void;
  stopDemo(): void;
  /** End the demo and start a real live session. */
  tryLive(): void;
}

export const Ctx = createContext<AppCtx | null>(null);

export function useApp(): AppCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("useApp outside provider");
  return c;
}
