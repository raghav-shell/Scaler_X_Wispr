import { useEffect, useState } from "react";
import { getProviders, type Providers } from "../api/client";
import { t, type Lang } from "../i18n";

export function StatusChip({ lang }: { lang: Lang }) {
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

  const lines = failed
    ? [t(lang, "status_error")]
    : providers
      ? providers.notes ?? []
      : [t(lang, "status_loading")];

  return (
    <div role="status" aria-live="polite" className="rounded-2xl bg-white/80 px-4 py-2 text-base text-ink/80 shadow-sm">
      {lines.map((line) => (
        <p key={line}>{line}</p>
      ))}
    </div>
  );
}
