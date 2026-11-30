import { useT } from "../i18n";

/** "Sawal n / 3" with dots (docs/08 S4). The total is the maximum; finishing early is fine. */
export function ProgressDots({ index, max }: { index: number; max: number }) {
  const t = useT();
  if (!index || !max) return null;
  return (
    <div className="flex items-center gap-3" aria-label={t("question_progress", { n: index, max })}>
      <span className="text-lg font-bold text-ink/70">{t("question_progress", { n: index, max })}</span>
      <span className="flex gap-2" aria-hidden="true">
        {Array.from({ length: max }, (_, i) => (
          <span
            key={i}
            className={`h-2 w-8 rounded-full transition-colors duration-500 ${i < index ? "bg-violet" : "bg-ink/12"}`}
          />
        ))}
      </span>
    </div>
  );
}
