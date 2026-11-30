import { Mic, MicOff, Square } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";
import { LevelMeter } from "./LevelMeter";

/**
 * The big mic (≥96 px, docs/02 §6). Visible states: speaking / listening (+ level meter) /
 * idle. Tap while speaking = barge-in (stop and listen); tap while listening = stop.
 */
export function MicButton() {
  const { voice, conv } = useApp();
  const t = useT();
  const listening = voice.state === "listening";
  const speaking = voice.state === "speaking";
  const processing = voice.state === "processing" || conv.pending;

  if (!voice.micAvailable) {
    return (
      <div className="flex flex-col items-center gap-2 py-2 text-center">
        <span className="flex h-24 w-24 items-center justify-center rounded-full bg-ink/8 text-ink/60" aria-hidden="true">
          <MicOff size={44} />
        </span>
        <p className="text-xl font-bold">{t("mic_off_note")}</p>
      </div>
    );
  }

  const label = listening
    ? t("voice_listening")
    : speaking
      ? t("voice_speaking")
      : processing
        ? t("voice_processing")
        : t("voice_idle");

  return (
    <div className="flex flex-col items-center gap-2 py-2">
      <button
        type="button"
        data-testid="mic"
        aria-label={listening ? t("mic_stop") : t("mic_label")}
        aria-pressed={listening}
        onClick={() => (listening ? voice.finishListening() : voice.listenNow())}   // stop = send what was said, not discard it
        className={`relative flex h-28 w-28 items-center justify-center rounded-full text-white transition duration-300 active:scale-95 ${
          listening ? "hs-orb scale-105" : "hs-orb-idle hover:scale-[1.03]"
        }`}
      >
        {listening && (
          <>
            <span className="hs-ring absolute inset-0 rounded-full border-2 border-violet/60" aria-hidden="true" />
            <span className="hs-ring hs-ring-2 absolute inset-0 rounded-full border-2 border-violet/40" aria-hidden="true" />
          </>
        )}
        {listening ? <Square size={44} fill="currentColor" /> : <Mic size={56} />}
      </button>
      <div className="flex items-center gap-3" role="status" aria-live="polite">
        <span className={`text-xl font-bold ${listening ? "text-violet" : "text-ink/80"}`}>{label}</span>
        {listening && <LevelMeter rms={voice.level} active />}
      </div>
    </div>
  );
}
