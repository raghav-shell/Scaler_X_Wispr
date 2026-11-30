import type { ReactNode } from "react";
import { brandName } from "../brand";
import { useLang } from "../i18n";
import { useApp } from "../conversation/AppContext";
import { ControlsBar } from "./ControlsBar";
import { NetworkBanner } from "./NetworkBanner";
import { VoicePill } from "./VoicePill";
import { DemoBar } from "./DemoBar";

/** Layout for every conversation screen after consent: header, content, controls at the thumb. */
export function ScreenShell({ children, header }: { children: ReactNode; header?: ReactNode }) {
  const lang = useLang();
  const { conv } = useApp();
  return (
    <div data-screen={conv.response?.screen ?? "home"} className="mx-auto flex h-dvh max-h-dvh w-full max-w-md flex-col overflow-hidden">
      <header className="flex min-h-14 shrink-0 items-center justify-between gap-2 px-4 pt-3">
        <span className="min-w-0 truncate text-xl font-bold text-brand">
          {brandName(lang)}
        </span>
        <VoicePill />
      </header>
      <DemoBar />
      <main className="flex min-h-0 flex-1 flex-col gap-5 overflow-y-auto px-4 py-4">
        {header}
        <NetworkBanner />
        {children}
      </main>
      <ControlsBar />
    </div>
  );
}
