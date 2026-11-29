import type { ReactNode } from "react";
import { Volume2 } from "lucide-react";
import { useT } from "../i18n";

/** One part of the explanation; tapping it replays that part (docs/08 S6). */
export function ExplanationCard({
  title,
  icon,
  onReplay,
  children,
  tone = "plain",
}: {
  title: string;
  icon: ReactNode;
  onReplay?: () => void;
  children: ReactNode;
  tone?: "plain" | "strong";
}) {
  const t = useT();
  return (
    <section
      className={`rounded-2xl border-2 p-4 shadow-sm ${tone === "strong" ? "border-brand bg-brand/5" : "border-brand/25 bg-white"}`}
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <h2 className="flex min-w-0 items-center gap-2 text-xl font-bold text-brand">
          <span aria-hidden="true">{icon}</span>
          <span className="min-w-0">{title}</span>
        </h2>
        {onReplay && (
          <button
            type="button"
            onClick={onReplay}
            aria-label={`${t("ex_tap_to_hear")}: ${title}`}
            className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-brand/10 text-brand"
          >
            <Volume2 size={26} aria-hidden="true" />
          </button>
        )}
      </div>
      <div className="text-xl leading-snug">{children}</div>
    </section>
  );
}
