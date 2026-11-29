import { useState } from "react";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";

/** Mic help: "tap the mic", mic denied (+ how to re-enable), no speech support. */
export function MicHints() {
  const { voice, hub } = useApp();
  const t = useT();
  const [help, setHelp] = useState(false);
  const noSupport = hub.current.capabilities.inputMode === "tiles-only" && !voice.micDenied;
  const text = voice.micDenied
    ? t("hint_mic_denied")
    : noSupport
      ? t("hint_no_speech")
      : voice.hint === "tap_mic"
        ? t("hint_tap_mic")
        : voice.hint === "noise"
          ? t("hint_noise")
          : null;
  if (!text) return null;
  return (
    <div className="rounded-2xl bg-brand/10 p-3 text-xl" role="status">
      <p>{text}</p>
      {voice.micDenied && (
        <>
          <button
            type="button"
            className="mt-1 min-h-12 text-xl font-bold text-brand underline"
            aria-expanded={help}
            onClick={() => setHelp(!help)}
          >
            {t("mic_enable_link")}
          </button>
          {help && <p className="mt-1">{t("mic_enable_help")}</p>}
        </>
      )}
    </div>
  );
}
