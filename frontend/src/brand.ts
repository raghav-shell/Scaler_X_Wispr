// The ONLY way the UI gets the product name (shared/brand.json, CLAUDE.md §3).
import brandJson from "../../shared/brand.json";

export interface Brand {
  productName: string;
  productNameHi: string;
  tagline: string;
  taglineHi: string;
}

export const brand: Brand = brandJson;
