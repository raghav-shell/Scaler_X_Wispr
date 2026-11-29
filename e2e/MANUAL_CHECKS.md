# docs/08 §11 flow acceptance checklist → tests and manual checks

Owner: qa-evaluator. Each checklist item maps to an automated test, a written manual check, or both.
Automated backend tests: `cd backend && pytest -q tests/test_scenarios.py`. Browser tests: `cd e2e && npx playwright test`
(container running: `docker compose up -d --build` from the repo root, no `.env`).

| # | docs/08 §11 item | Automated | Manual check |
|---|---|---|---|
| 1 | G1–G7 pass by voice and by tiles only (no mic) in ≤6 turns | `scenarios.yaml`: `G1_voice`…`G7_voice`, `G1_tap`…`G7_tap`, `G*_mishear`; e2e `03_tap_only_g3`, `04_mic_denied` (G1) | M1 |
| 2 | Mic denied → the session completes with tiles | e2e `04_mic_denied` | M2 |
| 3 | "Nahi" at confirm → only the wrong slot is re-asked | `CF_time_wrong`, `CF_scheme_wrong`, `CF_all_wrong`; e2e `07_screenshots` (choose screen) | — |
| 4 | ⬅ Peeche at every question restores the previous state exactly; ⟲ restarts cleanly; 🔁 replays the current prompt | `CTRL_back_each_question`, `CTRL_back_at_confirm`, `CTRL_restart`, `CTRL_repeat_tile`, `CTRL_switch_lang`; e2e `08_checklist` controls bar + browser back | M3 |
| 5 | Spoken "dobara", "wapas", "shuru se" work in every listening state | `CTRL_dobara_spoken` (confirm), `CTRL_wapas_spoken` (question), `CTRL_shuru_se_spoken` (explanation); e2e `08_checklist` spoken "dobara" | M4 |
| 6 | A 12-digit number spoken at any step is interrupted and never appears in a response, log or slip | `SN_*` scenarios (story, confirm, question, status text, typed, number words): `sensitive_interrupt` + no digit run in any `TurnResponse` or the stored `Session`; e2e `08_checklist` (UI + `/api/turn` bodies) | M5 (logs, slip PDF) |
| 7 | Killing the network mid-question and restoring it loses no answers | e2e `05_network_drop` | M6 |
| 8 | Refreshing the page on any screen resumes the same screen | e2e `06_refresh_resume` (tell, confirm, question, explanation, slip) | M7 |
| 9 | Out-of-scope and two-problem stories behave as in §4 S2 | `OOS_ration`, `OOS_job`, `TP_story_two_schemes`, `TP_scheme_change_midflow`, `TP_then_second_problem`; e2e `07_screenshots` (info) | — |
| 10 | No screen ever shows a spinner longer than 1 s without speaking the `thinking` line | e2e `08_checklist` "thinking line" (turns delayed 2.5 s) | M8 |
| 11 | Median time to slip < 3:00 in user tests (stats page) | — (needs real users) | M9 |

## Manual checks (run on a real Android phone in Chrome, and on a laptop in Chrome; no keys)

Record date, device, result and tester initials in `docs/submission/` notes. Never use real Aadhaar/account numbers; use obviously fake ones (e.g. "1029 3847 5610").

- **M1 — Golden flows live.** For each of G1–G7 (docs/02 §7.4), speak the story in Hindi/Hinglish in Chrome (`hi-IN`), then repeat with the mic off using tiles only. Pass: correct cause on the explanation, slip reached, ≤6 spoken/tapped turns after consent counted on paper.
- **M2 — Mic denied.** Fresh site permissions; tap "Haan"; choose "Block" on the mic prompt. Pass: the app says "Koi baat nahi, tasveer dabakar bhi jawab de sakte hain", shows tiles, the "mic chalu karein" link explains how to re-enable, and a tile-only G3 reaches the slip.
- **M3 — Controls bar.** At consent, tell, confirm, each question, explanation and slip: tap 🔁 (same line replays, nothing changes), ⬅ (previous question comes back with the old answer undone), ⟲ (fresh tell screen, language and helper mode kept), अ/A (language flips, answers kept). Also press the phone's back button once on a question (= ⬅).
- **M4 — Spoken controls.** While the mic is listening on tell, confirm, a question and the status-text step, say "dobara", "wapas", "shuru se". Pass: each behaves like its button.
- **M5 — Sensitive numbers.** Speak a fake 12-digit number on tell, confirm, a question and status text; also a fake 14-digit account and "OTP" + 6 digits. Pass: speech stops, the "Poora number mat boliye…" line plays, the live transcript shows the redacted form, the flow continues on the same step. Then: `docker compose logs app | grep -E '[0-9]{6,}'` shows none of the digits; open the slip PDF and consent form and confirm the digits are absent (the form's Aadhaar/account boxes are blank).
- **M6 — Network drop.** On a question, switch the phone to airplane mode, tap an answer, wait 5 s, switch back. Pass: "Internet ruk gaya hai. Dobara koshish kar rahi hoon…" is spoken/shown, a Retry button appears after 3 tries, and after reconnecting the next question appears once (the answer is not lost or applied twice).
- **M7 — Refresh / server restart.** Refresh the browser on each screen: same screen returns. Then `docker compose restart app` mid-flow and tap the next answer: a new session is created and the earlier answers are replayed (same screen and slots).
- **M8 — Thinking line.** Chrome DevTools → Network → "Slow 3G"; answer a question. Pass: within 1 s of the tap, "Ek second, dekh rahi hoon…" is spoken/shown; no silent spinner.
- **M9 — Time to slip.** In the user tests (docs/06 §4) open each tester's session with `?tester=T1…T5`; after the tests read `/api/stats` (median seconds to slip). Pass: median < 180 s. Record the number for the deck.
- **M10 — Gate.** Fresh clone on a second laptop, no `.env`: `docker compose up` → http://localhost:3000 shows the app → 60-second demo G1 → download the PDF (docs/03 §8 manual pre-submit).

## Feature-audit e2e (Phase 3, `e2e/tests/09_feature_audit.spec.ts`, `10_kannada.spec.ts`)

| Spec test | Covers (docs/02 §5 / docs/08) |
|---|---|
| helper mode … PMK_EKYC_PENDING, helper footer | F12, F13, §7 (typing, status text after confirm, Why open, "Prepared with help of") |
| saved slip → Did it work? → Nahi | F15, F20, F32, S9 (escalation letter shown; `/api/stats` outcomes count) |
| G5 by tiles: bank form | F24 (form request → `%PDF-`), S6 form line |
| Practice button | F25 (button speaks the counter sentence; slowness not asserted) |
| two problems in one story | S2 two problems, F32 "Another problem?" resumes the queued scheme |
| contradiction | docs/08 §5 contradiction |
| silence | docs/08 §6 silence 8 s → repeat once → "Mic dabaiye" |
| low ASR confidence | F16 P0 re-ask: `retry_1` then `retry_tiles` |
| demo G1 with Simulate mishearing | F8 mishearing recovery, Try it live |
| Providers screen | F10, F29 |
| 10_kannada: consent ಕನ್ನಡ | F19: `switch_lang` + `lang_target: kn`, Kannada prompt + product name, no overflow, reload stays kn |
| 10_kannada: tiles-only G3 | F19 + F30 in Kannada |
