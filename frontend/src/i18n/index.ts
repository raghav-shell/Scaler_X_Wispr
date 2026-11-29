// UI strings live only in hi.json / en.json / kn.json (CLAUDE.md §8). Server text (prompts,
// tiles, causes) arrives in the response (hi + en, plus optional *_kn) and is picked with `pick`.
// Kannada (DECISIONS #65/#66): a kn session shows *_kn first and English second; a missing
// kn value falls back to Hindi.
import { createContext, useContext } from "react";
import hi from "./hi.json";
import en from "./en.json";
import kn from "./kn.json";

export type Lang = "hi" | "en" | "kn";
export type StringKey = keyof typeof hi;
export const LANGS: readonly Lang[] = ["kn", "hi", "en"];

const tables: Record<Lang, Record<StringKey, string>> = { hi, en, kn };

export function t(lang: Lang, key: StringKey, vars?: Record<string, string | number>): string {
  let s = tables[lang][key] ?? tables.hi[key] ?? key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.split(`{${k}}`).join(String(v));
  return s;
}

export function hasKey(key: string): key is StringKey {
  return key in tables.hi;
}

/** Choose the text for the UI language from a server pair (+ optional Kannada). */
export function pick(
  lang: Lang,
  textHi: string | null | undefined,
  textEn: string | null | undefined,
  textKn?: string | null,
): string {
  if (lang === "kn") return (textKn || textHi || textEn) ?? "";
  return (lang === "en" ? textEn || textHi : textHi || textEn) ?? "";
}

/** The English line shown under the primary text in a kn session ("Kannada first, English second"). */
export function second(lang: Lang, textEn: string | null | undefined, primary?: string): string | null {
  if (lang !== "kn" || !textEn) return null;
  return textEn === primary ? null : textEn;
}

/** BCP-47 tag for dates and the `lang` attribute. */
export function locale(lang: Lang): string {
  return lang === "en" ? "en-IN" : `${lang}-IN`;
}

/** Spoken/shown message for an ErrorResponse.prompt_key. */
export function errorText(lang: Lang, promptKey: string | null | undefined): string {
  const k = `err_${promptKey ?? "generic"}`;
  return hasKey(k) ? t(lang, k) : t(lang, "err_generic");
}

export const LangContext = createContext<Lang>("hi");

export function useLang(): Lang {
  return useContext(LangContext);
}

export function useT(): (key: StringKey, vars?: Record<string, string | number>) => string {
  const lang = useLang();
  return (key, vars) => t(lang, key, vars);
}
