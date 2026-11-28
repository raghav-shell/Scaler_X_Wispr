# 05 — Build Plan (Sun 29 Nov → Mon 30 Nov 23:59 IST)

**Rule #1:** after every phase, `main` must be submittable: Docker starts with no keys, and the main screen plus Demo G1 work.
**Suggested order:** P0 → P1 → P2 → R3 features. This is a recommendation for staying submittable, not a restriction; build whatever the team chooses when there is time.
**Target submit time: Monday 20:00 IST** (4h buffer for failed auto-checks).
**How we build:** one Claude Code main session as tech lead + 11 subagents with file ownership (`docs/09_CLAUDE_CODE_AGENTS.md`). Contracts are frozen first; then agents work in parallel; the gatekeeper approves every merge. If you start later than a row says, shift every row by the same amount and protect the **P0 COMPLETE** gate.

## Roles (assign names; skills TBD)
- **A: Frontend & voice:** PWA screens, Web Speech in/out, tiles, slip preview, Demo Mode player.
- **B: Backend & engine:** FastAPI, engine, `causes.yaml`, lexicon, slip PDF, Docker, providers.
- **C: Truth, testing & story:** verify the taxonomy against sources; recruit and run user tests; e-Mitra hands-on test; deck text; video script and recording; README.

| Human role | Drives these subagents (docs/09) |
|---|---|
| A | interface-engineer, voice-engineer |
| B | platform-engineer, dialogue-engineer, documents-engineer (+ main-session contracts) |
| C | knowledge-curator, qa-evaluator, pitch-writer, fetcher/open-source-scout requests |
| Whoever merges | gatekeeper before every merge to `main` |

## Timeline

| When (IST) | A (frontend/voice) | B (backend/engine) | C (truth/test/story) | Gate at end |
|---|---|---|---|---|
| **Sun 02:30–04:00 (Phase 0)** | Prompt A (create agents); scout + fetcher in background (fonts, icons, Sarvam docs) | `contracts.py` + `brand.json` frozen; platform-engineer: scaffold, Docker, health/providers, type generation | Run the taxonomy verification checklist (doc 04 §4) for P0 causes; set up the user-testing plan | gatekeeper: `docker compose up` shows the Home screen with no `.env` ✅ |
| Sun 04:00–09:00 | **Sleep** | **Sleep** | **Sleep** | — |
| **Sun 09:00–13:00** | WebSpeechIn + VoiceOut (speechSynthesis); Consent → Talk → Confirm → Question(tiles) screens wired to `/api/turn` | `redact.py`, `extract_rules.py` + lexicon, `decide.py`, `questions.py`, `state_machine.py`; `causes.yaml` P0 set; pytest ≥40 cases | Kisan e-Mitra hands-on test (screenshots); book 5–8 testers (campus staff with LPG/pension cases; 1 bank/BC/CSC person); write consent script | G1 works end to end in Chrome (typed fallback OK) |
| **Sun 13:00–18:00** | Explanation + Slip screens; slip preview; print/download; Demo Mode player; low-confidence re-ask → tiles | Slip HTML/PDF (WeasyPrint, Noto Devanagari) + QR + ref ID; `scenarios.yaml` (≥30) + `run_scenarios.py`; demo_scripts.yaml (G1–G5) | Record Hindi prompt audio OR run `render_prompts.py` with Sarvam credit; write deck text v1 (doc 06) | **P0 COMPLETE**: G1–G5 pass in Demo + live Chrome; PDF downloads; Docker clean ✅ **(submittable)** |
| **Sun 18:00–22:00** | Test on a real low-end Android Chrome; fix voice issues; StatusChip/Providers screen | Sarvam STT/TTS/LLM adapters (if key); graceful fallback; CI workflow | **User testing round 1** (LPG + pension case cards; 5+ people; 1 expert rating slips); log results | Real-user numbers captured |
| Sun 22:00–Mon 06:00 | **Sleep** (fix critical bugs from testing first, max 1h) | **Sleep** | **Sleep** | — |
| **Mon 06:00–12:00** | P1: helper mode UI; saved slips (IndexedDB) + Web Share; error-handling polish (silence timers, barge-in, noise hint); "Practice what to say" button (F25) | P1: status-text decoder; escalation draft; PM-KISAN causes; LLM extractor merge; consent form (F24); outages.yaml (F26) | Deck v2 with test results; video script final; README draft | P1 done or explicitly cut |
| **Mon 12:00–16:00** | UI polish (360px), accessibility pass, final copy | P2 if time: scholarship cause / OCR / Vosk profile. Else hardening | **Record the 3-min video** (real user clip if consented); export the deck PDF (<10 MB, text-heavy) | Video uploaded (unlisted) ✅ Deck PDF ✅ |
| **Mon 16:00–19:00** | — | Fresh-clone test on another laptop; tag `v1.0`; optional live deploy (Render/Railway/VM) | Fill in the submission form draft; friend runs a clone test | All links work ✅ |
| **Mon 19:00–20:00** | | | **SUBMIT** | Auto-check passes ✅ |

## Definition of Done (Round 2)
- [ ] Fresh clone → `docker compose up --build` → `http://localhost:3000` shows Home **without `.env`**
- [ ] Providers screen shows "SARVAM_API_KEY not set — using browser speech" when there are no keys
- [ ] Golden flows G1–G5 reach the correct cause in ≤6 user turns in Demo Mode **and** live (Chrome, hi-IN)
- [ ] `pytest` green; scenario accuracy printed (≥90% overall, 100% golden)
- [ ] Slip PDF renders Devanagari correctly (check conjuncts like "प्रमाण", "क्ष", "त्र") and includes source + last-verified
- [ ] Sensitive-number interruption works (say a 12-digit number)
- [ ] No keys or personal data in git history (`git log -p | grep -i "key\|aadhaar"` sanity check)
- [ ] README complete (doc 06 §1); `.env.example` present
- [ ] Repo public; video ≤3:00, unlisted/public; deck PDF ≤10 MB and ≤30 pages; optional live link works
- [ ] Real-user test results recorded (n, completion, time, expert agreement)
- [ ] Every golden flow also passes **tap-only** (no mic) and with the mic denied
- [ ] `scripts/validate_data.py`, `scripts/gen_api_types.sh --check`, e2e smoke and `scripts/preflight.sh` all green
- [ ] Final gatekeeper review: all PASS

## Prompts to give Claude Code
Use **Prompt A** (create the subagents) and then the phase prompts **P0-setup → P1-core → P2-complete → P3-features → P4-submit** in `docs/09_CLAUDE_CODE_AGENTS.md` §2 and §6. They replace the single-session prompts from the earlier version of this file. Between phases, read each agent's report, route its requests, and merge only on a gatekeeper PASS.

## Risk register
| Risk | Mitigation |
|---|---|
| Web Speech flaky on Android / Hindi voice missing | Pre-rendered MP3 prompts; tiles always available; test on a real phone Sunday evening |
| WeasyPrint system deps bloat/fail in Docker | Pin versions; build the image early (Sun 01:00 gate); fallback: browser `window.print()` of the slip HTML |
| Taxonomy errors → wrong advice | Sources + verified flags + "confirm at counter"; expert review Sunday evening |
| Can't find real testers | LPG case cards with campus staff; family elders by video call; any bank/BC/CSC person by phone |
| Scope creep ("full product") | Keep `main` always submittable; merge features one at a time behind working tests |
| Sarvam outage/credit exhausted | Everything works keyless; Sarvam is enhancement only |
| Subagents overwrite each other's files | Ownership table (docs/09 §1); main session sequences shared files (`requirements.txt`, `package.json`); optional `isolation: worktree` |
| Contract churn breaks frontend/backend | `contracts.py` frozen in Phase 0; generated TS types; CI drift check |
| A library breaks the no-keys gate (gated model, runtime download) | open-source-scout checks gating/licence/platform first; gatekeeper checks before merge |
| Docker Compose version on the evaluator's machine | Use the `environment: ${VAR:-}` form, not `env_file required:false` |
