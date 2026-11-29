import { WifiOff } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { errorText, useLang, useT } from "../i18n";

/** Network lost / retrying / failed + Retry (docs/08 §6), and non-network API errors. */
export function NetworkBanner() {
  const { conv } = useApp();
  const t = useT();
  const lang = useLang();
  const { net, offline, errorKey, slow } = conv;

  if (net.kind === "failed") {
    return (
      <div role="alert" data-testid="network-status" data-net="failed" className="flex flex-col gap-2 rounded-2xl border-2 border-accent bg-white p-3">
        <p className="flex items-center gap-2 text-xl font-bold">
          <WifiOff size={28} aria-hidden="true" /> {t("net_failed")}
        </p>
        <button
          type="button"
          data-action="retry"
          onClick={() => void conv.retry()}
          className="min-h-14 rounded-xl bg-accent px-4 text-xl font-bold text-white"
        >
          {t("retry")}
        </button>
      </div>
    );
  }
  if (net.kind === "retrying" || offline) {
    return (
      <div role="status" data-testid="network-status" data-net={net.kind === "retrying" ? "retrying" : "offline"} className="flex items-center gap-2 rounded-2xl bg-accent/10 p-3 text-xl font-bold text-ink">
        <WifiOff size={28} aria-hidden="true" /> {net.kind === "retrying" ? t("net_retrying") : t("offline")}
      </div>
    );
  }
  if (errorKey) {
    return (
      <div role="alert" className="flex items-center justify-between gap-2 rounded-2xl bg-accent/10 p-3">
        <p className="text-xl font-bold">{errorText(lang, errorKey)}</p>
        <button type="button" onClick={conv.clearError} className="min-h-12 rounded-xl px-3 text-xl font-bold text-brand underline">
          {t("close")}
        </button>
      </div>
    );
  }
  if (slow) {
    return (
      <div role="status" data-testid="thinking" className="flex items-center gap-3 rounded-2xl bg-brand/10 p-3 text-xl font-bold text-brand">
        <span className="h-6 w-6 animate-spin rounded-full border-4 border-brand border-t-transparent" aria-hidden="true" />
        {t("thinking")}
      </div>
    );
  }
  return null;
}
