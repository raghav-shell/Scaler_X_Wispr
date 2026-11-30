# Feature gap audit (Phase 3)

Audited by qa-evaluator on 30 Nov 2026 against **HEAD 7bca922 (tag v0.9-phase1)**. The app ran in a container built from that commit (`docker compose up -d --build`, no `.env`), and the flows were walked with Playwright at 360×800 (Pixel 5 profile, stubbed speech recogniser and fast audio; see `e2e/support/stubs.ts`). Items that a headless browser cannot check (barge-in, real noise, live Hindi voice) were checked in the code; the Evidence column gives the file and line.

During the audit other agents were editing the working tree (Kannada F19, slip, voice and README changes). Those uncommitted edits are **not** what was audited, except where a row says so.

**Status:** DONE means proven by a named test, or by code evidence where the row says "code". PARTIAL means part is built; the Gap column says exactly what is missing. MISSING means not built. IN PROGRESS means another agent is building it now. "Manual check Mx" refers to `e2e/MANUAL_CHECKS.md`. **None of M1–M10 has a recorded run yet.**

**Test runs during the audit:**
- At HEAD (container from 7bca922):
  - `pytest`: 823 passed.
  - e2e first full run: 18/19. `02_demo_g1` failed once on a cold container and passed on its own rerun.
  - e2e with the new `09` spec: 28/29, failing on a selector bug in the new test, since fixed.
  - There was no clean full run at HEAD with the final test files.
- Working tree (Kannada edits in flight; container rebuilt from it):
  - `pytest`: 990 passed.
  - `run_scenarios.py`: 76/76 scenarios, cause accuracy 74/74, golden 21/21.
  - e2e full run: 31/31 (`01`–`10`). The strengthened `09` tests then passed 4/4.

**In-flight edits vs the gaps below:** `git diff HEAD` was checked on the files each gap cites. Only the F2 providers label is already fixed in the working tree. The demo picker gets one more card (`G1-KN`). No other gap is touched by the in-flight edits.

## Update — 30 Nov 2026, evening (commit `c61421c`)

The HANDOFF.md §5 work (W1–W13) has landed on `main`. The rows in §1–§3 below have been updated to match; §4 is kept as the original gap list for the record (items 2, 3, 4, 6, 7, 8, 12 and 13 are now closed).

Checks on `c61421c` (no `.env`, no keys):
- `pytest`: **1,056 passed**, 0 failed (also green in GitHub Actions CI).
- `run_scenarios.py`: 79/79 scenarios, cause accuracy 77/77, golden 21/21.
- `validate_data.py`: 0 errors, 3 known warnings. `gen_api_types.sh --check`: in sync. `tsc` + `npm run build`: pass.
- Playwright e2e against the keyless Docker container: **34/34** (specs 01–11).
- `scripts/preflight.sh` from a fresh clone: **PASS**.

Still open: pre-rendered voice clips (F2, needs a Sarvam key), F20 helper case list, F21 offline profile, R3 items, manual checks M1–M10, real-user tests, fluent Kannada review.

## 1. Feature table (docs/02 §5)

| Feature | Priority | Status | Evidence | Gap | Owner agent |
|---|---|---|---|---|---|
| F1 Voice in Hindi + Hinglish (Web Speech `hi-IN`; Sarvam Saaras when keyed) | P0 | DONE | `voice/WebSpeechIn.ts`, `voice/RecorderIn.ts`, `providers/stt_sarvam.py`; `test_voice_api.py`; e2e `08_checklist` (stubbed recogniser); golden `G*_voice` scenarios | No recorded live-mic run in Chrome (M1) | voice-engineer |
| F2 Spoken prompts (pre-rendered MP3 → Sarvam Bulbul → speechSynthesis) | P0 | PARTIAL | `voice/VoiceOut.ts` fallback chain; `engine/audio.py` clip plumbing; `/api/providers` now reports `tts: "browser"` plus the note "No pre-rendered clips — run scripts/render_prompts.py with SARVAM_API_KEY" (checked 30 Nov in the keyless container) | **No pre-rendered clips yet** (`GET /audio/manifest.json` → 404). Keyless speech depends on a Hindi `speechSynthesis` voice, otherwise text only. Needs one run of `scripts/render_prompts.py` with a Sarvam key (≈₹21–30) | team (Sarvam key) + voice-engineer |
| F3a Slot extraction: lexicon extractor | P0 | DONE | `engine/extract_rules.py`; `tests/engine/test_extract_rules.py`; 72/72 scenarios | — | dialogue-engineer |
| F3b Slot extraction: LLM (Sarvam-105b / Gemini) | P1 | DONE (code) | `engine/extract_llm.py`, `providers/llm_*.py`; `test_extract_llm.py`, `test_api_llm.py` (fakes) | Not run against a live key | dialogue-engineer / platform-engineer |
| F4 Confirm-back + ≤3 adaptive questions with picture answers | P0 | DONE | `engine/questions.py`; `CF_*`, `LC_readback`, `RB_*` scenarios; golden flows ≤6 turns (`scenario_results.md`: average 3.4 turns to decide) | — | dialogue-engineer |
| F5 Deterministic cause engine (pension, LPG, bank/Aadhaar, state-side, unknown) | P0 | DONE | `engine/decide.py`, `data/causes.yaml` (17 causes); `COV_*` covers every cause; `test_purity.py` | — | dialogue-engineer / knowledge-curator |
| F6 Spoken explanation + Explanation screen | P0 | DONE | `screens/Explanation.tsx`, `ExplanationCard.tsx`; e2e `07_screenshots` (06_explanation), `09` G5 | — | interface-engineer |
| F7 Bilingual slip: HTML + PDF + PNG, ref + QR, print | P0 | DONE | `slip/render.py`, `api/slip.py` (html/pdf/png); `tests/slip/*`; e2e `02_demo_g1` (PDF `%PDF-`) | — | documents-engineer |
| F8 Demo Mode + "Simulate mishearing" | P0 | DONE (code + e2e) | Picker shows G1, G2, G3, G5 (+ G1-KN only in the Kannada UI): `screens/DemoPicker.tsx` `PICKER`/`pickerScripts`; 1.5× speech and pauses: `voice/practice.ts` `demoRate`, `VoiceController.ts`; e2e `02_demo_g1`, `09` (mishearing), stable on a cold container in the 30 Nov runs (34/34 and preflight) | G1 with real (unstubbed) speech not yet timed against the ~60 s target | interface-engineer |
| F9 Privacy guard: redaction, spoken interrupt, consent line | P0 | DONE | `engine/redact.py`; `SN_*` scenarios; `test_redact.py`; `test_slip_privacy.py`; e2e `08` (12-digit number never shown); **container logs checked on 30 Nov** after the full e2e run: no 6+ digit run (timestamps/ids excluded), one `sensitive: true` event logged | M5 on a real phone (PDF + consent form by eye) not run | dialogue-engineer |
| F10 Provider status panel | P0 | DONE | `screens/Providers.tsx`, `StatusChip.tsx`; new e2e `09` "Providers screen" (shows "SARVAM_API_KEY not set") | See F2: `tts: prerendered` is wrong with no clips | platform-engineer |
| F11 PM-KISAN causes + Kisan e-Mitra / 155261 pointer | P1 | DONE | `PMK_EKYC_PENDING`, `PMK_LAND_SEEDING_PENDING`; `G6_*`, `COV_pmk_land`; `helplines.yaml` `pmkisan_helpline` | — | knowledge-curator |
| F12 Helper mode | P1 | DONE (code + e2e) | `helper.*` prompts (third person), typing, status offered after confirm, Why open by default, slip footer; e2e `09` helper test, `11_spoken_controls` (helper status-text). English UI keeps speech in the session language: `App.tsx` (`hub.setLang(conv.lang)`; UI language held separately in helper mode) | No e2e asserts the spoken language when the helper UI is English. Helper "<2 min per case" not measured | interface-engineer |
| F13 Status-text decoder | P1 | DONE | `ST_inoperative`, `ST_npci_not_seeded`, `RB_status_fuzzy_70_85`, `G6_voice`; new e2e `09` (typed "e-KYC Status: No") | — | dialogue-engineer |
| F14 Escalation draft | P1 | DONE | `slip/templates/escalation.txt.j2`, slip page 2, `GET /api/case/{id}/escalation.txt`; copy + download in `Slip.tsx`; new e2e `09` (state-side escalation.txt 200) | The download button has no `data-action` hook (not testable by selector) | documents-engineer / interface-engineer |
| F15 Saved slips (IndexedDB) + Web Share | P1 | DONE | `storage/savedSlips.ts`, `Slip.tsx` `doShare` / `doSave`; new e2e `09` (save → Saved list → open) | Web Share not testable headless. (A full-page screenshot showed the saved-slip iframe empty, but e2e `09` reads its body text, >200 chars, so this is a screenshot artefact, not a bug) | interface-engineer |
| F16a Error handling: low-confidence re-ask → tiles | P0 | DONE | `LC_retry_then_tiles`; new e2e `09` (`retry_1` then `retry_tiles`) | — | dialogue-engineer |
| F16b Silence timers, noise hint, barge-in, off-topic | P1 | DONE | Silence: `voice/config.ts`, `useVoiceDriver.ts`; e2e `09` silence. Noise hint: `useVoiceDriver.ts` (`onNoise` → `hint: "noise"`); real level meter on the recorder path, "sound but no words for 3 s" on Web Speech (accepted, DECISIONS #71). Barge-in: `VoiceController.ts`. Off-topic: `OT_*` | Barge-in and noise need a real-device check (manual M-list) | voice-engineer |
| F16c Language-switch offer (two answers in another language) | P2 | DONE | `engine/lang_detect.py`, `engine/state_machine.py`; `tests/engine/test_lang_offer.py`; scenario (English session, two Hindi answers → offer, decline); DECISIONS #72 | — | dialogue-engineer |
| F17 Scholarship cause | P2 | DONE | `SCH_LINKED_NOT_SEEDED`; `COV_scholarship`; `scheme.scholarship` tile | — | knowledge-curator |
| F18 Photo → OCR → trigger | P2 | DONE (keyed) | `api/ocr.py`, `providers/ocr_base.py`, `providers/ocr_gemini.py` (redacted text, 8 s timeout + breaker, image never stored, ≤2 MB); `tests/test_api_ocr.py`; "Photo of SMS/passbook" button in `screens/StatusText.tsx` shown only when `/api/providers.ocr != "off"`; keyless container reports `ocr: "off"` | Not run against a live Gemini key. No Sarvam vision endpoint is documented (DECISIONS #72) | platform-engineer / interface-engineer |
| F19 One regional language (Kannada) | P2 | DONE (awaiting fluent review) | `i18n/kn.json`, `LangChoice.tsx`, Kannada fonts, `kn` in causes/helplines/labels/prompts, `test_slip_kannada.py`; e2e `10_kannada` (2 tests) and the Kannada case in `11_spoken_controls`; scenarios `KN_*` | All Kannada text is machine-written; a fluent reviewer must sign off (`labels.yaml` `kn_reviewed: false`, checklist in `docs/VERIFICATION_LOG.md`) | team (fluent reviewer) |
| F20 Helper case list + "Did it work?" outcome | P2 | PARTIAL | `screens/Saved.tsx`, `storage/savedSlips.ts`, `POST /api/outcome`; "Nahi" shows the escalation letter **and** the next likely cause's checks (`alternatives` saved with the slip); "Abhi gaye nahi" also speaks the documents; e2e `09` (Nahi → escalation letter, stats count) | No separate helper case list beyond saved slips on this device (HANDOFF §6 backlog) | interface-engineer |
| F21 Offline profile (Vosk + service-worker caching) | P2 | PARTIAL | `vite.config.ts` VitePWA precaches the shell + fonts, audio CacheFirst | No `offline` compose profile, no Vosk; `/api/turn` needs the server. (Piper is rejected for licence reasons, DECISIONS #41) | platform-engineer / voice-engineer |
| F24 Pre-filled Aadhaar seeding consent form | P1 | DONE | `consent_form.html.j2`, `forms.yaml`; `test_slip_api.py` (bank-name prefill), slip privacy tests; new e2e `09` G5 (bank-form button → `consent_form` request → `%PDF-`; "form ready" on Explanation) | — | documents-engineer |
| F25 "Practice what to say" | P0 | DONE (code + e2e) | `components/PracticeButton.tsx`, `voice/practice.ts` (speechSynthesis rate 0.8, normal clips at 0.85×, phrase by phrase with 1.2 s pauses, clerk English at normal rate); `GET /api/case/{id}/practice.mp3` (slow clip → Sarvam slow TTS → 404 for the browser fallback), `test_voice_api.py`; e2e `09` | No slow practice clips pre-rendered yet (see F2) | voice-engineer |
| F26 Known state outages | P1 | DONE | `outages.yaml`; `G7_voice` / `G7_mishear` (injected active outage), `G7_resolved`, `OUTAGE_stale` | Live Odisha entry is `resolved` (DECISIONS #48); re-check before the demo | knowledge-curator |
| F28 "Why this answer?" panel | P1 | DONE | `components/WhyPanel.tsx`; e2e `02` (open after demo), `09` (helper default open) | — | interface-engineer |
| F29 Anonymous stats page | P1 | DONE | `store/stats.py`, `/api/stats` incl. `scenario_results` (from `backend/app/data/scenario_results.json`, written by `run_scenarios.py`); Providers screen shows passed/total, cause and golden accuracy and run date (`screens/Providers.tsx`); e2e `09` | No real user data yet | — |
| F30 Tap-only path | P0 | DONE | `G1_tap`…`G7_tap`; e2e `03_tap_only_g3`, `04_mic_denied` | — | dialogue-engineer / interface-engineer |
| F31 Global controls + spoken commands | P0 | DONE | `CTRL_*` scenarios; e2e `08` (bar, browser back, spoken "dobara") | Spoken controls on the status-text step are not automated (M4 manual) | dialogue-engineer / interface-engineer |
| F32 "Another problem?" + "Did it work?" | P1 | DONE | `TP_then_second_problem`; new e2e `09` (two-problem → `another.yes` resumes the queued problem; Saved → outcome) | — | dialogue-engineer / interface-engineer |
| F22 Phone-call resolution | R3 | MISSING | Hooks only: `Channel = "phone"`, `TurnRequest.kind = "dtmf"` in contracts | Not built (docs/07) | platform-engineer + voice-engineer |
| F23 Post-call WhatsApp/SMS follow-up | R3 | MISSING | — | Not built | platform-engineer + documents-engineer |
| F27 7-day follow-up call | R3 | MISSING | `/api/outcome` already logs outcomes by ref | Not built | platform-engineer |
| R3 (IVR more languages, CSC dashboard, more schemes…) | R3 | MISSING | — | Not built | — |

## 2. User flows (docs/08 §4–§8, §11)

Flow items take the priority of their feature.

| Item | Priority | Status | Evidence | Gap | Owner agent |
|---|---|---|---|---|---|
| S0 Load + capability check + resume | P0 | DONE | `voice/capabilities.ts`; e2e `06_refresh_resume` | — | voice / interface |
| S1 Consent, audio unlock, mic pre-explanation, mic denied | P0 | DONE | `Consent.tsx`, `mic_explain` in `useVoiceDriver.ts`; e2e `04_mic_denied`, `07` (consent no → done) | — | interface-engineer |
| S2 Tell: mic + tiles, ask scheme, out of scope, two problems, state/bank captured | P0 | DONE | `STORY_TILES` incl. scholarship/other; `OOS_*`, `TP_*`; e2e `07` (choose scheme, info), `09` (two problems); `extract_rules.py` state + bank | — | dialogue-engineer |
| S3 Confirm + "Kya galat hai?" (max 2 loops) | P0 | DONE | `MAX_CONFIRM_LOOPS = 2`; `CF_*`; e2e `07` choose screen | — | dialogue-engineer |
| S4 Questions ≤3, progress, Pata nahi, back | P0 | DONE | `CTRL_back_each_question`; golden flows | — | dialogue-engineer |
| S4b Status text | P1 | DONE | e2e `09` helper; `ST_*` | — | dialogue-engineer |
| S5 Thinking filler >0.8 s | P0 | DONE | e2e `08` thinking line | — | interface-engineer |
| S6 Explanation order, cards, practice, form line, source, Why | P0 | DONE (practice partial, see F25) | e2e `09` G5 | See F25 | interface-engineer |
| S7 Slip, buttons confirmed aloud, form, escalation, another problem | P0 | DONE | `Slip.tsx` `confirmAloud`; e2e `02`, `09` | — | interface-engineer |
| S8 Done | P0 | DONE | e2e `07` (09_done) | — | interface-engineer |
| S9 Returning: Did it work? | P1 | PARTIAL | e2e `09` saved slip; Nahi → escalation + next cause's checks | No separate helper case list (see F20) | interface-engineer |
| Branch: state-side | P0 | DONE | `G2_*`; e2e `09` | — | dialogue-engineer |
| Branch: known outage | P1 | DONE | `G7_*` | — | dialogue-engineer |
| Branch: marked dead / migrated | P0 | DONE | `COV_marked_dead` | — | dialogue-engineer |
| Branch: low confidence (top 2–3 checks) | P0 | DONE | `LC_unresolved_low_confidence_slip` | — | dialogue-engineer |
| Branch: unknown | P0 | DONE | `COV_unknown_*` | — | dialogue-engineer |
| Branch: sensitive number | P0 | DONE | `SN_*`; e2e `08` | — | dialogue-engineer |
| Branch: off-topic | P1 | DONE | `OT_*` | — | dialogue-engineer |
| Branch: contradiction | P1 | DONE | `CT_never_then_used_to_come`; e2e `09` contradiction | — | dialogue-engineer |
| Branch: scheme change mid-flow | P1 | DONE | `TP_scheme_change_midflow` | — | dialogue-engineer |
| Failure: no speech recognition | P0 | DONE | e2e `03` (recogniser absent → tiles-only, `hint_no_speech`) | — | voice-engineer |
| Failure: mic denied | P0 | DONE | e2e `04` | — | voice-engineer |
| Failure: silence 8 s | P1 | DONE | e2e `09` silence | — | voice-engineer |
| Failure: noise | P1 | DONE | `useVoiceDriver.ts` noise hint; Web Speech approximation accepted (DECISIONS #71) | Real-device check | voice-engineer |
| Failure: no Hindi TTS voice | P0 | PARTIAL | Text-only fallback exists; providers label now honest (`tts: browser` + note) | No pre-rendered clips (F2) | team + voice-engineer |
| Failure: provider error / slow (breaker) | P0 | DONE (code + unit) | `providers/base.py` circuit breaker; `test_voice_api.py` | — | platform-engineer |
| Failure: network lost | P0 | DONE | e2e `05_network_drop` | — | interface-engineer |
| Failure: server restarted | P0 | DONE (code) | `useConversation.ts` `session_not_found` → new session + replay | No automated test; M7 not run | interface-engineer |
| Failure: refresh / back | P0 | DONE | e2e `06`, `08` browser back | — | interface-engineer |
| Failure: PDF render fails → print | P0 | DONE (code) | `Slip.tsx` `doPdf` catch → `doPrint` | No automated test | interface-engineer |
| §7 Helper: third-person prompts | P1 | DONE | `helper.*` prompts | — | dialogue-engineer |
| §7 Helper: English UI, Hindi speech | P1 | DONE (code) | `App.tsx` keeps speech in the session language when the helper UI is English (DECISIONS #71) | No automated check of the spoken language | interface-engineer |
| §7 Helper: typing | P1 | DONE | e2e `09` | — | interface-engineer |
| §7 Helper: status text after confirm | P1 | DONE | e2e `09`, `HM_typed_story` | — | dialogue-engineer |
| §7 Helper: Why default + footer | P1 | DONE | e2e `09` | — | interface / documents |
| §7 Helper: case in under 2 minutes | P1 | PARTIAL | e2e helper walk runs in seconds with stubs | Not measured with a trained helper | team (user tests) |
| §8 Judge: 60-second demo button | P0 | DONE | e2e `02` | — | interface-engineer |
| §8 Judge: 4 cards, 1.5×, captions, mishearing | P0 | DONE (code + e2e) | `DemoPicker.tsx` `PICKER` (G1, G2, G3, G5; + G1-KN in Kannada UI); demo rate 1.5× (`voice/practice.ts`); e2e `02`, `09` | Real-speech timing to be measured once | interface-engineer |
| §8 Judge: ends on slip, Why open, Try it live | P0 | DONE | e2e `02`, `09` | — | interface-engineer |
| §8 Judge: Providers + stats + scenario accuracy | P1 | DONE | `screens/Providers.tsx` + `/api/stats` `scenario_results`; e2e `09` | — | interface-engineer |
| §11.1 G1–G7 by voice and tiles ≤6 turns | P0 | DONE (automated) | 21 golden scenarios; e2e `03`, `04` | Live voice run M1 not recorded | qa-evaluator |
| §11.2 Mic denied completes with tiles | P0 | DONE | e2e `04` | — | — |
| §11.3 Confirm "Nahi" → only the wrong slot | P0 | DONE | `CF_*` | — | — |
| §11.4 Peeche / restart / repeat | P0 | DONE | `CTRL_*`; e2e `08` | — | — |
| §11.5 Spoken controls in every listening state | P0 | DONE | `CTRL_*_spoken` scenarios; e2e `08` ("dobara") and `11_spoken_controls` (tell, helper status-text, Kannada) | M4 on a real device not run | qa-evaluator |
| §11.6 12-digit number never in response/log/slip | P0 | DONE | `SN_*`, slip privacy tests, e2e `08`; container-log grep on 30 Nov: 0 matches | Real-phone M5 not run | qa-evaluator |
| §11.7 Network kill loses no answers | P0 | DONE | e2e `05` | — | — |
| §11.8 Refresh on any screen resumes | P0 | DONE | e2e `06` (tell, confirm, question, explanation, slip) | — | — |
| §11.9 Out-of-scope and two-problem | P0 | DONE | `OOS_*`, `TP_*`; e2e `07`, `09` | — | — |
| §11.10 No spinner >1 s without the thinking line | P0 | DONE | e2e `08` | — | — |
| §11.11 Median time to slip < 3:00 | P1 | PARTIAL | `/api/stats` `median_seconds_to_slip` | No user-test data yet (stats all zero) | pitch-writer / team (user tests) |

## 3. Counts

As of the 30 Nov evening update (commit `c61421c`).

| Priority | DONE | PARTIAL | MISSING | IN PROGRESS |
|---|---|---|---|---|
| Features P0 (F1, F2, F3a, F4–F10, F16a, F25, F30, F31) | 13 | 1 (F2: clips need a Sarvam key) | 0 | 0 |
| Features P1 (F3b, F11–F16b, F24, F26, F28, F29, F32) | 12 | 0 | 0 | 0 |
| Features P2 (F16c, F17–F21) | 4 | 2 (F20, F21) | 0 | 0 |
| Features R3 (F22, F23, F27, R3) | 0 | 0 | 4 | 0 |
| Flow items P0 (35 rows) | 34 | 1 (no Hindi TTS voice → clips) | 0 | 0 |
| Flow items P1 (16 rows) | 13 | 3 (S9, helper <2 min, median time to slip) | 0 | 0 |

## 4. Prioritised gaps

### P0
1. **F2 / §6 "No Hindi TTS voice": pre-render the audio clips.** Owner: voice-engineer; platform-engineer for the providers label.
   - Done means `frontend/public/audio/manifest.json` and the clips exist for every fixed prompt, tile, cause line and confirm fragment, rendered once with `scripts/render_prompts.py` and a Sarvam key and committed (no key at runtime).
   - `GET /audio/manifest.json` returns 200 in the keyless container.
   - In a headless e2e with `speechSynthesis` removed, the consent and question prompts play through `<audio>`/WebAudio.
   - `/api/providers` reports `tts: "prerendered"` only when the manifest is present, otherwise `browser`.
2. **F25: slow practice without keys.** Owner: voice-engineer.
   - Done means "Practice" plays the counter sentence slowed (≈0.8× per DECISIONS #35/#56): the pre-rendered `causes/<id>.practice.mp3` when present, else `speechSynthesis` with a lower `rate` than normal prompts.
   - The phrase-by-phrase mode uses the same slow rate.
   - A unit test checks the rate and URL choice.
3. **F8 / §8: judge demo matches the spec.** Owner: interface-engineer (with dialogue-engineer if `demo_scripts.yaml` gets a `picker: true` flag).
   - Done means the picker shows exactly G1, G2, G3 and G5 (docs/08 §8, DECISIONS #60). The other scripts stay available to tests.
   - Playback runs at ~1.5× pacing, with shorter gaps and a faster speech rate in demo mode only.
   - With real (unstubbed) audio, G1 reaches the slip in ≤60 s, measured once and recorded.
   - `02_demo_g1` is stable on a cold container: warm up `/api/demo-scripts` in global setup, or allow for first-render WeasyPrint latency.
4. **§11.5: spoken controls in every listening state.** Owner: qa-evaluator.
   - Done means scenarios `CTRL_*_spoken` exist for the tell and status-text states, plus a run of M4 recorded in `docs/submission/testing_results.md`.
5. **Manual checks M1–M10 have never been run.** Owner: team + qa-evaluator.
   - Done means each one is run on a real Android phone and a laptop, with date, device and result recorded. M1 (live voice) and M10 (fresh-clone gate) come first.

### P1
6. **F12 / §7: helper English UI with Hindi speech.** Owner: interface-engineer.
   - Done means that in helper mode, switching the UI to English changes on-screen text only. Spoken prompts stay Hindi unless the helper picks a separate "speak in English" option.
   - Outside helper mode the current behaviour stays.
   - An e2e test checks the prompt text language and the language of the spoken utterance.
7. **F29 / §8.4: scenario accuracy on the Providers screen.** Owner: platform-engineer (expose the numbers), interface-engineer (show them).
   - Done means the Providers screen shows the cause accuracy and golden accuracy from the last `run_scenarios.py` run (a committed JSON written next to `scenario_results.md`, or computed at startup), with its date.
   - No contract break: additive field or static file.
8. **F16b / §6 noise on the Web Speech path.** Owner: voice-engineer.
   - Done means either (a) a real level meter and noise detection while Web Speech listens, where the platform allows a parallel `getUserMedia` analyser (desktop Chrome), or (b) a DECISIONS entry that accepts the "sound without words for 3 s" approximation on Android.
9. **§11.11: time to slip.** Owner: team; pitch-writer records it.
   - Done means user tests with `?tester=T1…T5` are run, and the `/api/stats` median is recorded in `testing_results.md` and the deck.

### P2
10. **F20 / S9: "Did it work?" completeness.** Owner: interface-engineer, plus dialogue-engineer if alternatives must be saved.
    - Done means "Nahi" shows the escalation letter and the next alternative cause's check question(s), stored with the saved slip from `decision.alternatives`.
    - "Abhi gaye nahi" also speaks the documents list.
11. **F19: Kannada.** In progress. Owner: interface-engineer (lead), knowledge-curator, documents-engineer, voice-engineer, dialogue-engineer.
    - Done means a full G1/G3 run in Kannada by voice and tiles, a Kannada slip with correct shaping, and a fluent reviewer's sign-off.
    - Covered by e2e `10_kannada.spec.ts` and Kannada scenarios.
12. **F18: photo OCR.** Owner: platform-engineer (`POST /api/ocr`, key-gated, 8 s timeout, image never stored), interface-engineer (camera button on S4b, helpers only), dialogue-engineer (feed text to the existing decoder).
    - Done means that without keys the button is hidden and `/api/providers` says `ocr: off`; with a key, a photographed status line becomes a status-text turn.
    - Until then, `/api/providers` must not claim OCR when keyed.
13. **F16c: language-switch offer.** Owner: dialogue-engineer.
    - Done means that two consecutive answers detected as English, or another script, trigger one offer "English mein baat karein?" with Haan/Nahi tiles. A scenario covers it.
14. **F21: offline profile.** Owner: platform-engineer / voice-engineer.
    - Done means a `docker compose --profile offline up` that adds Vosk small-hi STT, with no effect on the default gate, and a manual check with the network off.

### R3
15. **F22 phone channel, F23 WhatsApp/SMS follow-up, F27 7-day call.** Owner: platform-engineer (channel adapter, Twilio/Meta adapters behind env vars), voice-engineer (phone audio), documents-engineer (slip image for WhatsApp).
    - Done is the docs/07 §11 acceptance criteria, starting with the "simulated call" fallback so the demo needs no telecom account.
    - The hooks already exist: `channel: phone`, `dtmf`, `/api/outcome` by ref.
