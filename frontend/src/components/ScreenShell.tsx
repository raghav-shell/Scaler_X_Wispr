import type { ReactNode } from "react";
import { brandName } from "../brand";
import { useLang } from "../i18n";
import { useApp } from "../conversation/AppContext";
import { ControlsBar } from "./ControlsBar";
import { NetworkBanner } from "./NetworkBanner";
import { VoicePill } from "./VoicePill";
import { DemoBar } from "./DemoBar";
import { BrandMark } from "./BrandMark";

/** Layout for every conversation screen after consent: header, content, controls at the thumb. */
export function ScreenShell({ children, header }: { children: ReactNode; header?: ReactNode }) {
  const lang = useLang();
  const { conv } = useApp();
  return (
    <div className="hs-backdrop min-h-dvh w-full md:py-6">
    <div
      data-screen={conv.response?.screen ?? "home"}
      className="mx-auto flex h-dvh max-h-dvh w-full max-w-md flex-col overflow-hidden md:h-[calc(100dvh-3rem)] md:max-w-lg md:rounded-[32px] md:border md:border-white/70 md:bg-paper/80 md:shadow-[0_40px_80px_-40px_rgba(31,36,48,.45)] md:backdrop-blur-xl"
    >
      <header className="flex min-h-16 shrink-0 items-center justify-between gap-2 px-4 pt-3">
        <span className="flex min-w-0 items-center gap-2 text-ink">
          <BrandMark size={30} />
          <span className="hs-display truncate text-[1.2rem] font-bold">{brandName(lang)}</span>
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
    </div>
  );
}
