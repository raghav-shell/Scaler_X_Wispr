import { LANGS, t, useLang, useT, type Lang } from "../i18n";

const NAME_KEY = { kn: "lang_name_kn", hi: "lang_name_hi", en: "lang_name_en" } as const;

/**
 * The 3-way language choice (ಕನ್ನಡ / हिंदी / English, F19). Each button is labelled in its
 * own language and script (an endonym), so a person can find theirs whatever is showing.
 */
export function LangChoice({
  onChoose,
  disabled,
  className = "",
}: {
  onChoose: (lang: Lang) => void;
  disabled?: boolean;
  className?: string;
}) {
  const lang = useLang();
  const tr = useT();
  return (
    <div role="group" aria-label={tr("lang_label")} className={`grid grid-cols-3 gap-1.5 ${className}`}>
      {LANGS.map((l) => {
        const on = l === lang;
        return (
          <button
            key={l}
            type="button"
            lang={l}
            data-lang={l}
            aria-pressed={on}
            disabled={disabled}
            onClick={() => onChoose(l)}
            className={`flex min-h-14 min-w-0 items-center justify-center rounded-xl border-[3px] px-0.5 text-xl font-bold disabled:opacity-50 ${
              on ? "border-brand bg-brand text-white underline underline-offset-4" : "border-brand/60 bg-white text-brand"
            }`}
          >
            <span className="whitespace-nowrap leading-tight">{t(l, NAME_KEY[l])}</span>
          </button>
        );
      })}
    </div>
  );
}
