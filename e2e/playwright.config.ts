// Playwright e2e against the running container (qa-evaluator; docs/03 §8, docs/scout/playwright-e2e.md).
// Start the app first from the repo root, with NO .env:  docker compose up -d --build
// Then:  cd e2e && npx playwright test        (E2E_BASE_URL overrides http://localhost:3000)
import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.E2E_BASE_URL ?? "http://localhost:3000";

export default defineConfig({
  testDir: "./tests",
  timeout: 90_000,
  expect: { timeout: 10_000 },
  fullyParallel: false, // one container, in-memory sessions, 60 turns/min/IP rate limit
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"], ["html", { open: "never" }]],
  globalSetup: "./support/global-setup.ts",
  use: {
    ...devices["Pixel 5"],
    baseURL,
    viewport: { width: 360, height: 800 },
    deviceScaleFactor: 2,
    isMobile: true,
    hasTouch: true,
    locale: "hi-IN",
    serviceWorkers: "block", // vite-plugin-pwa must not serve stale shells or bypass setOffline/route
    acceptDownloads: true,
    permissions: ["microphone"],
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    launchOptions: {
      args: [
        "--use-fake-ui-for-media-stream",
        "--use-fake-device-for-media-stream",
        "--autoplay-policy=no-user-gesture-required",
      ],
    },
  },
  projects: [{ name: "chromium-mobile-360", use: { browserName: "chromium" } }],
});
