<!--
  Round 2 submission form answers (dashboard: https://hackos.scaler.com/wispr/dashboard.html).
  The exact form fields were not copied into docs/01. The items below follow the published requirements
  (docs/01 §3: GitHub repo, YouTube demo, deck PDF, optional live link) and the four topics the deck must cover.
  [[CHECK]] = compare with the real form fields on the dashboard before pasting.
  Only one submission is allowed, and it can't be changed once verified. Submit by ~20:00 IST, Mon 30 Nov 2026.
  Do NOT reuse Round 1 numbers (9.44 crore, 2.29 lakh Karnataka, 5.67 lakh CSCs, 12.5 crore): they were not re-verified.
  Product name is a placeholder from shared/brand.json ("Haq Saathi" today).
-->

# Submission form answers (Round 2)

## Links

| Field | Value |
|---|---|
| GitHub repository (public) | https://github.com/raghav-shell/Scaler_X_Wispr |
| Commit / tag submitted | `[[tag, e.g. v1.0-round2]]` (run `scripts/preflight.sh` on a fresh clone first) |
| YouTube demo (unlisted or public, ≤ 3:00, plays logged out) | `[[YOUTUBE LINK]]` |
| Pitch deck PDF (≤ 30 pages, ≤ 10 MB) | `[[DECK PDF]]`, exported from `docs/submission/deck_text.md` |
| Live link (optional) | `[[LIVE LINK, e.g. the Render URL from render.yaml]]` (must show the same commit; keep it up until 2 Dec) |

## Project name and one-liner

**Name:** Haq Saathi (हक़ साथी)

**One-liner:** A voice-first helper that finds out why your government money stopped, and prints exactly what to say at the counter, in Hindi and English.

**Tagline:** Spoken in your language, printed in theirs.

## Problem and solution `[[CHECK field name]]`

Elderly pensioners, farmers and poor households lose welfare money because of hidden plumbing failures, not ineligibility. Typical failures are an Aadhaar number not seeded to the bank, a KYC freeze, a life certificate that was never recorded, a fingerprint that won't scan, or being wrongly marked dead. The status, if they can see it at all, is an English string behind an OTP, and the fix is at a different office from the one they keep visiting. In a MicroSave survey of 13,166 PM-KISAN farmers, 34% had missed at least one instalment, 55% didn't know why (the survey doesn't state the denominator), and 89% didn't know the grievance toll-free number.

Haq Saathi listens to the person's story in Hindi or Hinglish, confirms it, and asks at most three short questions, each answerable by voice or a picture tile. Deterministic, sourced rules then pick the likely cause; the AI only listens and extracts facts. The app explains the cause aloud and prints a bilingual Action Slip with the office, the exact sentence to say, and the documents to carry. For Aadhaar-seeding problems it also prints the bank's seeding consent form, with the Aadhaar and account numbers left blank to fill by hand. When the failure is on the state's side, it says "don't travel, escalate" and drafts the complaint. A relative, CSC operator or bank agent can run it on someone's behalf. Hindi and Hinglish are the tested languages. Kannada is built end to end, but its text is unverified until a fluent speaker reviews it (see docs/submission/sources_addendum.md for sources).

## Who it is for, and how many `[[CHECK field name]]`

The primary users are the 3.09 crore people receiving NSAP pensions (PIB backgrounder, November 2025), plus state pension schemes. The same engine serves:
- PM-KISAN farmers (30,18,361 had Aadhaar not seeded to their bank in February 2026, per a Lok Sabha reply reported by Global Agriculture);
- the roughly 3 crore LPG consumers who had not done the now-mandatory biometric authentication by September 2026 (our arithmetic from ThePrint/PTI);
- scholarship students.

The channel users are the 5 lakh+ CSCs onboarded for PM-KISAN (PIB, November 2025), bank BC agents and NGO field workers. These figures are potential reach. Our serviceable first market is one district's pensioners and LPG households, reached through its CSCs and BC points.

## What it depends on, costs and risks `[[CHECK field name]]`

It runs fully with no API keys: Chrome's built-in Hindi speech recognition and voice, picture tiles, and a keyword extractor feed the same rule engine. Sarvam (Saaras v4 speech-to-text, Bulbul v4 voice, sarvam-105b extraction) and Gemini 2.5 Flash-Lite are optional upgrades. By our estimate from published prices (EXPECTED, not measured bills), an all-Sarvam conversation costs about ₹4.1, and Gemini with browser speech costs about $1.26 per 1,000 conversations.

If any provider gets costly or stops, the app falls back to the keyless path for that turn. Sarvam had an outage of about three hours across all its APIs on 26 March 2026 (third-party monitor), which is why the keyless path is the default. The biggest non-technical risks are these:
- Government procedures change and vary by state. Every rule carries a source and a last-verified date, and the 8 of our 16 specific causes not yet verified say "please confirm at the counter".
- We have no government data access. The spoken story alone still gives a useful slip.

## Launch plan `[[CHECK field name]]`

1. **Helpers first:** campus NSS volunteers, CSC operators, bank BC agents and NGOs (for example the CSA Kisan Mitra helpline, LibTech/MKSS and Haqdarshak agents), using helper mode.
2. **Spread:** slips shared on WhatsApp travel peer to peer, and the elder helpline and panchayats can refer people.
3. **Pilot:** one district for 60 days, measuring trips to resolution through each slip's reference ID.
4. **Scale:** a phone and missed-call line for feature phones, state social welfare departments as partners, and more schemes.
5. **Business model (untested assumptions):**
   - banks and BC networks pay per resolved DBT case;
   - CSC and agent networks pay a helper-mode subscription;
   - states license anonymised, aggregated failure data;
   - free for citizens.

## Testing / evidence `[[CHECK whether the form asks for this]]`

- **Real users:** `[[TESTING: n testers; x of n finished unaided; median time to slip m:ss; expert agreed with y of z slips]]`. This is small-n and labelled as demonstrated only for what we measured. If no tests happen, write: "Not yet tested with real users; testing with CSC helpers is the first step of the pilot."
- **Automated, on scripted conversations written by the team, no keys (30 Nov 2026):**
  - scenario suite 79 of 79;
  - cause accuracy 77 of 77;
  - golden flows 21 of 21 by voice, tiles only and simulated mishearing;
  - 1,032 backend tests collected (working tree, 30 Nov; `[[CHECK: confirm the full pass count at the final tag]]`);
  - 31 of 31 browser tests at phone size, including Kannada.

## Team

Team RE:SET: Kanishka Mangal, Sarvagya Sharma, Raghav Sharma. Built during the Scaler × Wispr Flow "Build for Bharat" hackathon, 27–30 November 2026.
