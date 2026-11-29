# Scout: Playwright e2e against the Docker container

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
e2e tests (`e2e/`) against `http://localhost:3000` served by the container: mobile emulation 360×800, mic permission denied path, fake microphone audio, tap-only path, offline. Must run in CI (GitHub Actions) and on Apple Silicon.

## Candidates

| Name | Link | Licence | Last release | Fit | Risks |
|---|---|---|---|---|---|
| **@playwright/test** | https://playwright.dev · npm | Apache-2.0 (npm) | 1.65.1, 2026-11-28 | Device emulation, permissions API, Chromium fake-media flags, offline, tracing | Browsers download at `npx playwright install` (dev/CI only, not in the app image — fine for the gate). |
| Playwright Docker image | mcr.microsoft.com/playwright | Apache-2.0 | `v1.65.1-noble` exists with `-amd64` and `-arm64` tags (checked registry tag list) | Reproducible CI | ~2 GB image; CI only. |
| Cypress | cypress.io | MIT | — | Weaker multi-tab/permissions/fake media | Heavier, less control over Chromium flags. |

## Recommendation
**@playwright/test 1.65.1**, Chromium only (Web Speech/hi-IN target is Chrome).
Install (in `e2e/`): `npm i -D @playwright/test@1.65.1 && npx playwright install --with-deps chromium`

```ts
// e2e/playwright.config.ts
export default defineConfig({
  use: { baseURL: "http://localhost:3000", viewport: { width: 360, height: 800 }, isMobile: true, hasTouch: true, locale: "hi-IN" },
  projects: [
    { name: "mic-ok", use: { permissions: ["microphone"], launchOptions: { args: [
      "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
      "--use-file-for-fake-audio-capture=e2e/fixtures/speech_then_silence.wav"] } } },
    { name: "mic-denied", use: { permissions: [] } },
  ],
});
// deterministic denial regardless of browser behaviour:
await page.addInitScript(() => { navigator.mediaDevices.getUserMedia = () =>
  Promise.reject(new DOMException("denied", "NotAllowedError")); });
```
Important limits:
- `webkitSpeechRecognition` sends audio to Google's servers; in headless/CI Chromium it does not reliably produce results (unverified, assume it fails). So e2e must use **Demo Mode / typed input / a stubbed recogniser** (`addInitScript` that fires fake `onresult` events with Hindi text) for the voice flows, and the fake-audio flags only for the MediaRecorder/VAD path.
- `isMobile` is not supported in Firefox; irrelevant (Chromium only).
- Fixture WAV must be synthetic or our own consented recording; never real beneficiary audio.

How to test: CI job: `docker compose up -d --build` → wait for `/api/health` → `npx playwright test` → upload trace on failure.

## Rejected
- Cypress: less control of Chromium flags and permissions.
- Running real Web Speech in CI: network-dependent and flaky.

## Request for fetcher
None. (Optional: a short synthetic WAV can be generated with ffmpeg locally — `ffmpeg -f lavfi -i "sine=f=300:d=2" -af apad=pad_dur=2 ...`; no download.)
