import { second, useLang } from "../i18n";

/**
 * "Kannada first, English second" (DECISIONS #66): in a kn session, the English text shown
 * under the Kannada line. Renders nothing in hi/en sessions.
 */
export function EnLine({ text, primary, className = "" }: { text: string | null | undefined; primary?: string; className?: string }) {
  const lang = useLang();
  const en = second(lang, text, primary);
  if (!en) return null;
  return (
    <span lang="en" data-en-second="" className={`block text-xl font-normal text-ink/80 ${className}`}>
      {en}
    </span>
  );
}
