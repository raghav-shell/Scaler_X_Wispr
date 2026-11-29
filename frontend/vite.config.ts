import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// The product name lives only in shared/brand.json (CLAUDE.md §3).
const brandPath = fileURLToPath(new URL("../shared/brand.json", import.meta.url));
const brand = JSON.parse(readFileSync(brandPath, "utf-8")) as { productName: string; tagline: string };

const escapeHtml = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

function brandHtml(): Plugin {
  return {
    name: "brand-html",
    transformIndexHtml: (html) =>
      html
        .replace(/%BRAND_NAME%/g, escapeHtml(brand.productName))
        .replace(/%BRAND_TAGLINE%/g, escapeHtml(brand.tagline)),
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), brandHtml()],
  server: {
    port: 5173,
    fs: { allow: [".."] },
    proxy: { "/api": "http://localhost:8000" },
  },
  build: { outDir: "dist", emptyOutDir: true },
});
