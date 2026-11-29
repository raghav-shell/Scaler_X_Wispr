import { useT } from "../i18n";

/** "Sawal n / 3" with dots (docs/08 S4). The total is the maximum; finishing early is fine. */
export function ProgressDots({ index, max }: { index: number; max: number }) {
  const t = useT();
  if (!index || !max) return null;
  return (
    <div className="flex items-center gap-3" aria-label={t("question_progress", { n: index, max })}>
      <span className="text-xl font-bold text-brand">{t("question_progress", { n: index, max })}</span>
      <span className="flex gap-2" aria-hidden="true">
        {Array.from({ length: max }, (_, i) => (
          <span
            key={i}
            className={`h-4 w-4 rounded-full border-2 border-brand ${i < index ? "bg-brand" : "bg-transparent"}`}
          />
        ))}
      </span>
    </div>
  );
}
