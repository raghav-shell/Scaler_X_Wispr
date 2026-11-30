# AGENTS.md — instructions for Codex (and any non-Claude coding agent)

This project was built with Claude Code using a tech-lead session plus 11 file-owning subagents. This file gives Codex the same rules and workflow.

**Start here, in order:**
1. `HANDOFF.md` — current state, what's in progress, what's left, setup, the merge gate. **Read it first.**
2. `CLAUDE.md` — the project brief: product, hackathon gates, architecture and privacy rules, stack, repo layout, commands. Every rule in it applies to you too (wherever it says "Claude Code", read "you").
3. `docs/DECISIONS.md` — every decision #1–#82; later entries override earlier docs.
4. The spec docs as needed: `docs/02` (product), `docs/03` (architecture), `docs/04` (taxonomy seed; the YAML in `backend/app/data/` is now the source of truth), `docs/08` (authoritative user flows), `docs/PHASE1_INTERFACES.md` (module interfaces and file ownership), `docs/06` (submission kit).

## Non-negotiable rules

- **Commits show only the repo owner's name.** No `Co-Authored-By`, no "Generated with …", no AI attribution in commit messages, tags or PR descriptions.
- **Never narrow scope** to save time; order the work instead.
- **`main` stays submittable**: `docker compose up --build` with no `.env` and no keys serves the app on http://localhost:3000. Merge to `main` only after the gate in `HANDOFF.md` §4 passes.
- **Hackathon gates** (`CLAUDE.md` §2), **architecture** (§3: the AI only extracts; deterministic rules in `backend/app/engine/` decide; engine is pure, no I/O; server-driven UI; product name only in `shared/brand.json`), **privacy** (§4: redact Aadhaar/account/mobile/OTP before logging, LLM calls and storage; no sensitive digits ever reach an LLM — DECISIONS #59).
- `backend/app/contracts.py` is the API. Change it only additively (new optional fields), log it in `docs/DECISIONS.md`, then run `scripts/gen_api_types.sh` and `cd frontend && npx tsc --noEmit`.
- `research/` is read-only. New sources go in `docs/submission/sources_addendum.md`.
- Never commit secrets, real personal data or real Aadhaar/account numbers. `.env` is gitignored.

## Roles (do them one at a time; each has a full brief)

The role definitions live in `.claude/agents/<role>.md` — read the one for the work you're doing and follow it, including its file ownership and its report format:

| Role | Owns |
|---|---|
| platform-engineer | `backend/app/{main,config,errors,brand,observability}.py`, `backend/app/api/*` except slip/stt/tts/ocr-UI, `store/`, `providers/{base,llm_*,ocr_*}.py`, Docker, CI, `scripts/{preflight,gen_api_types}.sh` |
| dialogue-engineer | `backend/app/engine/**`, `backend/app/data/{lexicon,prompts,demo_scripts}.yaml`, `backend/tests/engine/**` |
| knowledge-curator | `backend/app/data/{causes,helplines,forms,outages,sources}.yaml`, `backend/app/knowledge/**`, `scripts/validate_data.py`, `docs/VERIFICATION_LOG.md` |
| voice-engineer | `frontend/src/voice/**`, `backend/app/providers/{stt_*,tts_*}.py`, `backend/app/api/{stt,tts}.py`, `scripts/render_prompts.py`, `frontend/public/audio/**` |
| interface-engineer | `frontend/src/**` except `voice/` and `api/types.gen.ts`; `frontend/public/**` except `audio/`; `frontend/package.json` |
| documents-engineer | `backend/app/slip/**`, `backend/app/api/slip.py`, `backend/tests/slip/**` |
| qa-evaluator | `backend/tests/scenarios.yaml`, `backend/tests/test_scenarios.py`, `scripts/run_scenarios.py`, `e2e/**` |
| pitch-writer | `README.md`, `docs/submission/**` |
| gatekeeper | read-only reviewer — run its 8-check list (`.claude/agents/gatekeeper.md`) before every merge |
| open-source-scout / fetcher | research before adding a dependency; safe, recorded downloads (`assets/MANIFEST.md`) |
| tech lead (you, between roles) | `backend/app/contracts.py`, `shared/brand.json`, `docs/DECISIONS.md`, `docs/PHASE1_INTERFACES.md`, merges |

## Commands

```bash
scripts/dev_setup.sh                                   # one-time setup
cd backend && .venv/bin/python -m pytest -q -o addopts=""
backend/.venv/bin/python scripts/validate_data.py
backend/.venv/bin/python scripts/run_scenarios.py
scripts/gen_api_types.sh --check
cd frontend && npx tsc --noEmit && npm run build
docker compose up -d --build && (cd e2e && npx playwright test); docker compose down
scripts/preflight.sh --worktree                        # before commit; scripts/preflight.sh after
```

## What to do next

Follow `HANDOFF.md` §5 (finish W1–W13), then §4 (gate and merge), then §6 (backlog), and remind the user of §7 (human-only steps). Deadline: Mon 30 Nov 2026, 23:59 IST; target submit 20:00 IST.
