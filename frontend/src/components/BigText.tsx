import type { Prompt } from "../api/client";
import { pick, useLang } from "../i18n";

/** The app line, large (docs/02 §13: every line spoken AND shown, ≥20px). */
export function BigText({ prompt, className = "" }: { prompt: Prompt | null | undefined; className?: string }) {
  const lang = useLang();
  if (!prompt) return null;
  return (
    <p data-testid="prompt-text" className={`text-[1.6rem] font-bold leading-snug text-ink ${className}`} aria-live="polite">
      {pick(lang, prompt.text_hi, prompt.text_en)}
    </p>
  );
}
