import { Clapperboard, Play, Square } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";

/** Caption strip while a demo plays (docs/08 §8): what the scripted person says/taps. */
export function DemoBar() {
  const { demo, stopDemo, tryLive, conv } = useApp();
  const t = useT();
  if (conv.mode !== "demo" && !demo.running && !demo.finished) return null;
  return (
    <div className="mx-4 mt-2 flex shrink-0 flex-col gap-2 rounded-2xl bg-ink p-3 text-white" data-testid="demo-bar">
      <p className="flex items-center gap-2 text-xl font-bold">
        <Clapperboard size={24} aria-hidden="true" />
        {demo.finished ? t("demo_done") : t("demo_running")} {demo.scriptId ? `· ${demo.scriptId}` : ""}
      </p>
      {demo.caption && (
        <p className="text-xl leading-snug" aria-live="polite">
          {demo.caption}
        </p>
      )}
      <div className="grid grid-cols-2 gap-2">
        <button
          type="button"
          data-action="try_live"
          onClick={tryLive}
          className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-accent px-2 text-xl font-bold text-white"
        >
          <Play size={22} aria-hidden="true" /> {t("demo_try_live")}
        </button>
        {demo.running ? (
          <button
            type="button"
            onClick={stopDemo}
            className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-white px-2 text-xl font-bold"
          >
            <Square size={20} aria-hidden="true" /> {t("demo_stop")}
          </button>
        ) : (
          <span />
        )}
      </div>
    </div>
  );
}
