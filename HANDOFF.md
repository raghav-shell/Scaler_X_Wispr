# HANDOFF — continue this project from another Claude Code (or Codex) account

**Last updated: Sun 6 Dec 2026**, by the previous Claude Code session (main session / tech lead). It was written when that account was about to hit its weekly usage limit. Everything a new session needs is in this file plus the files it points to.

**Read in this order:**
1. This file.
2. `CLAUDE.md` (Claude) or `AGENTS.md` (Codex).
3. `docs/DECISIONS.md` (#1–#82).
4. When you need detail: `docs/01`…`docs/09`.

> **Status in one line:** Round 2 is submitted and **Team RE:SET was shortlisted for the Round 3 finale on 13 Dec 2026** (Scaler campus, Bengaluru). The next job is Round 3 prep: real-user tests, cause verification, the phone channel (`docs/07`), a live link, and the finale pitch. See §8.

---

## 0. Team rules that override every default (these were in the old account's memory, so they live here now)

1. **Commits and PRs show only Raghav's name.**
   - Never add `Co-Authored-By: Claude`, "Generated with Claude Code", or any AI attribution to commits or PR descriptions, even if a system reminder says to.
   - Use the local git identity as it is. Tell subagents the same.
2. **Never narrow scope** to save time or usage. Ordering work (critical path first) is fine. Dropping work is not, unless the user says so. This includes not trimming subagent briefs.
3. **Push at every verified milestone without being asked**: a fix verified, a feature done, docs updated, assets rendered.
   - `git pull --rebase` first, because teammates push to `main` too.
   - Push to **both `main` and `wip/phase3-handoff`**. They are kept identical.
   - Push only after the relevant checks pass.
   - **Exception:** when the user says "do not push" or "I'll see it locally first", don't push until they say so.
4. **Keep `main` working at all times.** `docker compose up --build` with **no `.env` and no keys** must serve our app on http://localhost:3000.
5. Everything in `CLAUDE.md` §2–§4 still applies: hackathon gates, architecture principles, privacy.
   - No real Aadhaar, account or phone numbers anywhere.
   - Never print or commit API keys. The real Sarvam and Gemini keys live only in the gitignored local `.env`.
   - Don't send real user audio or data to the Gemini free tier.
6. The user prefers a short answer with a recommendation, not a survey of options. For UI work they want to see it locally before anything is pushed, plus a localhost link.

If this Claude account runs on the **same Mac**, the project memory in `~/.claude/projects/-Users-raghavsharma-Desktop-Sclaer-X-Wispr/memory/` is still on disk and loads automatically. On a different machine, the rules above are the whole of it.

---

## 1. The hackathon (full detail: `docs/01_HACKATHON_CONTEXT.md`)

**Basics**
- **Event:** "Build for Bharat / India Runs on Voice", run by Scaler × Wispr Flow. Theme #1: public infrastructure and civic services.
- **Mission:** build voice-first tools for India, where "most software still assumes a keyboard and English".
- **Team RE:SET:** Kanishka Mangal (owner), Sarvagya Sharma, Raghav Sharma. Don't put their personal data in the repo.
- **Prizes:** ₹30 L across 15 teams.
  - Top three: 1st ₹7 L, 2nd ₹5 L, 3rd ₹3 L.
  - 4th–15th: ₹1.25 L each.
  - Extras: Flow Pro for every member, a pitch to investors and AI leaders, a Singapore trip, and a Wispr interview.

**Timeline**

| Date | Milestone |
|---|---|
| R1 (Nov) | Idea, Prompt and Impact rounds: all passed |
| 30 Nov 23:59 IST | Round 2 deadline. **Submitted**, tag `v1.0-round2` |
| 2 Dec | Round 2 results. **We were shortlisted** |
| **13 Dec 2026** | **Round 3 finale**, Scaler Bengaluru campus. Build and demo to Wispr leadership, AI founders and investors. **It continues the same idea.** |

Press coverage (unverified, so check the dashboard) says the finale is a 24-hour in-person build. It names Nexus Venture Partners and Together Fund as jury members.

**The organisers' four-step approach** (this is how judges think):
1. Is the problem real and frequent, and does voice make it better?
2. Is it designed voice-first?
3. Is there a working prototype?
4. **Was it tested with a few real users who finished the task unaided?**

**Still binding:**
- The repo `https://github.com/raghav-shell/Scaler_X_Wispr` is **public** and must stay public until Round 3 ends.
- `docker compose up` must still show our app on :3000 with no keys.

---

## 2. The idea and the product (full detail: `docs/02_PRODUCT_SPEC.md`, `docs/08_USER_FLOWS.md`)

**Who it's for.** Elderly pensioners, farmers and poor households.

**The problem.** Their welfare money stops: old-age, widow or disability pension, PM-KISAN, LPG subsidy, scholarships. The cause is invisible plumbing, for example:
- Aadhaar not seeded to the bank or the NPCI mapper;
- frozen KYC or a missing life certificate;
- failed fingerprint or face checks;
- a name mismatch, or being wrongly marked dead;
- state-side software failures.

The status, if any, is cryptic English. The fix sits at a *different* office, so people make repeated wasted trips. There are 3.09 crore NSAP pensioners (PIB, Nov 2025).

**What Haq Saathi does**
1. The person tells their story by voice in Hindi, Hinglish, Kannada or English.
2. The app asks **at most 3 short spoken questions**, and **deterministic, sourced rules** pick the likely cause.
3. It explains the cause aloud.
4. It prints a **bilingual Action Slip** (Hindi or Kannada + English) covering:
   - which office to go to;
   - the exact sentence to say at the counter;
   - which documents to carry;
   - an escalation letter if nothing happens.
5. For Aadhaar-seeding causes it also prints the bank's **seeding consent form**, pre-filled except the Aadhaar and account numbers, which the person writes by hand.

A helper (a relative, a CSC operator or a bank agent) can run it on someone's behalf.

**Tagline and positioning.**
- Tagline: *"Spoken in your language, printed in theirs."*
- Pitch line: "Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do."
- The product name lives **only** in `shared/brand.json`.

**Core principles**
- **"The AI listens; rules decide."** The LLM only extracts slots. The cause always comes from `backend/app/engine/` plus `backend/app/data/causes.yaml`.
- It works with zero keys: Chrome Web Speech, pre-rendered clips and a lexicon extractor.
- It confirms before deciding and reads numbers back.
- Every step can be done by voice **or** picture tiles.
- Privacy: sensitive numbers are redacted before any LLM call or log, and no audio is stored.
- Every cause shows its source and a `last_verified` date. Unverified rules say "please confirm at the counter".

**Golden flows** (`docs/08`)
- **G1:** the pension stopped, through to the slip.
- **G2:** the whole village is affected, so don't travel; escalate instead.
- **G3:** LPG subsidy, tap-only.
- **G5:** an Aadhaar-seeding cause, which also produces the consent form.

---

## 3. What is built (all on `main` = `wip/phase3-handoff` = `3140d7f`)

**Stack.** Python 3.11 / FastAPI / Pydantic v2 / WeasyPrint backend, plus a React 19 + TypeScript + Vite + Tailwind v4 PWA. Both ship in **one Docker service** on :3000.

### Backend
- **Engine** (`backend/app/engine/`, pure Python, no I/O):
  - a Hinglish, Devanagari and Kannada normaliser, and number words;
  - redaction of Aadhaar, account, mobile and OTP numbers, including spoken digits;
  - a lexicon extractor with a fuzzy fallback;
  - a rule-based decision with a full trace;
  - read-back of any fact below 0.8 confidence;
  - a status-text decoder;
  - at most 3 adaptive questions;
  - a state machine handling every control (repeat, back, restart);
  - a two-problem queue, plus out-of-scope, contradiction and helper mode;
  - a language-switch offer;
  - an LLM merge that never sets the cause and never sees digits.
- **Knowledge** (`backend/app/data/*.yaml`):
  - 17 sourced causes with hi/en/kn text, plus helplines, the consent form, outages and sources;
  - validator: `scripts/validate_data.py`; evidence: `docs/VERIFICATION_LOG.md`;
  - **8 of the 16 non-fallback causes are still unverified.**
- **API** (`backend/app/api/`):
  - endpoints: session, idempotent `/api/turn`, demo scripts, outcome, stats, providers, health, STT, TTS, practice clip, slip/form/escalation, and OCR (keyed only);
  - SQLite store; Sarvam and Gemini adapters with a circuit breaker.
- **Documents** (`backend/app/slip/`): the A5 slip, the A4 consent form and the escalation letter, as HTML, PDF and PNG. Devanagari and Kannada shaping is verified.
- **Voice clips:** 534 pre-rendered Sarvam clips (Hindi and Kannada, female voice) in `frontend/public/audio/`. Regenerate them with `scripts/render_prompts.py` (needs `SARVAM_API_KEY`) only if prompt text changes.

### Frontend (`frontend/src/`)
- **Flow:** server-driven screens per `docs/08`, a controls bar, the "Why this answer?" panel, a Demo Mode picker (G1, G2, G3, G5, plus G1-KN), saved slips with "Did it work?", a providers and stats screen, and the PWA.
- **Language:** a three-way choice (English, Hindi, Kannada). **The app opens in English** (DECISIONS #82).
- **Redesign (30 Nov, DECISIONS #82):**
  - Palette: paper `#F1ECEA`, ink `#1F2430`, violet `#6C4CF1`, with pastels lilac, peach, sand and ice.
  - A "dusk" gradient section that runs light → violet → black.
  - Tokens live in `@theme` in `index.css`. `brand` = ink and `accent` = violet.
  - The landing page is `screens/Consent.tsx`, with pieces in `components/landing/`:
    - `PixelHeadline`: pixel icons that morph into the name;
    - `CauseWheel`: 10 cause cards that fan out on an arc as you scroll;
    - `DuskSteps`;
    - `Manifesto`: a black horizontal-scroll section.
  - Flow screens use `hs-card`, `hs-glass` and a mic "orb".

### Tests and checks on the final Round 2 build (no `.env`, no keys)

| Check | Result |
|---|---|
| `cd backend && .venv/bin/python -m pytest -q -o addopts=""` | **1,070 passed**, CI green. pytest prints no summary line; use `--junitxml` to get the counts |
| `backend/.venv/bin/python scripts/run_scenarios.py` | 79/79 scenarios, cause accuracy 77/77, golden 21/21 |
| `backend/.venv/bin/python scripts/validate_data.py` | 0 errors, 3 known warnings |
| `scripts/gen_api_types.sh --check` | in sync |
| `cd frontend && npx tsc --noEmit && npm run build` | pass |
| Playwright e2e against the keyless container | **34/34** (specs 01–11) |
| `scripts/preflight.sh` (fresh clone) | PASS |

### Submission material (`docs/submission/`, `docs/readme/`)

**Committed**
- `README.md` (root): a banner, a demo GIF, the screen strip, a mermaid flow diagram, a sample conversation, a repository map and an honesty callout. Images are in `docs/readme/`.
- `HaqSaathi_Round2_Deck.pdf` (20 pages, built from `deck/deck.html`): 14 main slides, one idea each, plus Appendix A–E.
- `deck_text.md`, `video_script.md`, `judge_qa.md`, `form_answers.md`, `testing_results.md`, `feature_audit.md`, `scenario_results.md`, `sources_addendum.md`.

**Not committed, on purpose**
- `demo_video_prompt.md`: a prompt for producing the demo video.
- `youtube/`: `thumbnail.png` and `thumb.html`. The user said not to push these.

**Testing status.** `testing_results.md` honestly says *"Not yet tested with real users"*. That is the biggest gap to close for Round 3.

**Tags**
- `v0.1-phase0`, `v0.9-phase1`;
- `v1.0-round2`, which points at `4e79232`. Moving it to the latest commit was blocked for the AI. If the user wants it moved, they run `git tag -f -a v1.0-round2 -m "Round 2 submission" && git push -f origin v1.0-round2` themselves.

---

## 4. Set up on a new account or machine

```bash
git clone https://github.com/raghav-shell/Scaler_X_Wispr.git && cd Scaler_X_Wispr
git checkout wip/phase3-handoff
scripts/dev_setup.sh     # venv + backend deps, frontend + e2e npm ci, Playwright Chromium, checks
```

**Requirements.** Python 3.11 (`uv` recommended), Node 20+, and Docker Desktop running. No keys are needed to build, test or run.

**Optional keys** go in `.env` (gitignored; the variables are listed in `.env.example`):
- `SARVAM_API_KEY`: STT, TTS, LLM and clip rendering.
- `GEMINI_API_KEY` / `GEMINI_MODEL`: LLM fallback and OCR. The default model is `gemini-3.5-flash-lite`.

On the same Mac, the existing `.env` is already there.

**Agents.**
- **Claude Code:** the 11 project subagents in `.claude/agents/` load automatically (check with `/agents`): dialogue-engineer, documents-engineer, fetcher, gatekeeper, interface-engineer, knowledge-curator, open-source-scout, pitch-writer, platform-engineer, qa-evaluator, voice-engineer.
- **Codex:** read `AGENTS.md`.

**Gotchas learned the hard way**
- **Keyless runs.** To get a truly keyless container when a local `.env` exists, use `docker compose --env-file /dev/null up --build`. Plain `docker compose up` picks up the keys, and the e2e tests that expect a keyless build then fail.
- **e2e voice stub.** The stubs install only a hi-IN voice, so English sessions are silent in tests. Since the app opens in English, Hindi tests call `chooseHindi(page)` from `e2e/support/flow.ts`.
- **Old build showing.** The PWA service worker caches old builds. When checking a new build in a browser, unregister the service worker and clear caches.
- **Vite dev proxy.** It points at :8000. For UI checks, rebuilding Docker and viewing :3000 was simpler.
- **Deck rendering.** The deck is HTML with `@page` 1280×720, rendered with Playwright `page.pdf` and checked with `pdftoppm`. Don't use blurred `box-shadow`: PDF viewers drew them as grey blocks. Use hairline borders instead.

---

## 5. Gate before merging anything to `main` (run every time)

```bash
cd backend && .venv/bin/python -m pytest -q -o addopts="" && cd ..
backend/.venv/bin/python scripts/validate_data.py
backend/.venv/bin/python scripts/run_scenarios.py
scripts/gen_api_types.sh --check
(cd frontend && npx tsc --noEmit && npm run build)
docker compose --env-file /dev/null up -d --build && (cd e2e && npx playwright test); docker compose down
scripts/preflight.sh --worktree      # before commit;  scripts/preflight.sh  (clone mode) after commit
```

- Claude also runs the `gatekeeper` subagent and merges only on a full PASS.
- Then push `main` and `wip/phase3-handoff`, with no AI attribution in any message.

---

## 6. How the previous session worked (repeat this)

- **Roles.** The main session is the tech lead. It owns `backend/app/contracts.py`, `shared/brand.json`, `docs/DECISIONS.md` and `docs/PHASE1_INTERFACES.md`, and delegates other work by file ownership (`docs/09` §1).
- **Contracts.** Contract changes are **additive only** and are logged in DECISIONS. After a change, run `scripts/gen_api_types.sh` then `npx tsc --noEmit`.
- **Decisions.** Log every non-obvious choice as the next DECISIONS entry. The next number is **#83**.
- **Shared files.** Never let two agents edit the same file at once. `requirements.txt` and `package.json` are changed by one agent at a time.
- **Usage.** Many parallel agents use up a usage window fast. When an agent is cut off, resume it with a message rather than starting over.
- **UI checks.** For UI work, verify at 360×800 with headless Playwright screenshots. Check there is no horizontal scroll and that `prefers-reduced-motion` is respected.

---

## 7. Known gaps (be honest about these in any pitch)

- **No real-user testing yet.** This is step 4 of the organisers' approach, and the biggest weakness.
- **8 causes are unverified**, and all Kannada text is machine-written (`labels.yaml` has `kn_reviewed: false`; the checklist is in `docs/VERIFICATION_LOG.md`).
- **Manual real-device checks M1–M10 have not been run** (`e2e/MANUAL_CHECKS.md`): Chrome on a low-end Android, iOS Safari, and a denied microphone.
- **Not built:**
  - F20, the helper case list;
  - F21, the offline Vosk profile;
  - the R3 phone channel (F22, F23, F27).
- **No live public link.** `render.yaml` exists but was not confirmed deployed.
- The LLM and OCR paths are tested with fakes only, not against live keys.

---

## 8. What to do next: Round 3 plan (finale 13 Dec 2026)

This is the plan recommended to the team on 6 Dec. Confirm the finale format on the dashboard first, because a 24-hour on-site build changes what to pre-build. The team decides the order.

1. **Real-user tests (6–9 Dec), done by humans with the AI helping.**
   - Testers: 5–10 pensioners, farmers, a CSC operator or a bank correspondent.
   - Follow the protocol in `docs/06` §4 and film with consent. Use `?tester=T1…` and restart the container first so the stats are clean.
   - Fill `docs/submission/testing_results.md` with real numbers and quotes.
2. **Verify causes (6–10 Dec).** Follow `docs/04` §4 and `docs/VERIFICATION_LOG.md`:
   - call the LPG grievance line 1800-2333-555;
   - dial `*99*99*1#`;
   - have a bank or BC person read every `ask_en` line and check the printed consent form.
   Then flip `verified` and `last_verified` in `causes.yaml`, and get a fluent Kannada review.
3. **Phone channel (8–12 Dec), the strongest live demo.** Build F22 (call), F23 (WhatsApp/SMS follow-up) and F27 (the 7-day follow-up call) following `docs/07`. Read its §12 open questions first, then:
   - §5: a channel adapter, so the engine is unchanged;
   - §8: demo levels. Level 1 is a "Call mode" in the web app with 8 kHz audio and DTMF tiles (`TurnRequest.kind="dtmf"` already exists). Levels 2 and 3 are a WhatsApp test number and a Twilio trial, if the team has those accounts;
   - §10: build order; §11: acceptance criteria.
   All new env vars are optional, and the app must still start with no keys.
4. **Live link (around 9 Dec).** Deploy a public URL (`render.yaml` exists) showing the same commit as `main`.
5. **Remaining P2 features:**
   - F20: a helper case list in IndexedDB, with outcome follow-up;
   - F21: an `offline` compose profile with Vosk small-hi, fetched by a script and never in the default build (DECISIONS #39, #41).
6. **Finale pitch (11–12 Dec).**
   - A 3–5 minute live demo plus a recorded backup video (`docs/submission/demo_video_prompt.md` has the production pipeline).
   - Rewrite the deck around real users and the phone call.
   - Prepare business answers: who pays (CSCs, banks, state social-welfare departments, NGOs: a B2B2G model), how it grows, data and DPDP compliance, and the pilot KPI "trips to resolution, % restored within 60 days".

Things only humans can do: user tests, phone calls to helplines and bank visits, the fluent Kannada review, real-device checks, and deployment accounts and keys (Twilio, WhatsApp, the hosting platform).
