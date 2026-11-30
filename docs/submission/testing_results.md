<!--
  User-testing protocol + results (docs/06 §4). Fill the tables during and after the tests.
  NEVER write a real name, Aadhaar, account or phone number here. Testers are T1, T2, ...
  Quotes only if the tester said yes to recording and they are verbatim (translate in brackets).
  Product name is a placeholder from shared/brand.json ("Haq Saathi" today).
-->

# User testing: protocol and results

Status: **protocol ready; no real-user results yet.** Everything under "Results" is an empty template. The only measured numbers so far are from the automated suites (bottom of this page).

## 1. Setup (before the first tester)

- [ ] Restart the container so the anonymous stats start clean (`docker compose restart app`). The current `/api/stats` counters include automated e2e runs and must not be reported.
- [ ] Use the keyless build on a real Android phone in Chrome. Note the device and Chrome version here: `[[device]`.
- [ ] Open each tester's session with `?tester=T1`, `?tester=T2` and so on, so `/api/stats` reports by tester tag (`by_tester_tag`).
- [ ] Have a printer or a second phone ready to show the slip PDF and the consent form.
- [ ] Prepare fake numbers only (for example "1029 3847 5610") in case a tester wants to try the number guard.

## 2. Consent script (read aloud in Hindi; record the answer)

> "Hum ek app test kar rahe hain jo sarkari paise ki dikkat samjhati hai. Aapka naam, Aadhaar ya bank number nahi lenge. Aap kabhi bhi ruk sakte hain. Kya hum aapki awaaz/haath ka video le sakte hain? (Haan/Nahi)"

| Tester | Consent to test (Y/N) | Consent to video of voice/hands (Y/N) | Consent to quote (Y/N) |
|---|---|---|---|
| T1 | | | |
| T2 | | | |
| T3 | | | |
| T4 | | | |
| T5 | | | |

## 3. Case cards (read aloud; the tester role-plays, or uses their own situation if they want)

1. **LPG:** "Since October the cylinder costs the full price." (expected: `LPG_NOT_AUTHENTICATED`, or `LPG_AUTH_FAILING` if they tried and it failed)
2. **Pension:** "Mother's pension stopped 3 months ago; the e-Mitra fingerprint failed." (expected: `PEN_BIOMETRIC_FAIL_VERIFICATION`)
3. **Pension:** "Pension shows in the passbook but the bank won't let her withdraw; they said KYC." (expected: `BANK_KYC_FROZEN`)
4. **Pension:** "Everyone in the village hasn't got their pension for 2 months." (expected: `STATE_SIDE_BLOCK`)
5. **Real case** (if the tester has one and wants to): no expected cause. Record only the app's answer and whether the tester thinks it fits.

## 4. What to measure per tester

- Finished unaided (Y/N). "Unaided" means no one touched the phone or told them what to say after the case card.
- Number of turns (from `/api/stats` or counted on paper).
- Time from first word to slip.
- Where they got stuck.
- Would the slip help? (1–5)
- A verbatim quote, if consented.
- **Language:** did they speak Hindi comfortably, or would Kannada (or another language) be better? This decides the one extra language (spec F19).
- **Baseline (optional, ask before showing the app):** "Without the app, what would you do first?" Record whether that answer is the right office.

## 5. Results (paste into deck slide 11)

| Tester (anon) | Case | Unaided | Turns | Time | Correct office? | Helpful (1–5) | Note |
|---|---|---|---|---|---|---|---|
| T1 | | | | | | | |
| T2 | | | | | | | |
| T3 | | | | | | | |
| T4 | | | | | | | |
| T5 | | | | | | | |

**Baseline answers (optional):**

| Tester | "What would you do first?" | Right office? (Y/N) |
|---|---|---|
| | | |

**Status (30 Nov 2026): no real-user sessions were run before the Round 2 deadline.** The protocol above is ready for the pilot. Until then every placeholder below stays open and nothing in the submission claims user-test results.

**Summary (fill from the table and `/api/stats`; label DEMONSTRATED, small n):**
- Testers: `[not yet run — n]`
- Finished unaided: `[not yet run — x of n]`
- Median time to slip: `[not yet run — m:ss]` (target < 3:00, docs/08 §11 item 11)
- Median turns: `[not yet run — t]`
- Correct office: `[not yet run — y of n]`
- Mean helpfulness: `[not yet run — h / 5]`
- Main places people got stuck: `[not yet run — ...]`
- Language note: `[not yet run — Hindi fine / Kannada preferred by k of n]`

**Quotes (verbatim, consented only):**
- `[not yet run — quote, tester id]`

## 6. Expert check (bank / BC / CSC person)

Show 5–10 slips (one per cause card plus a few from the scenario suite) and ask: *"Would you act on this? What would you change?"*

| Slip (cause) | Would act on it? (Y/N) | What they'd change |
|---|---|---|
| | | |

- Agreement: `[not yet run — y of z slips]`
- **Consent form:** show the printed NPCI seeding consent form (from demo G5) and ask: *"Would your branch accept this, or ask for its own form?"*
  - Answer: `[not yet run — verbatim answer]`
  - Action: if the expert confirms it, the knowledge-curator flips `verified` in `backend/app/data/forms.yaml` and logs it in `docs/VERIFICATION_LOG.md`. Do not flip it without this.
- **Counter sentences (`ask_en`):** did the expert find each one clear and correct? Note any wording they'd change, for the knowledge-curator: `[not yet run — ...]`

## 7. Already measured (automated, no real users; DEMONSTRATED on our own scripted cases)

From `docs/submission/scenario_results.md` and the test runs on the working tree on 30 Nov 2026 (no keys; re-run at the final tag):

| Check | Result |
|---|---|
| Scenario suite (scripted conversations through the real engine) | 79/79 pass; cause accuracy 77/77 |
| Golden flows G1–G7 (voice, tap-only, simulated mishearing) | 21/21; average 3.4 turns to the decision, 4.4 to the slip |
| Backend tests (`pytest`) | 1,070 passed, 0 failed (30 Nov, commit `9be061a`) |
| Browser e2e (Playwright, Chromium, 360×800) | 34/34 passed (incl. `10_kannada`, `11_spoken_controls`; 30 Nov, keyless Docker container) |

These show the rules and the UI behave as designed on cases we wrote. They do not measure real speech recognition or real users.
