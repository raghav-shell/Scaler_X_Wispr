# Phase 1 — interfaces between agents (main session, 29 Nov 2026)

Every Phase 1 agent reads this before writing code. It fixes the seams between modules so seven agents can work in parallel without editing each other's files. `backend/app/contracts.py` stays frozen. If something here is wrong or missing, finish what you can and put the proposal in your report; the main session decides and updates this file.

## 0. Ownership in Phase 1 (docs/09 §1, DECISIONS #45)

| Agent | Writes |
|---|---|
| platform-engineer | `backend/app/{main.py,config.py,errors.py,brand.py,prompts.py,observability.py}`, `backend/app/api/{session.py,turn.py,deps.py,demo.py,outcome.py,stats.py,providers.py,health.py}`, `backend/app/store/**`, `backend/app/providers/{base.py,llm_*.py}`, Docker/CI/scripts, `backend/tests/test_platform.py`, `backend/tests/test_api_*.py` |
| dialogue-engineer | `backend/app/engine/**`, `backend/app/data/{lexicon,prompts,demo_scripts}.yaml`, `backend/tests/engine/**` |
| knowledge-curator | `backend/app/data/{causes,helplines,forms,outages,sources}.yaml`, `backend/app/knowledge/**`, `scripts/validate_data.py`, `docs/VERIFICATION_LOG.md`, `backend/tests/test_knowledge.py` |
| voice-engineer | `frontend/src/voice/**`, `backend/app/providers/{stt_*,tts_*}.py`, `backend/app/api/{stt,tts}.py`, `scripts/render_prompts.py`, `frontend/public/audio/**`, `backend/tests/test_voice_api.py` |
| interface-engineer | `frontend/src/**` except `voice/` and `api/types.gen.ts`; `frontend/public/**` except `audio/`; `frontend/package.json` + lockfile |
| documents-engineer | `backend/app/slip/**`, `backend/app/api/slip.py`, `backend/tests/slip/**` |
| qa-evaluator | `backend/tests/scenarios.yaml`, `backend/tests/test_scenarios.py`, `scripts/run_scenarios.py`, `e2e/**` (own `e2e/package.json`) |

Shared files: `backend/requirements.txt` already has everything Phase 1 needs (incl. `rapidfuzz==3.14.6`). Don't edit it; ask in your report. Nobody commits; the main session commits after the gatekeeper passes.

## 1. Knowledge (knowledge-curator) — `from app.knowledge import load_knowledge, Knowledge`

`load_knowledge(data_dir: Path = <backend/app/data>, audio_manifest: Path | None = <frontend/public/audio/manifest.json or backend/app/static/audio/manifest.json>) -> Knowledge`. Loads and validates every YAML once (Pydantic v2, frozen models). Raises a clear error on invalid data. Write `backend/app/knowledge/models.py` FIRST (other agents import it).

```python
class LocalText(BaseModel): hi: str; en: str
class DocItem(BaseModel): id: str; hi: str; en: str; icon: str
class Helpline(BaseModel): id: str; hi: str; en: str; verified: bool
class Source(BaseModel): id: str; title: str; url: str | None = None
class Condition(BaseModel): slot: str; value: str        # parsed from {slot: value}; {status: X} → slot="status"
class Match(BaseModel):
    requires_any: list[Condition] = []; supports: list[Condition] = []; contradicts: list[Condition] = []
    status_strings: list[str] = []; bank_said_tags: list[str] = []; fallback: bool = False
class Cause(BaseModel):
    id: str; schemes: list[str]                            # globs: "pension_*", "*"
    title: LocalText; explain: LocalText; office: LocalText; ask: LocalText   # from title_hi/title_en etc.
    documents: list[str]; helplines: list[str]; form: str | None = None
    match: Match; expects: dict[str, str]; priority: int; prior: float
    sources: list[str]; verified: bool; last_verified: str
class Form(BaseModel): id: str; title: LocalText; template: str; fields_blank_always: list[str]; fields_prefill_if_said: list[str]; fields_prefill: list[str]; optional_lines: list[str]; footer_en: str; sources: list[str]; verified: bool; last_verified: str
class Outage(BaseModel): id: str; state: str; schemes: list[str]; since: str | None; summary: LocalText; source: str; status: Literal["active","resolved"]; last_verified: str
class Knowledge(BaseModel):
    version: str                     # short sha256 of all data/*.yaml (same as /api/health)
    causes: list[Cause]              # sorted by priority ascending
    docs: dict[str, DocItem]; helplines: dict[str, Helpline]; sources: dict[str, Source]
    forms: dict[str, Form]; outages: list[Outage]
    prompts: dict[str, LocalText]    # prompts.yaml (owned by dialogue-engineer), {productName}/{productNameHi} filled from brand.json
    lexicon: dict                    # lexicon.yaml raw (schema owned by dialogue-engineer)
    demo_scripts: list[dict]         # demo_scripts.yaml raw (schema owned by dialogue-engineer)
    audio_clips: frozenset[str]      # clip paths listed in audio/manifest.json, e.g. "prompts/greet.mp3"; empty if absent
    def cause(self, cause_id: str) -> Cause: ...
```
State codes in outages: lowercase state names (`odisha`) as in docs/04; `Slots.state_code` holds the same lowercase name.

## 2. Engine (dialogue-engineer) — pure, no I/O

```python
# backend/app/engine/state_machine.py
def start(req: SessionCreateRequest, kn: Knowledge, now: datetime, session_id: str) -> tuple[Session, TurnResponse]
def step(session: Session, req: TurnRequest, kn: Knowledge, now: datetime,
         new_ref: Callable[[], str], llm_slots: dict | None = None) -> tuple[Session, TurnResponse]
# backend/app/engine/redact.py
def redact(text: str) -> tuple[str, bool]          # (clean_text, sensitive_found); router may call it before an LLM call
# backend/app/engine/explain.py
def build_explanation(decision: Decision, slots: Slots, kn: Knowledge, session_id: str) -> Explanation
# backend/app/engine/decide.py
def decide(slots: Slots, kn: Knowledge, now: datetime, final: bool) -> Decision | None
```
- `step` does: redact → extract (lexicon ⊕ `llm_slots` per docs/03 §4.3) → state machine → response. Idempotency, `seq` checks and locking are the router's job, not the engine's.
- URLs the engine puts on responses: `slip_url=f"/api/case/{sid}/slip.pdf"`, `form_url=f"/api/case/{sid}/consent_form.pdf"` (only if the cause has a form), `escalation_url=f"/api/case/{sid}/escalation.txt"` (state-side / low-confidence), `Explanation.practice_audio_url=f"/api/case/{sid}/practice.mp3"`.
- `audio_sequence` (engine/audio.py): `/audio/prompts/{key}.mp3`, `/audio/causes/{CAUSE_ID}/{explain|office|ask|ask_slow}.mp3`, `/audio/frag/{scheme|since|tail}/{x}.mp3`, `/audio/tiles/{tile_id}.mp3` — include a clip only if its path (without leading `/audio/`) is in `kn.audio_clips`; if any part of a line is missing, return `[]` so the client uses TTS for the whole line.
- `Session.ref` is set via `new_ref()` when the decision is made (format `HS-XXXXX`, docs/03 §5).
- Every user-facing string comes from `kn.prompts` or cause fields. Tile labels too (keys like `tile.yes`, `tile.symptom.never_started`).
- Demo scripts (`demo_scripts.yaml`): list of `{id: G1, title_hi, title_en, description_en, expected_cause_id, turns: [TurnRequest-shaped dicts without session_id/turn_id/seq]}` — QA and the frontend demo player replay `turns` through `/api/turn`.

## 3. API (platform-engineer)

- `backend/app/api/deps.py`: `get_store(request)`, `get_knowledge(request)`, `get_settings(request)` (FastAPI dependencies reading `app.state`). Write this FIRST — slip/stt/tts routers import it.
- Knowledge loads once at startup (`app.state.knowledge = load_knowledge()`), and startup fails loudly if data is invalid (validator), never because of a missing key.
- `POST /api/session` → `engine.start`; `POST /api/turn` → lock per session, idempotency by `turn_id`, `seq` ordering → (optional LLM via providers with 4 s timeout, on redacted text) → `engine.step` → save → background pre-render of the slip via `app.slip.render.prerender(session, kn)` if that function exists → log one line (no transcript).
- `GET /api/demo-scripts`, `POST /api/outcome`, `GET /api/stats`, rate limit 60 turns/min/IP, bodies ≤64 KB (audio ≤2 MB).
- main.py includes `app.api.slip.router`, `app.api.stt.router`, `app.api.tts.router` when those modules exist (guarded import), all under `/api`.
- LLM adapters `providers/llm_{none,sarvam,gemini}.py` behind `providers/base.py` (timeouts + circuit breaker, docs/03 §12; Sarvam facts in docs/reference/sarvam_api.md and DECISIONS #35–#37).

## 4. Documents (documents-engineer)

`backend/app/slip/render.py`: `render_slip(session, kn, now, fmt: "html"|"pdf"|"png") -> bytes`, `render_consent_form(...)`, `render_escalation(...) -> str`, `prerender(session, kn) -> None` (cache keyed by `(session_id, decision hash)`). Router `backend/app/api/slip.py` with `router = APIRouter()` serving `/case/{session_id}/slip.{html,pdf,png}`, `/case/{session_id}/consent_form.{html,pdf}`, `/case/{session_id}/escalation.txt`; 404 `ErrorResponse` (`session_not_found`) when unknown or undecided. Use `engine.explain.build_explanation` once it exists; until then read cause fields from `Knowledge` directly. Fonts: `backend/app/slip/fonts/` (bundled).

## 5. Voice (voice-engineer) — write `frontend/src/voice/types.ts` FIRST

```ts
export type VoiceState = "idle" | "speaking" | "listening" | "processing";
export type InputMode = "webspeech" | "recorder" | "tiles-only";
export interface Capabilities { recognition: boolean; mediaRecorder: boolean; hindiVoice: boolean; online: boolean; inputMode: InputMode }
export interface Heard { text: string; confidence: number | null; source: "webspeech" | "sarvam" | "demo" }
export interface VoiceController {
  capabilities: Capabilities;
  unlock(): Promise<void>;                    // call inside the consent tap handler
  play(prompt: Prompt): Promise<void>;        // audio_sequence → /api/tts → speechSynthesis → none; resolves when done or stopped
  listen(): Promise<Heard | null>;            // null on silence/no-speech; rejects on mic-denied with Error("mic_denied")
  stop(): void;                               // stop speaking and listening
  onState(cb: (s: VoiceState) => void): () => void;
  onLevel(cb: (rms: number) => void): () => void;   // for the level meter
}
export function createVoiceController(opts: { lang: "hi" | "en"; demo?: boolean }): VoiceController;
```
`Prompt` is the generated type from `api/types.gen.ts`. Backend: `api/stt.py` (`POST /stt`, multipart ≤2 MB, 404/`invalid_request` if no Sarvam key), `api/tts.py` (`POST /tts` and `GET /case/{session_id}/practice.mp3`: pre-rendered clip → Sarvam slow TTS → 404). Speech without a key: Web Speech `hi-IN` + `speechSynthesis` + tiles.

## 6. Frontend (interface-engineer)

Server-driven: render `TurnResponse.screen` only (docs/08). Types only from `api/types.gen.ts`. Uses the `VoiceController` from `voice/` (don't reimplement audio). Fix the 7 px horizontal overflow on Home at 360 px (English toggle). Tap-only path completes every golden flow.

## 7. QA (qa-evaluator)

`test_scenarios.py` drives `engine.start/step` directly with `load_knowledge()` and a fixed `now` and ref generator; `scenarios.yaml` entries: `{id, tags: [golden, tap_only, mishearing, …], turns: [...], expect: {cause_id, max_user_turns, screens?, sensitive_interrupt?}}`. e2e Playwright against the container at `http://localhost:3000` (own `e2e/package.json`).
