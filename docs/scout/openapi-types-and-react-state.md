# Scout: OpenAPI → TypeScript types, and React state

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
`scripts/gen_api_types.sh` reads FastAPI `/openapi.json` → `frontend/src/api/types.gen.ts` (committed, `--check` mode in CI). Types only; minimal runtime. State: one conversation session, current server-driven `screen`, audio state. Keep it minimal.

## Candidates

| Name | Link | Licence | Last release | Size | Fit | Risks |
|---|---|---|---|---|---|---|
| **openapi-typescript** | https://openapi-ts.dev · npm | MIT (npm) | 7.13.0, 2026-06 | ~0.9 MB dev-dep, zero runtime | Emits a single `.ts` of types from OpenAPI 3.0/3.1 (FastAPI emits 3.1) | peer `typescript ^5`. |
| openapi-fetch | npm | MIT | 0.17.0, 2026-06 | ~6 KB runtime | Typed `fetch` over those types | Optional; we have ~4 endpoints. |
| orval / openapi-generator | npm / Java | MIT / Apache | — | big; Java for openapi-generator | Generates clients + hooks | Overkill; Java in build is a no-go. |
| **Plain React hooks (useReducer + context)** | React | MIT | — | 0 | State is small and server-driven | None. |
| zustand | https://github.com/pmndrs/zustand · npm | MIT (npm) | 5.1.0, 2026-11 | ~1 KB gz | Simple global store, works outside React (useful for the audio engine) | One more dependency. |

## Recommendation
- **Types: `openapi-typescript@7.13.0`** as a devDependency; no client generator. Hand-write a 20-line `api/client.ts` using `fetch` with the generated `components["schemas"]` types (or add `openapi-fetch` later if endpoints grow).
  Install: `npm i -D openapi-typescript@7.13.0`
  Script: `npx openapi-typescript ./openapi.json -o src/api/types.gen.ts` (the gen script dumps `app.openapi()` to JSON in-process, no server needed; `--check` = generate to tmp + `diff`).
- **State: plain hooks (`useReducer` in a `ConversationProvider`).** The server returns the `screen`; the client holds session id, last response, audio status. If the voice layer needs to read/write state outside React components, adopt `zustand@5.1.0` then — it is MIT and tiny, so it is a safe later switch.

```ts
import type { components } from "./types.gen";
type TurnResponse = components["schemas"]["TurnResponse"];
export async function postTurn(body: components["schemas"]["TurnRequest"]): Promise<TurnResponse> {
  const r = await fetch("/api/turn", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(`turn ${r.status}`);
  return r.json();
}
```
How to test: CI runs `scripts/gen_api_types.sh --check` and `tsc --noEmit`; a deliberate contract change must fail the check.

## Rejected
- orval / openapi-generator: heavy, generated clients we don't need; openapi-generator needs Java.
- Redux Toolkit / Jotai: more than needed.

## Request for fetcher
None.
