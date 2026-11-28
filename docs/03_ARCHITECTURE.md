# 03 — Architecture

Read §0 first. User-visible behaviour lives in docs/08 (user flows); this file implements it. Contracts in §3 are frozen in Phase 0 (docs/09 §5).

## 0. Architecture in one page (read this first)

**Seven decisions that make the build solid:**
1. **Server-authoritative, server-driven conversation.** The backend owns the session and decides the next screen. Every `/api/turn` response says which `screen` to show, what to say and which options to offer. The frontend renders; it holds no business rules. One source of truth, and the phone channel (docs/07) reuses the same core.
2. **Contracts first.** `backend/app/contracts.py` (Pydantic v2) defines every request/response. FastAPI publishes it as OpenAPI; `scripts/gen_api_types.sh` generates `frontend/src/api/types.gen.ts`. It is frozen in Phase 0 (docs/09 §5); changes go through the main session and `DECISIONS.md`. CI fails if the generated types drift.
3. **Pure engine.** `engine/` is deterministic Python with no I/O: `step(session, event, knowledge, now, new_ref) → (session, response)`. Clock and randomness are injected. Same input, same output, so every flow is unit-testable and replayable.
4. **Knowledge is validated data.** Causes, lexicon, prompts, forms, outages and helplines are YAML files loaded once into Pydantic models with cross-reference checks (§13). CI validates them; a bad edit can't reach `main`.
5. **Pre-render whatever can be pre-rendered.** Fixed prompts, per-cause lines and confirm fragments are pre-rendered audio (§11), so the voice sounds good with no keys. The slip is rendered the moment a decision is made, so the Slip screen opens instantly.
6. **Fallbacks everywhere.** Every provider has a timeout, a circuit breaker and a keyless fallback (§12). Every user-facing failure has a spoken next step (docs/08 §6).
7. **Channel-agnostic core.** An answer can arrive as speech text, a tile, typed text, status text, a control, or (later) a phone keypad digit. The engine doesn't care which.

**Layers** (dependencies point downward only; the engine imports nothing from `api/`, `providers/` or `store/`):
```
Channels    web PWA (now) · phone + WhatsApp (docs/07, later)
   │  TurnRequest / TurnResponse  (contracts.py)
API         FastAPI routers (thin) · idempotency by turn_id · per-session lock · rate limit · error model
   │
Core        engine/  redact → extract (rules ⊕ optional LLM) → state_machine ⇄ questions, decide (+trace)   [pure]
   │  reads
Knowledge   knowledge/  validated causes · lexicon · prompts · forms · outages · helplines (loaded once)
   │
Renderers   slip/ (slip A5 · consent form A4 · escalation letter) · audio-sequence builder
Adapters    providers/ (STT · TTS · LLM, with timeouts + circuit breaker) · store/ (sessions, stats)
```

**One turn, end to end:**
1. `VoiceController` (frontend) gets text from speech, or a tile tap → builds a `TurnRequest` with a fresh `turn_id` (UUID) and the next `seq` → `POST /api/turn`.
2. Router: validate → rate-limit → take the session lock → if `turn_id` equals the last one, return the cached response (safe retries on flaky networks).
3. `redact(text)` → clean text + `sensitive` flag. Raw text is dropped here.
4. `extract_rules(clean)` (+ `extract_llm` if the provider is healthy, 4 s timeout) → merged slot delta with confidences.
5. `state_machine.step(...)` → new session + `TurnResponse` (screen, prompt with `audio_sequence`, options, controls, progress, decision/explanation when ready).
6. If a decision was made: background task pre-renders the slip (and form); stats counters update.
7. Save the session; write one structured log event (no transcript); return.
8. Frontend renders `screen`; `VoiceController` plays the prompt and opens the mic when it ends.

**Latency budget:** engine step < 50 ms · `/api/turn` p95 < 300 ms keyless, < 2.5 s with LLM (the `thinking` line plays after 0.8 s) · slip PDF ready < 1.5 s after the decision · first screen interactive < 2 s on a low-end phone over 4G.

## 1. System overview
```
┌──────────────────────────── Browser (PWA, React+TS) ─────────────────────────────┐
│ capabilities.ts (S0) → VoiceController FSM: idle → speaking → listening → processing│
│   in:  WebSpeechIn(hi-IN) | RecorderIn→/api/stt (Sarvam) | TapIn | DemoIn           │
│   out: audio_sequence (pre-rendered clips) | /api/tts (Sarvam) | speechSynthesis   │
│ useConversation → ScreenRouter renders TurnResponse.screen (no business logic)     │
│ Screens: Consent Tell Choose Confirm Question StatusText Explanation Slip Info     │
│          Done Saved DemoPicker Providers · ControlsBar · WhyPanel                  │
│ sessionStorage: session_id + sent turns (resume) · IndexedDB: saved slips          │
└───────────────┬──────────────────────────────────────────────────────────────────┘
                │ JSON over /api/*  (same origin, port 3000) · types.gen.ts ⇐ OpenAPI
┌───────────────▼──────────────────── FastAPI (Python 3.11, 1 worker) ──────────────┐
│ api/  session · turn · stt · tts · slip · outcome · providers · stats · health     │
│       (thin: validate → lock → idempotency → engine → store → response)           │
│ contracts.py (Pydantic models = the API)                                          │
│ engine/ (pure, no I/O):  redact → extract_rules ⊕ extract_llm → state_machine     │
│                          ⇄ questions (info-gain) · decide (+trace) · audio.py      │
│ knowledge/: loader + validate → Knowledge (causes, lexicon, prompts, forms,        │
│             outages, helplines from data/*.yaml)                                  │
│ slip/: render.py (Jinja2 → HTML → WeasyPrint PDF → PNG) · slip · form · escalation │
│ providers/: base · stt_{none,sarvam} · tts_{none,sarvam} · llm_{none,sarvam,gemini}│
│             (timeouts + circuit breaker)                                          │
│ store/: sessions (memory TTL | SQLite) · stats (aggregate) · observability.py      │
└───────────────────────────────────────────────────────────────────────────────────┘
docker-compose: service `app` (port 3000:3000). Optional profile `offline` → `vosk` (P2)
```

## 2. Provider selection (runtime, from env)
| Capability | No key (default) | `SARVAM_API_KEY` set | `GEMINI_API_KEY` set |
|---|---|---|---|
| STT | Browser Web Speech `hi-IN` (Chrome/Android Chrome); Demo scripts | Sarvam **Saaras v4** (`saaras:v4`), `mode=codemix` for Hinglish; REST ≤30 s clips | (optional) Gemini audio input |
| TTS | Pre-rendered MP3s for fixed prompts + `speechSynthesis` (`hi-IN`) for dynamic text | Sarvam **Bulbul v4 Flash** (`bulbul:v4-flash`) | — |
| LLM extraction | **Lexicon extractor** (rules) | `sarvam-105b` (JSON output) | `gemini-2.5-flash-lite` |
| OCR (P2) | disabled ("key not set") | Sarvam vision/doc API if available (verify docs) | Gemini image input |

- `GET /api/providers` returns `{stt: "browser"|"sarvam", tts: ..., llm: "lexicon"|"sarvam"|"gemini", ocr: ..., notes: ["SARVAM_API_KEY not set"]}`. The frontend shows it as a status chip and on the Providers screen.
- **Verify current Sarvam request formats** (endpoints, accepted audio codecs, JSON mode) in https://docs.sarvam.ai before coding. Model names verified 28 Nov 2026: `saaras:v4` (Saarika deprecated), `bulbul:v4-flash`, `sarvam-105b` (sarvam-30b deprecated). Pricing: STT ₹0.49/min, TTS ₹2/1K chars (v4 Flash), LLM ₹10/₹25 per 1M tokens; ₹100 free credit (~24 full conversations). Rate limits: 60 req/min REST. Convert browser `audio/webm;codecs=opus` with ffmpeg to the format Sarvam requires.
- On any provider error or timeout → fall back to the keyless path for that turn, log the reason (no PII), keep the conversation going. Timeouts and the circuit breaker are in §12.
- **Pre-rendered prompts:** `scripts/render_prompts.py` (dev-time only, needs a key) renders every fixed prompt in `prompts.yaml` to `frontend/public/audio/prompts/{key}.mp3`. Commit the MP3s. At runtime no key is needed, and the voice quality is high everywhere.

## 3. API and contracts (`backend/app/contracts.py`; frozen in Phase 0)

### 3.1 Endpoints (all JSON unless noted; same origin, port 3000)
```
POST /api/session            {lang:"hi"|"en", helper_mode:bool, channel:"web", demo_script_id?, tester_tag?}
                              → TurnResponse (screen="consent")
GET  /api/session/{id}       → TurnResponse (the last response; used to resume after a refresh)
POST /api/turn               TurnRequest → TurnResponse
POST /api/stt                multipart audio ≤30 s / ≤2 MB (only if Sarvam key) → SttResult
POST /api/tts                {text, lang, slow?:bool} (only if Sarvam key) → audio/mpeg
GET  /api/case/{id}/slip.html | slip.pdf | slip.png
GET  /api/case/{id}/consent_form.html | consent_form.pdf    (F24; 404 if the cause has no form)
GET  /api/case/{id}/escalation.txt                          (state-side / unresolved)
GET  /api/case/{id}/practice.mp3                            (F25; the pre-rendered slow clip for the cause, else Sarvam slow TTS, else 404 → speechSynthesis)
POST /api/outcome            {ref, cause_id, outcome:"resolved"|"not_resolved"|"not_visited"}   (anonymous, from S9)
GET  /api/providers          → Providers
GET  /api/stats              → Stats (aggregate counters only, §14)
GET  /api/demo-scripts       → [DemoScriptInfo]
GET  /api/health             → {"ok":true, "version", "knowledge_version"}
```
Errors use one shape: `{"error": {"code": "...", "prompt_key": "...", "retryable": bool}}`; `prompt_key` points to a spoken message in `prompts.yaml` (e.g. `network_lost`). Codes: `session_not_found` (404 → client creates a new session and replays its answers), `stale_turn` (409, `seq` older than the session's), `rate_limited` (429), `invalid_request` (422), `internal` (500).

### 3.2 Contract models (Pydantic v2)
```python
Tri = Literal["yes", "no", "unknown"]
Lang = Literal["hi", "en"]

class State(str, Enum):              # engine states (docs/08 §2)
    CONSENT="consent"; LISTEN_STORY="listen_story"; ASK_SCHEME="ask_scheme"; CONFIRM="confirm"
    CONFIRM_FIX="confirm_fix"; ASK_Q="ask_q"; CONTRADICTION="contradiction"; STATUS_TEXT="status_text"
    EXPLAIN="explain"; SLIP="slip"; ANOTHER="another"; OUT_OF_SCOPE="out_of_scope"; DONE="done"; EXIT="exit"

class Screen(str, Enum):             # what the frontend renders
    consent="consent"; tell="tell"; choose="choose"; confirm="confirm"; question="question"
    status_text="status_text"; explanation="explanation"; slip="slip"; info="info"; done="done"

class Prompt(BaseModel):
    key: str                          # prompts.yaml key (or cause field key, e.g. "cause.BANK_KYC_FROZEN.explain")
    text_hi: str; text_en: str
    audio_sequence: list[str] = []    # pre-rendered clip URLs played in order (§11); empty → TTS fallback chain
    speak: bool = True

class Tile(BaseModel):
    id: str                           # stable answer id, e.g. "symptom.never_started", "yes", "no", "unknown"
    label_hi: str; label_en: str; icon: str
    audio_url: str | None = None      # tile label clip, read aloud on long-press

class Control(str, Enum):
    repeat="repeat"; back="back"; restart="restart"; switch_lang="switch_lang"
    helper_on="helper_on"; helper_off="helper_off"; skip="skip"

class TurnRequest(BaseModel):
    session_id: str
    turn_id: str                      # client UUID; same id = same turn (idempotent retry)
    seq: int                          # client counter; older than the session's → 409 stale_turn
    kind: Literal["speech", "tile", "text", "status_text", "control"]
    text: str | None = None           # speech transcript or typed text (helpers only)
    confidence: float | None = None   # ASR confidence if available
    stt_source: Literal["webspeech", "sarvam", "demo", "typed"] | None = None
    tile_id: str | None = None
    control: Control | None = None

class Progress(BaseModel):
    question_index: int = 0           # 1-based while asking; 0 otherwise
    question_max: int = 3

class ConfirmSummary(BaseModel):
    scheme: str; symptom: str; since_months: int | None = None
    low_confidence_slots: list[str] = []

class RuleHit(BaseModel):
    kind: Literal["requires", "supports", "contradicts", "override", "status", "outage"]
    cause_id: str
    slot: str | None = None; value: str | None = None
    detail_en: str                    # e.g. "symptom = never_started (you said 'ek baar bhi nahi aaya')"
    source_id: str | None = None

class Alternative(BaseModel):
    cause_id: str; confidence: float
    check_hi: str; check_en: str      # the question to ask at the counter

class Decision(BaseModel):
    cause_id: str
    confidence: float                 # 0..1
    low_confidence: bool
    alternatives: list[Alternative] = []
    verified: bool
    hits: list[RuleHit] = []          # the decision trace (§4.7)
    questions_asked: list[str] = []

class Explanation(BaseModel):         # assembled from causes.yaml; nothing generated
    title_hi: str; title_en: str
    explain: Prompt
    office_hi: str; office_en: str; no_bank_visit: bool = False
    ask: Prompt                       # the counter sentence (hi), with ask_en for the clerk
    ask_en: str
    practice_audio_url: str | None = None
    documents: list[Tile]             # icon + label
    helplines: list[dict]             # {label_hi, label_en, verified}
    sources: list[dict]               # {id, title, url}
    last_verified: str
    warnings: list[str] = []          # "unverified", "outage:<id>", "low_confidence"
    form_id: str | None = None

class TurnResponse(BaseModel):
    session_id: str; turn_id: str | None; seq: int
    state: State; screen: Screen
    prompt: Prompt
    options: list[Tile] = []          # tiles for this screen
    allow_voice: bool = True
    allow_typing: bool = False        # True only in helper mode
    controls: list[Control] = []      # which global controls are active
    progress: Progress = Progress()
    transcript_redacted: str | None = None
    sensitive_interrupt: bool = False
    confirm: ConfirmSummary | None = None
    decision: Decision | None = None
    explanation: Explanation | None = None
    slip_url: str | None = None; form_url: str | None = None; escalation_url: str | None = None
    queued_problem: str | None = None # second scheme mentioned, offered at "another problem?"

class Providers(BaseModel):
    stt: Literal["browser", "sarvam", "demo"]; tts: Literal["prerendered", "sarvam", "browser"]
    llm: Literal["lexicon", "sarvam", "gemini"]; ocr: Literal["off", "sarvam", "gemini"]
    degraded: list[str] = []          # providers currently tripped by the circuit breaker
    notes: list[str] = []             # e.g. "SARVAM_API_KEY not set — using browser speech"
```
`Slots` is as below; **added fields:** `state_code: str | None` (from the story or helper picker; used by outages), `bank_name: str | None`, `previous_bank: str | None` (form pre-fill, only if said), `queued_schemes: list[str]` (two-problem stories).

**Internal (not in the API):**
```python
class Session(BaseModel):
    id: str; created_at: datetime; updated_at: datetime
    lang: Lang = "hi"; helper_mode: bool = False; channel: Literal["web", "phone"] = "web"
    state: State = State.CONSENT; slots: Slots = Slots()
    asked: list[str] = []             # question slots already asked
    retries: int = 0; confirm_loops: int = 0
    undo_stack: list[tuple[State, Slots, list[str]]] = []   # for the "back" control (max 10)
    decision: Decision | None = None; ref: str | None = None
    last_turn_id: str | None = None; last_seq: int = 0; last_response: TurnResponse | None = None
    tester_tag: str | None = None; demo_script_id: str | None = None
```

### 3.3 State → screen mapping
| State | Screen | Options | Controls |
|---|---|---|---|
| CONSENT | consent | Haan / Nahi | switch_lang |
| LISTEN_STORY | tell | scheme tiles (tap path) | all |
| ASK_SCHEME | choose | scheme tiles | all |
| CONFIRM | confirm | Haan / Nahi | all |
| CONFIRM_FIX | choose | Yojana galat / Samay galat / Sab galat | all |
| ASK_Q, CONTRADICTION | question | 2–4 answer tiles | all |
| STATUS_TEXT | status_text | Nahi | all (+ typing in helper mode) |
| EXPLAIN | explanation | Parchi banaiye / Phir se | all |
| SLIP | slip | Another problem? Haan / Nahi | all |
| OUT_OF_SCOPE, ANOTHER | info | per prompt | all |
| DONE, EXIT | done | Naya shuru | restart |

### 3.4 Turn semantics
- **Idempotent:** the same `turn_id` returns the stored response without re-running the engine.
- **Ordered:** `seq` must be greater than `session.last_seq`; an older one gets `409 stale_turn` (a duplicate tap).
- **Serialised:** one `asyncio.Lock` per session. Run uvicorn with **one worker**, because the default store is in memory.
- **Resumable:** the frontend keeps `session_id` in `sessionStorage` and the list of its own `TurnRequest`s. After a refresh it calls `GET /api/session/{id}`. If the server lost the session (restart, TTL), it creates a new one and replays the requests in order.
- **Controls:** `repeat` returns the last response again (no state change); `back` pops `undo_stack`; `restart` resets slots but keeps `lang` and `helper_mode`; voice commands ("dobara", "wapas", "shuru se") are mapped to controls by the lexicon in every listening state.

### 3.5 Type generation
`scripts/gen_api_types.sh` starts the app in-process, reads `/openapi.json`, runs `openapi-typescript` → `frontend/src/api/types.gen.ts` (committed). `--check` mode regenerates to a temp file and fails on any diff (CI and the gatekeeper run it).

### 3.6 Slots (unchanged fields from the previous version, plus the additions above)
```python
Tri = Literal["yes","no","unknown"]

class Slots(BaseModel):
    scheme: Literal["pension_oldage","pension_widow","pension_disability","pension_unknown",
                    "lpg","pm_kisan","scholarship","unknown"] = "unknown"
    symptom: Literal["stopped","never_started","credited_cant_withdraw","partial",
                     "lpg_full_price","lpg_subsidy_missing","lpg_booking_blocked","unknown"] = "unknown"
    since_months: int | None = None
    bank_said: list[str] = []            # normalized lexicon tags: aadhaar, kyc, npci, closed, name, dead, biometric...
    status_text_tags: list[str] = []     # tags decoded from portal/SMS text (tier 2)
    life_cert_done: Tri = "unknown"      # Tri = Literal["yes","no","unknown"]
    biometric_failed: Literal["finger","face","both","no","unknown"] = "unknown"
    marked_dead_or_moved: Tri = "unknown"
    others_affected: Tri = "unknown"
    name_mismatch: Tri = "unknown"
    account_changed: Tri = "unknown"     # opened a new account / switched bank → DBT may be mapped elsewhere
    account_closed: Tri = "unknown"      # old account closed, or bank merged (IFSC changed) → record invalid
    lpg_auth_done: Literal["yes","no","tried_failed","unknown"] = "unknown"
    mobile_linked: Tri = "unknown"
    ekyc_done: Tri = "unknown"
    land_seeded: Tri = "unknown"
    confidence: dict[str, float] = {}    # per-slot confidence for confirm-back
    helper_mode: bool = False
    # added (docs/08): optional context, only from what the person said or the helper picked
    state_code: str | None = None        # e.g. "OD"; used by outages.yaml (F26)
    bank_name: str | None = None         # consent-form pre-fill (F24), only if said
    previous_bank: str | None = None     # mapped-elsewhere case (F24), only if said
    queued_schemes: list[str] = []       # second problem mentioned (docs/08 S2)
    out_of_scope_tag: str | None = None  # e.g. "ration" → OUT_OF_SCOPE
```

## 4. Engine (pure Python, `backend/app/engine/`)

### 4.1 `redact.py`
- Regex on the raw transcript, before anything else:
  - Aadhaar-like: 12 digits (allow spaces/hyphens, and Hindi/English digit words converted by a small number-word normalizer);
  - account-like: 9–18 consecutive digits;
  - `(otp|pin|password|ओटीपी|पिन)\s*\D{0,10}\d{3,8}`.
- Replace with `[REDACTED_LAST4:1234]` (keep last 4 digits only for Aadhaar/account; drop OTP/PIN entirely). Return `(clean_text, sensitive_found: bool)`.
- `sensitive_found` → prompt `sensitive` is spoken before continuing.

### 4.2 `extract_rules.py` (keyless extractor; must be good, it is the default)
- Normalise: lowercase; transliteration-tolerant (Devanagari and Latin Hinglish both, via a small mapping table or `indic-transliteration` if lightweight); strip punctuation; map Hindi number words ("teen", "तीन", "do", "दो") → ints; months ("mahine", "महीने").
- `lexicon.yaml` maps phrases → slot values. Seed it (expand during testing):
  - scheme.pension_oldage: budhapa pension, budhape ki pension, vridha pension, वृद्धावस्था पेंशन, old age pension, pension (default pension_unknown)
  - scheme.pension_widow: vidhwa pension, विधवा पेंशन
  - scheme.pension_disability: viklang pension, divyang pension
  - scheme.lpg: gas, cylinder, silendar, LPG, ujjwala, subsidy gas, gas ka paisa
  - scheme.pm_kisan: kisan nidhi, kisan samman, 2000 ki kisht, 6000 wala paisa, PM kisan, kisan wala paisa
  - symptom.stopped: band ho gayi, ruk gayi, nahi aa rahi, aana band, nahi aayi (+ "pehle aati thi")
  - symptom.never_started: kabhi nahi aayi, ek baar bhi nahi, abhi tak nahi aayi
  - symptom.credited_cant_withdraw: passbook mein dikhta, nikal nahi, nikalne nahi dete, khata freeze
  - symptom.lpg_full_price: poore paise, pura daam, mehenga mil raha, subsidy nahi mil rahi (with lpg)
  - bank_said tags: aadhaar (aadhaar link, aadhaar seed, aadhaar jodo), kyc (kyc, kevaisi, re-kyc), npci (npci, mapper), closed (khata band, account band, closed), name (naam galat, naam alag), dead (mrit, mara hua, dead), biometric (angootha, fingerprint, chehra, face, scan)
  - others_affected.yes: sabki, poore gaon, sabhi logon ki, sab ki ruki
  - biometric_failed.finger: angootha nahi laga, fingerprint fail; .face: chehra scan nahi hua, face fail
  - account_changed.yes: naya khata, doosra khata, bank badla, naye bank mein; account_closed.yes: khata band ho gaya, purana khata band, bank mil gaya, bank merge, IFSC badal gaya
- **Matching is longest-phrase-first.** Many phrases contain shorter ones ("kabhi nahi aayi" ⊃ "nahi aayi"; "khata band" vs "aana band"). Match all lexicon phrases against the normalised text, sort by phrase length (longest first), and once a span of text is consumed by a match, shorter phrases inside that span are ignored. So "kabhi nahi aayi" → `never_started`, not `stopped`. Unit-test every such pair.
- Output: `Slots` delta with confidence: exact phrase 0.9; partial/fuzzy 0.7; inferred default 0.5.

### 4.3 `extract_llm.py` (optional)
- System prompt: "Extract ONLY these fields as JSON matching this schema… If not stated, use 'unknown'. Do not infer causes." Include 6 few-shot examples (Hinglish + Devanagari). Temperature 0. Validate with Pydantic; on failure fall back to the lexicon.
- **Merge policy:** lexicon wins on conflicts unless the LLM confidence is higher AND the lexicon confidence < 0.7. Never let the LLM set `cause_id`.

### 4.4 `decide.py`: rule matching
- Each cause in `causes.yaml` has `match` conditions (all/any/none over slots and tags), a `priority` (lower = checked first) and `weight`.
- Score each cause: hard conditions must hold (`requires`); soft conditions (`supports`) add weight; `contradicts` eliminates.
- `confidence = top_score / (top_score + second_score + ε)`, clipped.
- **Decide when** confidence ≥ 0.6 and ≥1 `requires` is satisfied with a non-default slot. Otherwise, ask the next question; after 3 questions → decide with alternatives (low-confidence slip) or `UNKNOWN_GENERAL_CHECK`.
- **Hard overrides (checked first):**
  - `others_affected == yes` → `STATE_SIDE_BLOCK`;
  - `marked_dead_or_moved == yes` → `PEN_MARKED_DEAD_OR_MIGRATED`;
  - decoded status-text tags map directly when unambiguous.
- **Status-text decoder:** case-insensitive fuzzy match (e.g. token-set ratio ≥ 85) of the input against every cause's `status_strings`. If several match, the **longest matched string wins**; ties go to the lower `priority` number. A match on fewer than 2 words is ignored. The other matches become `alternatives`.

### 4.5 `questions.py`: adaptive question choice
- Candidate set = causes not eliminated, given current slots.
- For each unanswered slot with a question in `prompts.yaml`, estimate the split it creates among candidates (by each cause's expected value for that slot, from `causes.yaml` `expects`).
- Pick the slot with the best balanced split (maximum entropy reduction with uniform priors × cause `prior`). Ties → the order in the spec table §7.3.
- Never ask a question whose slot is already known with confidence ≥ 0.8. Max 3 questions.

### 4.6 `state_machine.py`
A pure function `step(session, event, knowledge, now, new_ref) -> (session, TurnResponse)` implementing docs/08. Rules:
- **Transitions** follow the journey map in docs/08 §2 and the state → screen table in §3.3. Unit-test every edge, including each global control from each state.
- **Push before change:** every answer pushes `(state, slots, asked)` onto `undo_stack` before applying, so `back` is exact.
- **Confirm fix:** "Nahi" at CONFIRM goes to CONFIRM_FIX; the chosen tile clears only that slot (`scheme` or `since_months`) and re-asks it; "Sab galat" clears the story slots and returns to LISTEN_STORY. Two loops max, then continue with tiles.
- **Contradiction:** if a new answer contradicts a slot set with confidence ≥0.8 (e.g. `symptom=never_started` then "pehle aati thi"), go to CONTRADICTION once with two tiles; the chosen value wins.
- **Two problems:** if a second scheme is detected, keep the first, put the second in `slots.queued_schemes`, and offer it at SLIP → ANOTHER.
- **Out of scope:** lexicon tags (`ration`, `naukri`, `zameen vivad`…) → OUT_OF_SCOPE with the CPGRAMS/helpline card.
- **Sensitive numbers:** never a state; `sensitive_interrupt=true` on the response and the same step continues.
- **Retries:** low confidence (<0.6) or an empty result → shorter re-ask; the second failure switches that step to tiles (`allow_voice` stays true).
- **Prompts:** the response prompt always comes from `prompts.yaml` or the cause's fields, with `audio_sequence` built by `audio.py` (§11). The engine never builds free text.

### 4.7 Decision trace ("Why this answer?")
`decide()` returns `Decision.hits`: every `requires` satisfied, every `supports` that added weight, every `contradicts` that eliminated a cause, any hard override or outage, and any status-string match, each with the slot, value, a one-line `detail_en` and the source ID. The UI shows it in three groups: **Facts we used** (slot values, with the user's own words where available) → **Rules that matched** (with sources) → **Ruled out** (eliminated causes and why). It is the main tool for judges and helpers to trust the answer, and for us to debug a wrong one. The trace is deterministic, so `test_decide.py` asserts on it.

## 5. Slip rendering (`backend/app/slip/`)
- `templates/consent_form.html.j2` (F24): A4 portrait, same fonts and pipeline. Rendered from `forms.yaml` + session slots; Aadhaar, account number, name and signature boxes are always empty (spec §10.1).
- `templates/slip.html.j2`: A5 portrait CSS, Noto Sans Devanagari + Noto Sans (bundled in `backend/app/slip/fonts/`), checkboxes, icons as inline SVG.
- PDF via **WeasyPrint** (correct Devanagari shaping through Pango/HarfBuzz). PNG: render with WeasyPrint to PDF, then `pdftoppm` (poppler-utils), **or** frontend `html-to-image`. Pick one and keep it simple.
- QR via the `qrcode` lib → inline SVG/PNG data URI. Payload: `HS|{ref}|{cause_id}|{yyyy-mm-dd}`. No personal data.
- Ref ID: 5 chars base32 of a random number, prefixed `HS-`.
- **Pre-render on decision:** when the engine reaches EXPLAIN, a FastAPI background task renders slip HTML/PDF/PNG (and the form) into a per-session cache keyed by `(session_id, decision hash)`; the Slip screen reads the cache. The slip footer prints the ref ID and `knowledge_version` (§13).
- Unverified content is always marked: a cause with `verified: false` gets the "कृपया काउंटर पर पुष्टि करें / Please confirm at the counter" banner, and a helpline with `verified: false` gets "(पुष्टि करें / please confirm)" (docs/04 §2).
- The frontend also renders the same slip in HTML for the on-screen preview (fetch `/slip.html` and show it in an iframe, or render it client-side from the same JSON).

## 6. Frontend structure
```
frontend/src/
  main.tsx  App.tsx  brand.ts (reads ../../shared/brand.json at build)
  api/
    types.gen.ts             # GENERATED from OpenAPI (§3.5). Never edit by hand
    client.ts                # fetch wrapper: retries same turn_id, maps error.prompt_key, offline detection
  conversation/
    useConversation.ts       # holds the last TurnResponse; sends TurnRequests (seq, turn_id); resume + replay
    ScreenRouter.tsx         # renders by response.screen — the only place screens are chosen
  voice/
    VoiceController.ts       # FSM idle→speaking→listening→processing; owns mic + speaker; barge-in; unlock
    VoiceIn.ts               # interface: start(), stop(), onResult(text, conf), onEnd(), onError(code)
    WebSpeechIn.ts  RecorderIn.ts  DemoIn.ts  TapIn.ts
    VoiceOut.ts              # play(prompt): audio_sequence → /api/tts → speechSynthesis (if a hi voice exists) → none
    capabilities.ts          # S0 detection: recognition, MediaRecorder, real hi-IN voice, online
  screens/ Consent Tell Choose Confirm Question StatusText Explanation Slip Info Done Saved DemoPicker Providers
  components/ MicButton Tile TileGrid ControlsBar ProgressDots BigText StatusChip LevelMeter
              ExplanationCard PracticeButton WhyPanel SlipPreview
  storage/ savedSlips.ts     # IndexedDB, wrapped in try/catch
  i18n/ hi.json en.json
```
- **Browser support:** Web Speech recognition works in Chrome (desktop + Android); not in Firefox. Safari support is partial: treat it as "try, and fall back on any error". `capabilities.ts` picks the input mode `webspeech → recorder (Sarvam key) → tiles-only` (docs/08 S0). Tiles-only completes every golden flow.
- **Privacy note for the README:** Chrome's Web Speech sends audio to Google's speech service; say so, and that the Sarvam path or the tap path avoids it.
- **Android voice caveat:** `speechSynthesis.getVoices()` may list `hi-IN` voices that aren't installed and then silently use English. `capabilities.ts` speaks a test utterance only after the audio-unlock tap and checks `onstart`/voice `lang`; otherwise rely on pre-rendered audio (§11).
- **Autoplay:** nothing plays before the consent tap (browsers block audio without a user gesture). The tap unlocks an `AudioContext` and is reused for all playback.
- **Microphone needs HTTPS** on any non-localhost URL (matters for the optional live link).
- PWA manifest + service worker caching the shell, fonts and audio.

## 7. Docker
`docker-compose.yml`
```yaml
services:
  app:
    build: .
    ports: ["3000:3000"]
    environment:
      - PORT=3000
      - SARVAM_API_KEY=${SARVAM_API_KEY:-}
      - GEMINI_API_KEY=${GEMINI_API_KEY:-}
      - LOG_LEVEL=${LOG_LEVEL:-info}
      - SESSION_TTL_HOURS=${SESSION_TTL_HOURS:-24}
      - SESSION_DB=${SESSION_DB:-}          # optional SQLite path for sessions + stats
      - DEBUG=${DEBUG:-}
    restart: unless-stopped
```
- **Do not use `env_file`.** `env_file: required: false` needs Compose ≥2.24, and a plain `env_file: .env` fails when `.env` is missing. The `${VAR:-}` form works on every Compose v2: Compose reads a `.env` next to the file automatically if one exists, and substitutes empty strings if it doesn't.
- One service only (decision #6). Research file 07 sketches separate `web` + `api` services; that sketch is superseded.
- An empty key string means "not set": `config.py` treats `""` the same as missing.

`Dockerfile` (multi-stage):
1. `node:20-slim` → `npm ci && npm run build` (frontend → `dist/`)
2. `python:3.11-slim` → `apt-get install -y --no-install-recommends ffmpeg libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b fonts-noto-core poppler-utils` → `pip install -r backend/requirements.txt` → copy `dist/` to `backend/app/static/` → `CMD uvicorn app.main:app --host 0.0.0.0 --port 3000 --workers 1` (one worker: the default session store is in memory, §3.4)
- The image must build offline from pinned deps (no model downloads). Target < 1 GB.

`.env.example`
```
# All optional. The app runs fully without any of these.
SARVAM_API_KEY=your-sarvam-key-here
GEMINI_API_KEY=your-gemini-key-here
LOG_LEVEL=info
SESSION_TTL_HOURS=24
SESSION_DB=
DEBUG=
```

## 8. Testing (the pyramid)
| Layer | Where | What | Owner |
|---|---|---|---|
| Data | `scripts/validate_data.py` (also a pytest) | Schema + cross-refs (§13) | knowledge-curator |
| Unit | `backend/tests/engine/` | redact (Hindi/English digits, number words, spaced digits); extract_rules (≥60 utterances, longest-phrase-first pairs); questions; decide (each cause's minimal trigger, contradictions, overrides, outages, **trace contents**); state_machine (every transition × every control) | dialogue-engineer |
| Rendering | `backend/tests/slip/` | Devanagari PNG check, no session digits on slip/form, banners, QR payload | documents-engineer |
| Contract | CI | `gen_api_types.sh --check`; response models validate | platform-engineer |
| Scenario | `backend/tests/scenarios.yaml` + `test_scenarios.py` | ≥40 full conversations: G1–G7 by voice text **and** tap-only, a mishearing variant per golden flow, low-confidence, unknown, sensitive number at each step, off-topic, contradiction, confirm-fix, two problems, out of scope, helper mode, every control. Every cause has ≥1 scenario | qa-evaluator |
| E2E | `e2e/` Playwright vs the Docker container (no keys) | Home loads; Demo G1 → slip PDF downloads; tap-only G3; mic denied; network drop resumes; refresh resumes; 360×800 screenshots | qa-evaluator |
| Gate | `scripts/preflight.sh` (§15) | Fresh clone, no `.env`, compose up, smoke, secrets, `.env.example`, line count | platform-engineer |
| Human | docs/06 §4 | Real users + one bank/BC/CSC expert | team |

- `scripts/run_scenarios.py` prints accuracy (overall + golden), average turns, and writes `docs/submission/scenario_results.md` (a deck number: "N/N scripted cases correct").
- CI: `.github/workflows/ci.yml` → validate data → pytest → frontend build + type check → `docker build` → start container → Playwright smoke.
- **Manual pre-submit:** fresh clone on a second laptop → `docker compose up` (no `.env`) → main screen at :3000 → Demo G1 → download the PDF.

## 9. Security and privacy checklist
- [ ] Redaction before logging/LLM/storage (unit-tested)
- [ ] No raw audio persisted; STT temp files deleted after the request
- [ ] Logs contain session id, state and cause_id only
- [ ] CORS same-origin; no secrets in the frontend bundle (keys only server-side)
- [ ] `.env` gitignored; `.env.example` only placeholders
- [ ] Slips contain no Aadhaar/account numbers; QR has no personal data
- [ ] Consent line shown and spoken
- [ ] Rate limit and body-size limits on (§12)
- [ ] `/api/debug/*` disabled unless `DEBUG=1`
- [ ] Live link (if any) served over HTTPS (microphone requirement)
- [ ] README states that Chrome Web Speech uses Google's speech service; tap path and Sarvam path avoid it

## 10. Extensibility hooks for later features
**Phone call + WhatsApp/SMS follow-up channels are specified in `docs/07_ROUND3_CALL_AND_WHATSAPP.md`.** Design choices that keep them easy to add (or to build right away):
- `state_machine.step()` stays channel-agnostic. An answer can arrive as `tile`, `dtmf` or text. Add `channel: "web"` to the session (default).
- The slip renders as **PNG + PDF**. Explanations must also be producible as a plain TTS script (for WhatsApp voice notes).
- Prompts keep stable keys in `prompts.yaml`, so a `prompts.phone.yaml` (shorter, keypad hints) can be added later.
- Future modules: `backend/app/channels/telephony/` (Twilio demo adapter, then Exotel/Plivo) and `backend/app/notify/` (WhatsApp Cloud API, DLT SMS). New env vars are all optional ("not configured").

- `causes.yaml` is scheme-agnostic: new schemes = new entries + lexicon + questions.
- `decide.py` checks `outages.yaml` (state + scheme, active, verified ≤30 days) before scoring, as part of the `STATE_SIDE_BLOCK` hard override (docs/04 §3). `state` is an optional slot filled only from the story or the helper-mode picker.
- A 7-day follow-up call (F27, docs/07) only needs the ref ID, consent and a phone number held by the notify module; the engine is unchanged.
- The provider interfaces allow adding a telephony channel (an IVR adapter feeding `/api/turn`).
- A `case_outcome` endpoint stub for operator feedback (P2/R3).
- Language packs: `prompts.{lang}.yaml`, `lexicon.{lang}.yaml`, `i18n/{lang}.json`.

## 11. Audio plan (good Hindi voice with no keys)
| Audio | Source | Path |
|---|---|---|
| Fixed prompts (every `prompts.yaml` key, hi) | pre-rendered once with Sarvam Bulbul by `scripts/render_prompts.py` | `frontend/public/audio/prompts/{key}.mp3` |
| Per-cause lines: explain, office, ask (normal + **slow** for Practice) | pre-rendered | `audio/causes/{cause_id}/{explain,office,ask,ask_slow}.mp3` |
| Confirm sentence (dynamic) | **stitched from fragments**: `[scheme] [since] [tail]`, e.g. "Aapki budhape ki pension" + "teen mahine" + "se nahi aayi. Sahi hai?" | `audio/frag/scheme/{scheme}.mp3`, `audio/frag/since/{1..24,few}.mp3`, `audio/frag/tail/{symptom}.mp3` |
| Tile labels | pre-rendered | `audio/tiles/{tile_id}.mp3` |
| Anything else dynamic | Sarvam TTS (key) → `speechSynthesis` (real hi voice) → text only | — |

- `backend/app/audio.py` (pure) builds `Prompt.audio_sequence` from keys and slots; the frontend plays the clips back to back (pre-loaded, ~80 ms gap).
- `render_prompts.py` writes `frontend/public/audio/manifest.json` with a hash of each clip's text; `validate_data.py` warns when a text changed but its clip is stale or missing. Missing clips never break anything (fallback chain).
- Budget: ~300 clips × ~20 KB ≈ 6 MB, committed. Rendering costs well under the ₹100 free Sarvam credit (verify the per-character price before running).
- Voice: one female voice everywhere, slow pace (Bulbul `pace` ≈ 0.9; `ask_slow` ≈ 0.75). Check exact parameter names in the current Sarvam docs.

## 12. Reliability: timeouts, circuit breaker, fallbacks
| Call | Timeout | On failure |
|---|---|---|
| Sarvam STT | 6 s | Use the Web Speech result if any; else re-ask with tiles |
| Sarvam TTS | 4 s | Pre-rendered clip → `speechSynthesis` → text |
| LLM extraction (Sarvam/Gemini) | 4 s | Lexicon result only |
| OCR (P2) | 8 s | "Padhkar sunaiye" (status text by voice) |
| Slip PDF render | 5 s | `window.print()` of slip HTML |

- **Circuit breaker:** 3 consecutive failures of one provider → mark it `degraded` for 5 minutes and use the keyless path; `/api/providers` lists it in `degraded` (the status chip shows it).
- **No retries inside a turn** for paid providers (they would blow the latency budget); the client retries the whole turn with the same `turn_id` instead.
- **Rate limit:** 60 turns/min per IP (token bucket); audio uploads ≤2 MB; request bodies ≤64 KB otherwise.
- **Startup never depends on providers.** `config.py` only reads env vars; providers are probed lazily.

## 13. Knowledge loading and validation (`backend/app/knowledge/`)
- `loader.py` reads every YAML once at startup into Pydantic models (`Cause`, `LexiconEntry`, `PromptText`, `Form`, `Outage`, `Helpline`, `Source`) and builds a `Knowledge` object passed into the engine (read-only).
- `validate.py` (used by `scripts/validate_data.py`, CI and a pytest) checks: every document/helpline/source/form ID referenced exists; every cause has hi + en for title/explain/office/ask; every slot or value a cause references exists in `Slots`; every question slot has a prompt; no duplicate or lone-generic status strings; lexicon phrases don't collide across slots without a longest-phrase rule; every prompt key used in code exists in `prompts.yaml`; every cause has ≥1 scenario; outage entries have sources and dates.
- `knowledge_version` = short hash of all YAML, shown in `/api/health` and printed on the slip footer, so a slip can be traced to the rules that produced it.

## 14. Observability, stats and evidence
- **Logs:** one JSON line per turn: `ts, session_id, seq, state_from, state_to, event_kind, stt_source, providers_used, latency_ms, cause_id?, sensitive (bool)`. **Never** the transcript or any digits.
- **Stats** (`store/stats.py`, aggregate counters only, SQLite if `SESSION_DB` is set, else memory): sessions started/completed, completion rate, median time to slip, median turns, input mode share (voice / tiles / typed), fallback counts, cause distribution, outcomes from S9, and the same broken down by `tester_tag`. `GET /api/stats` feeds the Providers screen and the deck's evidence slide.
- **Debug (dev only):** `GET /api/debug/session/{id}` returns the redacted session, enabled only when `DEBUG=1`.

## 15. Gates automation (`scripts/preflight.sh`)
Runs locally and in CI before tagging:
1. `git clone` the current commit into a temp dir; confirm there is no `.env`.
2. `docker compose up -d --build`; wait for `/api/health` (timeout 180 s).
3. `curl :3000` returns our app shell (check for the root element id and the brand name from `shared/brand.json`).
4. Playwright smoke (Home → Demo G1 → slip PDF).
5. Secret scan: no key-like strings in the tree or history; `.env` not tracked.
6. Every env var read in `config.py` is listed in `.env.example`.
7. Own-code line count (backend + frontend + scripts, excluding generated and vendored files) printed; fail under 300.
8. `docker compose down`. Exit non-zero on any failure.
