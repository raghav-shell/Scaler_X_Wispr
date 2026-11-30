import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";
import { maskForDisplay } from "../conversation/persist";

/** Live transcript under the mic (redacted by the server once the turn returns). */
export function Transcript() {
  const { voice } = useApp();
  const t = useT();
  if (!voice.lastHeard) return null;
  return (
    <p className="hs-card rounded-[22px] px-4 py-3 text-xl" aria-live="polite">
      <span className="font-bold">{t("you_said")}</span> <span className="break-words">“{maskForDisplay(voice.lastHeard)}”</span>
    </p>
  );
}
