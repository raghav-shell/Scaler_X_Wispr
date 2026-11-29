import { useEffect, useState } from "react";
import { getProviders, type Providers } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";

/** What is running (for helpers and judges, docs/08 S0): providers notes + input mode. */
export function StatusChip() {
  const { hub } = useApp();
  const t = useT();
  const [providers, setProviders] = useState<Providers | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const ctrl = new AbortController();
    getProviders(ctrl.signal)
      .then(setProviders)
      .catch((e: unknown) => {
        if (!(e instanceof DOMException && e.name === "AbortError")) setFailed(true);
      });
    return () => ctrl.abort();
  }, []);

  const mode = hub.current.capabilities.inputMode;
  const lines = failed ? [t("prov_failed")] : providers ? (providers.notes ?? []) : [t("app_loading")];
  return (
    <div role="status" className="rounded-2xl bg-white/80 px-4 py-2 text-base text-ink/80 shadow-sm">
      {providers && (
        <p className="font-bold">
          {providers.stt} · {providers.tts} · {providers.llm} · {mode}
        </p>
      )}
      {lines.map((line) => (
        <p key={line} className="break-words">
          {line}
        </p>
      ))}
    </div>
  );
}
