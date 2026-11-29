import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";

/** Live transcript under the mic (redacted by the server once the turn returns). */
export function Transcript() {
  const { voice } = useApp();
  const t = useT();
  if (!voice.lastHeard) return null;
  return (
    <p className="rounded-2xl bg-white px-4 py-3 text-xl shadow-sm" aria-live="polite">
      <span className="font-bold">{t("you_said")}</span> <span className="break-words">“{voice.lastHeard}”</span>
    </p>
  );
}
