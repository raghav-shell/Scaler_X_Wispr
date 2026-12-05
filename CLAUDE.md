# CLAUDE.md — Haq Saathi 2.0 (working name)

You are building **Haq Saathi 2.0**, a voice-first assistant for India, for **Round 2 of the Scaler × Wispr Flow "Build for Bharat / India Runs on Voice" hackathon**. Team RE:SET: Kanishka Mangal, Sarvagya Sharma, Raghav Sharma.

**Status (6 Dec 2026): Round 2 submitted (30 Nov) and shortlisted. Next: Round 3 finale on 13 Dec 2026 (Scaler Bengaluru), same idea. Read `HANDOFF.md` first.**

Read these before writing code. They are the source of truth:

| File | What it holds |
|---|---|
| `docs/01_HACKATHON_CONTEXT.md` | Hackathon rules, hard submission gates, Round 1 submissions (verbatim), research summary |
| `docs/02_PRODUCT_SPEC.md` | What we build: users, flows, conversation design, features with priorities (P0/P1/P2) |
| `docs/03_ARCHITECTURE.md` | Architecture: §0 one-page summary, layers, **API contracts**, engine, audio plan, reliability, validation, observability, gates automation |
| `docs/04_CAUSE_TAXONOMY.md` | The diagnosis knowledge: causes, triggers, office, exact ask, documents, sources; plus `outages.yaml` and `forms.yaml` seeds |
| `docs/05_BUILD_PLAN.md` | Time-boxed build order, definition of done, test plan |
| `docs/06_SUBMISSION_KIT.md` | README requirements, deck text outline, 3-min video script, user-testing protocol |
| `docs/07_ROUND3_CALL_AND_WHATSAPP.md` | Phone-call channel (F22) + post-call WhatsApp/SMS follow-up (F23) + 7-day follow-up call (F27): full spec. Planned for the Round 3 finale; build it whenever the team decides there is time |
| `docs/08_USER_FLOWS.md` | **Authoritative user flows:** every screen, branch, failure and control; flow acceptance checklist |
| `docs/09_CLAUDE_CODE_AGENTS.md` | The subagent team, file ownership, the prompt that creates the agents, and phase prompts |
| `research/` | Full research (competitors, evidence, sources). Read only when you need evidence |

---

## 1. One-paragraph product summary

Elderly pensioners, farmers and poor households lose welfare money (old-age/widow/disability pension, PM-KISAN, LPG subsidy, scholarships) because of invisible plumbing failures: Aadhaar not seeded to the bank or NPCI mapper, frozen KYC, a missing life certificate, failed fingerprint or face checks, name mismatches, being wrongly marked dead, or state-side software failures. The system shows a cryptic English status, if anything. The fix sits at a *different* office, and people make repeated wasted trips. **Haq Saathi listens to the person's story in Hindi/Hinglish, by voice. It asks at most 3 short spoken questions and uses deterministic rules to find the likely cause. It explains the cause aloud in their language and produces a bilingual (Hindi + English) Action Slip listing which office to go to, the exact sentence to say, which documents to carry, and an escalation draft if nothing happens. For Aadhaar-seeding causes it also prints the bank's seeding consent form, pre-filled except the Aadhaar/account numbers, which the person writes by hand.** A helper (relative, CSC operator, bank agent) can run it on someone's behalf.

Positioning: *"Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do. Spoken in your language, printed in theirs."*

## 2. Non-negotiable hackathon gates (violating any = disqualification)

1. **`docker compose up` from a fresh clone must start the app and show the main screen on `http://localhost:3000`, with NO `.env` file and NO API keys.** Never make startup depend on a key, a model download that needs a token, or network access to a paid API.
2. Features that need a key degrade gracefully: show "SARVAM_API_KEY not set — using browser speech / demo mode". Never crash.
3. Commit a `.env.example` listing every env var with placeholder values. **Never commit real keys.** Keep `.env` in `.gitignore`.
4. The port in `docker-compose.yml` (`3000:3000`) must show **our app**, not a default server page.
5. ~300+ lines of **our own code written during the hackathon** (we'll have far more). No large copied starter templates.
6. The repo will be public. No secrets, no real personal data, no real Aadhaar/account numbers anywhere: code, fixtures, tests, logs or screenshots.

## 3. Architecture principles (do not violate)

- **The AI listens and reads; deterministic rules decide.** The LLM (when available) only extracts structured slots from speech. The cause is chosen by the rule engine in `backend/app/engine/` from `backend/app/data/causes.yaml`. Never let an LLM invent a cause, office, document or rule. (ARMMAN's FormBharo research: real ASR errors cut LLM form-filling accuracy by up to ~41 points; rules recover it.)
- **Works with zero keys, end to end.** In Chrome, use the browser Web Speech API (`hi-IN`) for STT, `speechSynthesis` or pre-rendered audio for TTS, and the **keyword/lexicon extractor** (`backend/app/engine/extract_rules.py`) in place of an LLM. The real engine and real slip generation always run. Demo Mode adds scripted conversations for judges.
- **Progressive enhancement via provider adapters:** `STTProvider`, `TTSProvider`, `LLMProvider`, chosen at runtime by which env vars exist. Sarvam (Saaras v4 STT, Bulbul v4 TTS, sarvam-105b LLM) is the primary paid provider; Gemini 3.5 Flash-Lite is the optional LLM fallback.
- **Status-optional input.** Tier 1: spoken story only (default). Tier 2: user reads out or types a status message/SMS (P1: photo + OCR). Tier 3: a helper reads the portal screen aloud. The engine must give a useful slip with tier 1 alone ("questions to ask at the counter").
- **Confirm before deciding.** Read back any key fact below 0.8 confidence. Read numbers digit by digit. Summarise and confirm ("Aapki budhapa pension March se nahi aayi. Sahi hai?") before diagnosing.
- **Never more than 6 user turns** from first word to slip in the golden flows.
- **Contracts first, server-driven UI.** `backend/app/contracts.py` defines the API; the frontend uses generated types (`frontend/src/api/types.gen.ts`) and renders whatever `screen` the server returns. No business rules in the frontend. Contract changes go through the main session + `docs/DECISIONS.md`.
- **Pure, deterministic engine.** `engine/` does no I/O; clock and random IDs are injected. Same input → same output → every flow is testable and replayable.
- **Never a dead end.** Every step can be finished by voice or by picture tiles (tap-only path); every failure has a spoken next step (docs/08 §6).
- **Product name is a placeholder.** All user-facing names come from ONE place: `shared/brand.json` (`productName`, `productNameHi`, `tagline`), read by both frontend and backend. Never hardcode "Haq Saathi" anywhere else.

## 4. Privacy and safety rules (enforce in code)

- Never ask for, store or log a full Aadhaar number, bank account number, OTP, PIN or password. If the transcript contains a 12-digit sequence (Aadhaar-like), a 9–18-digit account-like sequence, or the words OTP/PIN followed by digits: **redact before any LLM call, logging or storage**, and speak: "Poora number mat boliye, sirf aakhri 4 ank kaafi hain."
- Store at most the last 4 digits. Raw audio is never persisted. Session data lives in memory/SQLite with a TTL (24h). Slips are saved on the user's device (IndexedDB), not on the server, unless helper mode explicitly saves them.
- Spoken consent line at session start (see the spec). Don't send real user audio to free tiers that train on data (Gemini free tier).
- Every cause shown carries its `source_url` and a `last_verified` date. Unverified rules are flagged in the UI and slip ("Kripya counter par confirm karein"). The fallback cause is honest: "Mujhe pakka nahi pata — yeh parchi CSC/bank par dikhaiye."
- No medical, legal or financial advice beyond the taxonomy. Off-topic → "Main sirf sarkari paise ki madad karti hoon." (The voice persona is female everywhere: "karungi", "karti hoon". See docs/02 §7.2.)

## 5. Stack (decided; change only with a strong reason)

- **Backend:** Python 3.11, FastAPI, Pydantic v2, PyYAML, Jinja2 + **WeasyPrint** (slip PDF with correct Devanagari shaping; **do not use ReportLab for Hindi, it renders conjuncts wrongly**), `qrcode`, `httpx`. Tests: pytest.
- **Frontend:** React + TypeScript + Vite, mobile-first PWA, Tailwind CSS. Browser APIs: Web Speech (`webkitSpeechRecognition`), `speechSynthesis`, MediaRecorder, IndexedDB (via `idb-keyval`), Web Share API. Optional `@ricky0123/vad-web` for end-of-speech detection.
- **Fonts:** Noto Sans Devanagari + Noto Sans (bundled locally in the image, no CDN at runtime).
- **Container:** ONE `app` service. A multi-stage Dockerfile builds the frontend, and FastAPI serves the static build plus `/api/*` on port 3000. Install `ffmpeg` (audio conversion) and the WeasyPrint system libs (pango, harfbuzz). An optional compose profile `offline` adds Vosk small-hi STT (P2).
- **CI:** GitHub Actions runs `pytest` plus `docker build`.

## 6. Repo layout (target)

```
/
├── CLAUDE.md  README.md  docker-compose.yml  Dockerfile  .env.example  .gitignore
├── shared/brand.json                 # product name / tagline: the ONLY place the name lives
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app, static serving, routers
│   │   ├── contracts.py              # Pydantic API models (frozen in Phase 0; main session owns)
│   │   ├── config.py                 # env detection → provider availability
│   │   ├── api/                      # session.py, turn.py, slip.py, providers.py, health.py
│   │   ├── engine/                   # state_machine.py, extract_rules.py, extract_llm.py, decide.py, questions.py, redact.py, audio.py
│   │   ├── knowledge/                # loader.py, models.py, validate.py (YAML → validated Knowledge)
│   │   ├── store/                    # sessions.py (memory TTL | SQLite), stats.py
│   │   ├── observability.py          # structured logs (no transcripts)
│   │   ├── providers/                # stt_*.py, tts_*.py, llm_*.py (base + sarvam + gemini + none)
│   │   ├── slip/                     # render.py, templates/slip.html.j2, templates/consent_form.html.j2, escalation.py
│   │   └── data/                     # causes.yaml, lexicon.yaml, prompts.yaml, helplines.yaml, demo_scripts.yaml, forms.yaml, outages.yaml
│   └── tests/                        # engine/, slip/, test_scenarios.py, scenarios.yaml, fixtures/
├── frontend/
│   ├── src/ (api/types.gen.ts, conversation/, screens/, components/, voice/, storage/, i18n/)
│   └── public/audio/                 # pre-rendered clips: prompts/, causes/, frag/, tiles/, manifest.json
├── e2e/                              # Playwright tests against the Docker container
├── scripts/                          # render_prompts.py, run_scenarios.py, validate_data.py, gen_api_types.sh, preflight.sh, fetch_assets.sh
├── assets/MANIFEST.md                # provenance of every fetched file (fetcher)
├── .claude/agents/                   # the 11 subagents (created with docs/09 Prompt A)
├── docs/                             # specs (this context); docs/scout/ (scout reports), docs/submission/ (deck, video, results)
└── research/                         # research (read-only)
```

## 7. Commands (keep these working)

```bash
docker compose up --build            # must work with no .env
cd backend && pytest -q              # engine + scenario suite must pass
python scripts/run_scenarios.py      # prints cause accuracy over scenarios.yaml
python scripts/validate_data.py      # schema + cross-reference checks on all YAML
scripts/gen_api_types.sh [--check]   # regenerate (or verify) frontend/src/api/types.gen.ts
npx playwright test                  # e2e against the running container (from e2e/)
scripts/preflight.sh                 # fresh-clone hackathon gate check; run before every tag
cd frontend && npm run dev           # local UI dev (proxy /api → :3000 or :8000)
```

## 8. Working agreements for Claude Code

- The priority labels (P0/P1/P2/R3) in the docs are a **suggested order, not restrictions**. The team decides what to build and when; build any feature they ask for. **Always keep `main` submittable** (Docker starts with no keys) whatever is being built.
- After each feature: run `pytest`, run `docker compose up --build`, open the app, check the main screen loads with no keys.
- The engine is pure Python with no I/O and is fully unit-tested. Every cause in `causes.yaml` has ≥1 scenario in `tests/scenarios.yaml`.
- Never hardcode Hindi or English UI strings in components. Use `frontend/src/i18n/{hi,en}.json` and backend `prompts.yaml`.
- Mobile-first. Test at 360×800. Text ≥20px. Touch targets ≥48px. High contrast.
- Keep dependencies few and boring. No GPU, no gated Hugging Face models, no paid-API calls at build time.
- If something in these docs is ambiguous, choose the simpler option that keeps the gates green, and note the choice in `docs/DECISIONS.md`.
- Don't put teammates' personal data, or any real beneficiary's data, in the repo.

## 9. Working with subagents (docs/09)
- The main session is the **tech lead**: it owns `contracts.py`, `brand.json`, `DECISIONS.md` and merges; it delegates everything else to the subagent that owns those files (docs/09 §1).
- Ask **open-source-scout** before writing any non-trivial component or adding a dependency. Ask **fetcher** for anything that must be downloaded; never fetch ad hoc.
- Run **qa-evaluator** after each feature and **gatekeeper** before every merge to `main`. One FAIL = don't merge.
- Never let two agents edit the same file at the same time. Shared files (`requirements.txt`, `package.json`) are changed one agent at a time.
- Each agent ends with the report format in docs/09 §3; route its "needs from other agents" lines.

## 10. Team rules and hand-off (added 30 Nov 2026)
- **Commits and PRs show only the repo owner's name.** Never add `Co-Authored-By: Claude`, "Generated with Claude Code" or any AI attribution.
- **Never narrow scope** to save time or usage; order the work instead.
- **Current state, in-progress work and next steps are in `HANDOFF.md`.** Read it before doing anything else. Decisions #1–#82 are in `docs/DECISIONS.md`; Codex agents use `AGENTS.md`.
