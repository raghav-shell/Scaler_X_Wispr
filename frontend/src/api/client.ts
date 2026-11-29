// Minimal Phase-0 fetch helper. interface-engineer replaces it with the full
// client (retries, error.prompt_key mapping) in Phase 1, using types.gen.ts.
import type { components } from "./types.gen";

export type Providers = components["schemas"]["Providers"];

export async function getProviders(signal?: AbortSignal): Promise<Providers> {
  const res = await fetch("/api/providers", { signal });
  if (!res.ok) throw new Error(`providers ${res.status}`);
  return (await res.json()) as Providers;
}
