import hi from "./hi.json";
import en from "./en.json";

export type Lang = "hi" | "en";
export type StringKey = keyof typeof hi;

const tables: Record<Lang, Record<StringKey, string>> = { hi, en };

export function t(lang: Lang, key: StringKey): string {
  return tables[lang][key] ?? tables.hi[key] ?? key;
}
