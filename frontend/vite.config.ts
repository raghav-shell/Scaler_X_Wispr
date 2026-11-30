import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { VitePWA } from "vite-plugin-pwa";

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
  plugins: [
    react(),
    tailwindcss(),
    brandHtml(),
    // PWA (docs/scout/vite-pwa.md): precache the shell + bundled fonts; audio is cached on
    // first use (CacheFirst, range requests for Safari); /api is never served from cache.
    VitePWA({
      registerType: "autoUpdate",
      injectRegister: "auto",
      devOptions: { enabled: false },
      includeAssets: ["icon.svg", "fonts/*.ttf"],
      manifest: {
        name: brand.productName,
        short_name: brand.productName,
        description: brand.tagline,
        lang: "hi",
        start_url: "/",
        scope: "/",
        display: "standalone",
        orientation: "portrait",
        background_color: "#f1ecea",
        theme_color: "#1f2430",
        icons: [
          { src: "/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any" },
          { src: "/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "maskable" },
        ],
      },
      workbox: {
        globPatterns: ["**/*.{js,css,html,svg,png,ttf,woff2,webmanifest}"],
        globIgnores: ["audio/**"],
        maximumFileSizeToCacheInBytes: 3 * 1024 * 1024,
        navigateFallback: "/index.html",
        navigateFallbackDenylist: [/^\/api\//, /^\/audio\//],
        runtimeCaching: [
          {
            urlPattern: ({ url }) => url.pathname.startsWith("/audio/"),
            // re-rendered clips keep their file names: serve the cached copy now, refresh it behind
            handler: "StaleWhileRevalidate",
            options: {
              cacheName: "audio",
              expiration: { maxEntries: 400 },
              rangeRequests: true,
              cacheableResponse: { statuses: [200] },
            },
          },
          { urlPattern: ({ url }) => url.pathname.startsWith("/api/"), handler: "NetworkOnly" },
        ],
      },
    }),
  ],
  server: {
    port: 5173,
    fs: { allow: [".."] },
    proxy: { "/api": "http://localhost:8000" },
  },
  build: { outDir: "dist", emptyOutDir: true },
});
