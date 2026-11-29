# HANDOFF — continue this project from another Claude Code or Codex account

Written 30 Nov 2026 (Mon) by the previous Claude Code session (main session / tech lead), when the original account hit its usage limit.
**Deadline: Mon 30 Nov 2026, 23:59 IST. Target submit: 20:00 IST. One submission only.**

Read this file, then `CLAUDE.md` (Claude) or `AGENTS.md` (Codex), then `docs/DECISIONS.md` (#1–#71). Those three files are the whole state of the project.

---

## 0. Rules from the team that override every default

1. **Commits show only Raghav's name.** Never add `Co-Authored-By: Claude`, "Generated with Claude Code", or any AI attribution to commits or PR descriptions. Use the local git identity as it is.
2. **Never narrow scope** to save time or usage. Ordering work (critical path first) is fine; dropping work is not, unless the user says so.
3. **Keep `main` submittable at all times**: `docker compose up --build` with no `.env` and no keys must serve the app on :3000. Work lands on `main` only after the gate checks in §4 pass.
4. Everything in `CLAUDE.md` §2–§4 (hackathon gates, architecture principles, privacy) applies unchanged.

## 1. Where the code is

- Repo: https://github.com/raghav-shell/Scaler_X_Wispr — **appears to be private; must be made Public before submission** (Settings → General → Change visibility).
- `main` = commit `7bca922`, tag `v0.9-phase1`: Phase 0 + Phase 1, gatekeeper 8/8 PASS, preflight PASS from a fresh clone, e2e 19/19. Submittable.
- **`wip/phase3-handoff`** = `main` + everything done after Phase 1 (Kannada, submission texts, feature audit, part of the gap fixes). Not yet gatekeeper-reviewed. **Continue on this branch** and merge to `main` after §4 passes.

State of `wip/phase3-handoff` when handed off (checked by the previous session):

| Check | Result |
|---|---|
| `cd backend && .venv/bin/python -m pytest -q -o addopts=""` | 1032 passed |
| `backend/.venv/bin/python scripts/run_scenarios.py` | 79/79 scenarios, cause accuracy 77/77, golden 21/21 |
| `backend/.venv/bin/python scripts/validate_data.py` | 0 errors, 3 known warnings |
| `scripts/gen_api_types.sh --check` | up to date |
| `cd frontend && npx tsc --noEmit && npm run build` | pass |
| Docker / e2e / `scripts/preflight.sh` | **not run on this branch yet** |

## 2. Setup on a new machine/account

```bash
git clone https://github.com/raghav-shell/Scaler_X_Wispr.git && cd Scaler_X_Wispr
git checkout wip/phase3-handoff
scripts/dev_setup.sh          # venv + backend deps, frontend + e2e npm ci, Playwright Chromium, checks
```
Needs: Python 3.11 (`uv` recommended), Node 20+, Docker Desktop running. No API keys are needed to build, test or run.

Optional keys (never commit them; `.env` is gitignored): `SARVAM_API_KEY` (STT/TTS/LLM + rendering the pre-recorded voice clips), `GEMINI_API_KEY` (LLM fallback, OCR).

**Claude Code:** the 11 project subagents are in `.claude/agents/` and load automatically (run `/agents` to confirm). Your own `~/.claude` memory is not in the repo — the two rules in §0 are what it contained.
**Codex:** read `AGENTS.md`; work through the same roles one at a time (Codex has no file-owned subagents).

## 3. What is built (all on the WIP branch)

- **Engine** (`backend/app/engine/`, pure Python, no I/O): Hinglish/Devanagari/Kannada normaliser, number words (hi/en/kn), redaction (Aadhaar/account/mobile/OTP, incl. spoken digits and Kannada digits), longest-phrase lexicon extraction + fuzzy fallback, rule-based decision with full trace, hard overrides with read-back below 0.8 confidence (#62), status-text decoder (≥85 apply, 70–85 read back), adaptive ≤3 questions with explicit plans (#61), state machine with every control, two-problem queue, out-of-scope, contradiction, helper mode, LLM merge that never sets a cause and never sees digits (#59).
- **Knowledge** (`backend/app/data/*.yaml` — source of truth since #48): 17 sourced causes with hi/en/kn text and counter questions, helplines, consent form, outages (Odisha resolved on evidence), sources; loader + validator (`scripts/validate_data.py`); `docs/VERIFICATION_LOG.md`.
- **API** (`backend/app/api/`): session, idempotent/ordered/locked `/api/turn`, demo scripts, outcome, stats, providers, health, STT, TTS, practice clip, slip/form/escalation, rate/body limits, SQLite store, LLM adapters (Sarvam, Gemini) with circuit breaker.
- **Documents** (`backend/app/slip/`): A5 slip, A4 consent form, escalation letter; HTML/PDF/PNG; Devanagari and Kannada shaping verified in the container; Kannada + English for `kn` sessions.
- **Frontend** (`frontend/src/`): server-driven screens per docs/08, controls bar, Why panel, demo player, saved slips + "Did it work?", providers/stats, PWA, 3-way language choice (ಕನ್ನಡ/हिंदी/English); voice layer (`src/voice/`: Web Speech hi-IN/kn-IN, recorder → Sarvam, own VAD, clip → Sarvam TTS → browser voice → text).
- **Tests**: backend 1032, scenarios 79 (`backend/tests/scenarios.yaml`), e2e Playwright `e2e/` (31 specs on the last full run), `e2e/MANUAL_CHECKS.md`.
- **Submission texts** (`docs/submission/`): README.md (root), deck_text.md, video_script.md, judge_qa.md, form_answers.md, testing_results.md, feature_audit.md, sources_addendum.md, scenario_results.md.

## 4. Gate before merging anything to `main` (run every time)

```bash
cd backend && .venv/bin/python -m pytest -q -o addopts="" && cd ..
backend/.venv/bin/python scripts/validate_data.py
backend/.venv/bin/python scripts/run_scenarios.py
scripts/gen_api_types.sh --check
(cd frontend && npx tsc --noEmit && npm run build)
docker compose up -d --build && (cd e2e && npx playwright test); docker compose down
scripts/preflight.sh --worktree        # before commit;  scripts/preflight.sh  (clone mode) after commit
```
Claude: also run the `gatekeeper` subagent and merge only on 8/8 PASS. Codex: work through the gatekeeper checklist in `.claude/agents/gatekeeper.md` yourself.
Then: `git checkout main && git merge --no-ff wip/phase3-handoff && git push && git tag -a vX -m ... && git push --tags` (no AI attribution in any message).

## 5. Work in progress when the session stopped (finish these first)

These were being built by subagents that were stopped mid-task. Their partial edits are committed on the WIP branch. For each: read the brief, check what exists, finish it, add tests. Rulings are in DECISIONS #71.

| # | Owner role | Task (DECISIONS #71) | State at hand-off |
|---|---|---|---|
| W1 | interface-engineer | Demo picker shows only G1, G2, G3, G5 (+ G1-KN only in Kannada UI); demos at 1.5× with captions, ~60 s each with real speech; investigate the `02_demo_g1` cold-start flake | not confirmed done |
| W2 | interface-engineer | Helper mode: English UI must not switch the spoken voice — speech stays in `TurnResponse.lang` (hi/kn) | was in progress |
| W3 | interface-engineer | Providers screen shows `Stats.scenario_results` (passed/total, cause and golden accuracy, run date) | not started |
| W4 | interface-engineer | "Did it work? → Nahi": escalation letter **and** the next likely cause's check questions (store `decision.alternatives` check_* when saving); "Abhi gaye nahi" also speaks the documents | not started |
| W5 | interface-engineer | `data-action` hooks: `saved`, `providers`, `escalation`, `outcome_yes`/`outcome_no`/`outcome_not_visited`, `restart_confirm_yes` | not started |
| W6 | interface-engineer | StatusText screen: "Photo of SMS/passbook" button when `/api/providers.ocr != "off"` → POST `/api/ocr` (multipart `file` ≤2 MB, `lang`) → fills the status text | not started |
| W7 | platform-engineer | `/api/turn` also prerenders the slip when a decided session's `lang` changes | in progress |
| W8 | platform-engineer | `GET /api/stats` fills `Stats.scenario_results` from `backend/app/data/scenario_results.json` (written by run_scenarios.py) | in progress |
| W9 | platform-engineer | F18 OCR: `providers/ocr_base.py`, `ocr_gemini.py` (exist, partial), `ocr_sarvam.py` only if Sarvam documents a vision endpoint, `api/ocr.py` (exists, partial) — redact OCR text before returning/logging, 8 s timeout + breaker, never store the image; `/api/providers.ocr` = "off" unless wired AND keyed; tests (`tests/test_api_ocr.py` exists) | partial |
| W10 | voice-engineer | F25: practice plays slow (≈0.8) and phrase by phrase with ~1.2 s pauses even with no keys; English clerk line at normal rate; a 1.5× `rate` for demo mode | unknown — check `src/voice/` |
| W11 | dialogue-engineer | F16: after two consecutive answers mostly in another supported language, offer to switch (`offer_lang.<target>` prompts, yes/no tiles; yes = switch + repeat question; no = never again this session); ignore tiles/controls/digits; not counted as a question; Back works; tests | was writing tests; nothing landed |
| W12 | qa-evaluator | e2e for spoken "dobara/wapas/shuru se" (+ Kannada) on tell and status_text screens; `run_scenarios.py` writes `backend/app/data/scenario_results.json`; scenarios for F16; switch e2e selectors to the W5 hooks; full e2e on a fresh container | partial |
| W13 | pitch-writer | Update every number in README/deck/video/testing to the current results (79/79 scenarios, 77/77 cause accuracy, 21/21 golden, e2e count after the next full run, backend test count); describe Kannada as built but awaiting fluent review; cite `docs/submission/sources_addendum.md` | not started |

## 6. Remaining backlog after §5 (in this order)

1. **Gate + merge** the WIP branch to `main` (§4), push, tag `v1.0-rc`.
2. **P2 F21 offline profile**: optional compose profile `offline` with Vosk small-hi (Apache-2.0, ~42 MB, fetched by `scripts/fetch_assets.sh`, never in the default build) + service-worker caching of fonts/audio; offline TTS = pre-rendered clips + speechSynthesis (no Piper, DECISIONS #41).
3. **P2 F20 helper case list** on this device (IndexedDB) beyond saved slips, with outcome follow-up.
4. **R3 phone channel, demo Level 1** (`docs/07` §8): a "Call mode" in the web app — phone-call UI, 8 kHz-filtered audio, on-screen keypad (DTMF tiles 1/2/3/9/0), same engine (`TurnRequest.kind="dtmf"` already exists). Then Level 2/3 (WhatsApp test number, Twilio trial) only if the team has those accounts.
5. Final submission pass: deck PDF export (≤30 pages, ≤10 MB, text-heavy), video (≤3:00, unlisted YouTube), form answers, final preflight from a fresh clone, final gatekeeper, tag `v1.0`, **make the repo public**, submit by 20:00.

## 7. Things only a human can do (do not fake them)

- **Make the GitHub repo public.**
- **Render the pre-recorded voice clips** (good Hindi/Kannada voice with no runtime keys): `SARVAM_API_KEY=… backend/.venv/bin/python scripts/render_prompts.py` (≈260 hi + Kannada clips, ≈₹21–30 of the ₹100 free credit), then commit `frontend/public/audio/`. Listen once to confirm `chaitra_kn_conversation` is a female voice (#67).
- **Real-device voice test** (Chrome on a low-end Android, iOS Safari tiles path, mic denied): checklist in `e2e/MANUAL_CHECKS.md` (M1–M10).
- **Fluent Kannada review**: checklist in `docs/VERIFICATION_LOG.md` ("Kannada text — machine-written…"); then set `review.kn_reviewed: true` in `backend/app/slip/labels.yaml`.
- **Human verification** (docs/04 §4): call LPG grievance 1800-2333-555, dial `*99*99*1#`, have a bank/BC person read every `ask_en` and counter question and look at the printed consent form, open the NPCI FAQ and Lok Sabha AU2707 in a browser.
- **User tests** (docs/06 §4, `docs/submission/testing_results.md`): restart the container first (stats currently include e2e sessions), use `?tester=T1…`. Fill every `[[TESTING…]]` / `[[CHECK]]` placeholder: `grep -n '\[\[' README.md docs/submission/*.md`.

## 8. How the previous session worked (repeat this)

- Main session = tech lead: owns `backend/app/contracts.py`, `shared/brand.json`, `docs/DECISIONS.md`, `docs/PHASE1_INTERFACES.md`; delegates by file ownership (`docs/PHASE1_INTERFACES.md` §0, docs/09 §1).
- Contract changes are **additive only** (new optional fields), logged in DECISIONS, then `scripts/gen_api_types.sh` and `npx tsc --noEmit`.
- Every agent ends with the report format in docs/09 §3; route its "needs from other agents" lines; settle open questions with a DECISIONS entry.
- Never let two agents edit the same file at once; shared files (`backend/requirements.txt`, `frontend/package.json`) one at a time.
- Usage limits: many parallel agents exhaust a 5-hour window quickly; when an agent is cut off, resume it with a message rather than starting over.
