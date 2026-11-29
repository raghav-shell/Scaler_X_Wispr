# Scout: PWA shell / fonts / audio caching (Vite)

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
Installable PWA; cache the app shell, the bundled Noto fonts and the pre-rendered prompt audio (`public/audio/**`) so repeat visits work on bad networks. Self-hosted, no CDN, must not break `docker compose up`. API calls (`/api/*`) must never be served stale from cache.

## Candidates

| Name | Link | Licence | Last release | Fit | Risks |
|---|---|---|---|---|---|
| **vite-plugin-pwa** | https://vite-pwa-org.netlify.app · npm | MIT (npm) | 2.0.0, 2026-10 | Workbox-based; peer `vite ^3…^8` (current vite 8.4.0 is in range); manifest + SW generation | Peer deps `workbox-build`/`workbox-window ^7.4.1`; SW caching bugs are confusing during dev (disable SW in dev). |
| Hand-written service worker | — | ours | — | Full control, ~60 lines | Cache-busting and update flow are easy to get wrong. |
| Workbox CLI directly | npm | MIT | — | Same engine, more wiring | No benefit over the plugin. |

## Recommendation
**vite-plugin-pwa 2.0.0**, `registerType: "autoUpdate"`, `generateSW` strategy.
Install (frontend owner): `npm i -D vite-plugin-pwa@2.0.0` (pulls workbox 7.4.x).

```ts
VitePWA({
  registerType: "autoUpdate",
  manifest: { name: brand.productName, short_name: brand.productName, lang: "hi", display: "standalone", theme_color: "#...", icons: [...] },
  workbox: {
    globPatterns: ["**/*.{js,css,html,woff2,svg,png}"],      // shell + fonts precached
    navigateFallbackDenylist: [/^\/api\//],
    runtimeCaching: [
      { urlPattern: /\/audio\/.*\.(mp3|ogg|wav)$/, handler: "CacheFirst",
        options: { cacheName: "audio", expiration: { maxEntries: 400 }, rangeRequests: true } },
      { urlPattern: /\/api\//, handler: "NetworkOnly" },
    ],
  },
})
```
Notes: take the manifest name from `shared/brand.json` (import in `vite.config.ts`), never hardcode. Audio is runtime-cached (not precached) to keep first load small; optionally precache only the first 5 prompt clips. `rangeRequests: true` matters for Safari audio. Service workers need HTTPS or localhost — fine for `http://localhost:3000`.

How to test: Playwright: load, go offline (`context.setOffline(true)`), reload → shell renders and a cached prompt clip plays; `/api/*` shows the offline error screen, not stale data.

## Rejected
- Hand-written SW: more risk for no gain in 48 h.

## Request for fetcher
None. PWA icons can be generated from our own SVG (no download).
