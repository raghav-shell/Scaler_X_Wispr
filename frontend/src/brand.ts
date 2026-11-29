// The ONLY way the UI gets the product name (shared/brand.json, CLAUDE.md §3).
import brandJson from "../../shared/brand.json";
import type { Lang } from "./i18n";

export interface Brand {
  productName: string;
  productNameHi: string;
  tagline: string;
  taglineHi: string;
  productNameKn?: string;
  taglineKn?: string;
}

export const brand: Brand = brandJson;

/** Product name for the session language (kn falls back to the English name, DECISIONS #68). */
export function brandName(lang: Lang): string {
  if (lang === "hi") return brand.productNameHi;
  if (lang === "kn") return brand.productNameKn || brand.productName;
  return brand.productName;
}

export function brandTagline(lang: Lang): string {
  if (lang === "hi") return brand.taglineHi;
  if (lang === "kn") return brand.taglineKn || brand.tagline;
  return brand.tagline;
}
