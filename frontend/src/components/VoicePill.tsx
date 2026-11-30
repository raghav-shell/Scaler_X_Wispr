import { Ear, Volume2 } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";
import { LevelMeter } from "./LevelMeter";

/** Small header indicator of speaking / listening on screens without the big mic. */
export function VoicePill() {
  const { voice } = useApp();
  const t = useT();
  if (voice.state !== "speaking" && voice.state !== "listening") return null;
  const listening = voice.state === "listening";
  return (
    <div
      role="status"
      className={`flex items-center gap-2 rounded-full px-3 py-1 text-base font-bold ${
        listening ? "bg-violet text-white shadow-[0_8px_20px_-8px_rgba(108,76,241,.8)]" : "bg-ink/8 text-ink"
      }`}
    >
      {listening ? <Ear size={22} aria-hidden="true" /> : <Volume2 size={22} aria-hidden="true" />}
      <span>{listening ? t("voice_listening") : t("voice_speaking")}</span>
      {listening && <LevelMeter rms={voice.level} active />}
    </div>
  );
}
