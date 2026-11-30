import { ArrowLeft } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";

/** Header for the side views (saved / demo / providers): back to the conversation. */
export function BackBar({ title }: { title: string }) {
  const { setView } = useApp();
  const t = useT();
  return (
    <header className="flex items-center gap-2 px-4 pt-3">
      <button
        type="button"
        onClick={() => setView("flow")}
        className="hs-card flex min-h-12 shrink-0 items-center gap-1 rounded-full px-4 text-xl font-bold text-ink transition hover:-translate-x-0.5"
      >
        <ArrowLeft size={24} aria-hidden="true" /> {t("back_home")}
      </button>
      <h1 className="hs-display min-w-0 truncate text-[1.5rem] font-bold text-ink">{title}</h1>
    </header>
  );
}
