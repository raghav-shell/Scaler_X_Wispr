// Fails fast, with a clear message, when the container isn't running.
export default async function globalSetup(): Promise<void> {
  const base = process.env.E2E_BASE_URL ?? "http://localhost:3000";
  for (let i = 0; i < 30; i++) {
    try {
      const r = await fetch(`${base}/api/health`);
      if (r.ok) return;
    } catch {
      /* not up yet */
    }
    await new Promise((res) => setTimeout(res, 1000));
  }
  throw new Error(
    `App not reachable at ${base}/api/health. From the repo root run: docker compose up -d --build (no .env needed).`,
  );
}
