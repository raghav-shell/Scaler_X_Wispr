import type { Prompt } from "../api/client";
import { pick, useLang } from "../i18n";
import { EnLine } from "./EnLine";

/** The app line, large (docs/02 §13: every line spoken AND shown, ≥20px). */
export function BigText({ prompt, className = "" }: { prompt: Prompt | null | undefined; className?: string }) {
  const lang = useLang();
  if (!prompt) return null;
  return (
    <p data-testid="prompt-text" className={`hs-display text-[1.65rem] font-bold leading-[1.25] text-ink ${className}`} aria-live="polite">
      {pick(lang, prompt.text_hi, prompt.text_en, prompt.text_kn)}
      <EnLine text={prompt.text_en} className="mt-1" />
    </p>
  );
}
