// UI strings live only in hi.json / en.json (CLAUDE.md §8). Server text (prompts, tiles,
// causes) arrives bilingual in the response and is picked with `pick`.
import { createContext, useContext } from "react";
import hi from "./hi.json";
import en from "./en.json";

export type Lang = "hi" | "en";
export type StringKey = keyof typeof hi;

const tables: Record<Lang, Record<StringKey, string>> = { hi, en };

export function t(lang: Lang, key: StringKey, vars?: Record<string, string | number>): string {
  let s = tables[lang][key] ?? tables.hi[key] ?? key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.split(`{${k}}`).join(String(v));
  return s;
}

export function hasKey(key: string): key is StringKey {
  return key in tables.hi;
}

/** Choose the text for the UI language from a bilingual server pair. */
export function pick(lang: Lang, textHi: string | null | undefined, textEn: string | null | undefined): string {
  return (lang === "en" ? textEn || textHi : textHi || textEn) ?? "";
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
