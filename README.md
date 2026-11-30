<!--
  PRODUCT NAME IS A PLACEHOLDER. The app reads its name only from shared/brand.json
  (productName / productNameHi / tagline). "Haq Saathi" below is the current value there;
  if the name changes, update brand.json and search-and-replace this file and docs/submission/.
-->

<p align="center">
  <img src="docs/readme/banner.jpg" alt="Haq Saathi — voice-first help for Indians whose government money stopped" width="100%">
</p>

<h1 align="center">Haq Saathi · हक़ साथी</h1>

<p align="center">
  <b>Find out why your government money stopped — and exactly what to say at the counter.</b><br>
  By voice, in Hindi, Hinglish or Kannada. <i>Spoken in your language, printed in theirs.</i>
</p>

<p align="center">
  <img alt="runs with zero API keys" src="https://img.shields.io/badge/runs_with-zero_API_keys-6C4CF1?style=for-the-badge">
  <img alt="docker compose up" src="https://img.shields.io/badge/docker_compose-up-1F2430?style=for-the-badge&logo=docker&logoColor=white">
  <img alt="scenarios 79/79" src="https://img.shields.io/badge/scenarios-79%2F79-1F6B45?style=for-the-badge">
  <img alt="tests 1070 passing" src="https://img.shields.io/badge/tests-1%2C070_passing-1F6B45?style=for-the-badge">
  <img alt="Hindi · Kannada · English" src="https://img.shields.io/badge/हिंदी_·_ಕನ್ನಡ_·_English-DDAD95?style=for-the-badge">
</p>

<p align="center">
  <a href="#1-quick-start-no-keys-no-env"><b>Quick start</b></a> ·
  <a href="#see-it-work"><b>See it work</b></a> ·
  <a href="#4-how-it-works-the-ai-listens-and-reads-the-rules-decide"><b>How it works</b></a> ·
  <a href="docs/submission/HaqSaathi_Round2_Deck.pdf"><b>Pitch deck (PDF)</b></a>
</p>

<br>

<table>
<tr>
<td width="34%" align="center" valign="top">
  <img src="docs/readme/demo.gif" alt="A tap-only run: pension stopped → three questions → the cause, spoken → the bilingual Action Slip" width="290">
  <br><sub>A real run, tap-only, in Hindi: story → confirm → 3 questions → cause → slip.<br>(<a href="docs/readme/demo.mp4">MP4</a>)</sub>
</td>
<td width="66%" valign="top">

### Kamla Devi, 68, made three trips. Nobody told her which office could fix it.

Her pension stopped. The only message was an English SMS — *“UID is Disable for DBT”*. The fix sat at a different office from the one she kept visiting.

**Haq Saathi** listens to her story, asks **at most three short questions**, lets **sourced, deterministic rules** pick the cause, says it **out loud**, and prints an **Action Slip** in Hindi + English:

| | |
|---|---|
| 🏢 **Which office** | the one that can actually fix it |
| 🗣️ **What to say** | the exact sentence — in her language and in the clerk’s |
| 📄 **What to carry** | documents, helpline, a reference ID + QR |
| ✍️ **The bank’s form** | NPCI seeding consent, pre-filled — Aadhaar boxes left blank |
| 🚫 **Or: don’t travel** | if the whole village is hit, a complaint draft instead |

> *Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do.*

</td>
</tr>
</table>

<details>
<summary><b>📑 Contents</b></summary>

- [⚡ Try it in 60 seconds](#-try-it-in-60-seconds)
- [See it work](#see-it-work) · [💬 One conversation](#-one-conversation-start-to-finish)
- [💔 Why this matters](#-why-this-matters) · [✨ What makes it different](#-what-makes-it-different) · [🧱 Built with](#-built-with)
- [1. Quick start](#1-quick-start-no-keys-no-env) · [2. How to try it](#2-how-to-try-it) · [3. Optional keys](#3-optional-keys-envexample)
- [4. How it works](#4-how-it-works-the-ai-listens-and-reads-the-rules-decide) · [5. Causes covered](#5-causes-covered) · [6. Privacy](#6-privacy)
- [7. Limitations](#7-limitations-honest) · [8. Tests](#8-tests) · [9. Team](#9-team) · [🗺️ Repository map](#️-repository-map) · [🛣️ What’s next](#️-whats-next-round-3)

</details>

## ⚡ Try it in 60 seconds

> [!TIP]
> **No keys, no `.env`, no mic needed.**
> ```bash
> git clone https://github.com/raghav-shell/Scaler_X_Wispr.git && cd Scaler_X_Wispr && docker compose up --build
> ```
> Open **http://localhost:3000** → tap **60-second demo** → **“Pension stopped, fingerprint failed”**.
> A scripted conversation runs through the *real* engine and UI, with captions. Then try it yourself: tap **Yes**, and answer with the picture tiles — or press the mic in Chrome and say *“Meri budhapa pension teen mahine se nahi aayi.”*

<a id="see-it-work"></a>

## See it work

<p align="center"><img src="docs/readme/screens.jpg" alt="Speak → confirm → three questions → the cause → the slip" width="100%"></p>
<p align="center"><sub><b>Speak</b> &nbsp;→&nbsp; <b>Confirm</b> &nbsp;→&nbsp; <b>≤ 3 questions</b> &nbsp;→&nbsp; <b>The real cause, spoken</b> &nbsp;→&nbsp; <b>The slip</b></sub></p>

<table>
<tr>
<td width="33%"><img src="docs/readme/d_hero.jpg" alt="Landing: pixel icons assemble into the name"><br><sub><b>Home.</b> Consent and language in the first screen; nothing is spoken before “Yes”.</sub></td>
<td width="33%"><img src="docs/readme/d_wheel.jpg" alt="Cause cards fan into a wheel"><br><sub><b>16 sourced causes</b> — Aadhaar not seeded, KYC frozen, life certificate, wrongly marked dead…</sub></td>
<td width="33%"><img src="docs/readme/d_dusk.jpg" alt="Rules decide, the AI only listens"><br><sub><b>Rules decide.</b> The AI only listens and extracts facts.</sub></td>
</tr>
<tr>
<td width="33%"><img src="docs/readme/slide03.jpg" alt="3.09 crore NSAP pensioners"><br><sub>The problem at scale (PIB, MicroSave, Lok Sabha, ThePrint).</sub></td>
<td width="33%"><img src="docs/readme/slide08.jpg" alt="Listen, redact, extract, decide, print"><br><sub>Listen → redact → extract → <b>decide</b> → print.</sub></td>
<td width="33%"><img src="docs/readme/slide11.jpg" alt="Evidence: 79/79, 21/21, 4.4 turns, 1,070 tests"><br><sub>Tested like infrastructure — and honest about the gaps.</sub></td>
</tr>
</table>

```mermaid
flowchart LR
  A["🎙️ Voice · tiles · typing<br/>(browser speech or Sarvam)"] --> B["🔒 Redact<br/>Aadhaar / account / OTP"]
  B --> C["🧩 Extract facts only<br/>scheme · symptom · since"]
  C --> D{{"⚖️ Rule engine<br/>16 sourced causes + honest fallback"}}
  D --> E["🔊 Spoken explanation"]
  D --> F["🧾 Hindi + English Action Slip<br/>+ bank form / complaint draft"]
  style D fill:#6C4CF1,color:#fff,stroke:#6C4CF1
```

---

## 💬 One conversation, start to finish

A real tap-only run in Hindi (the lines below are what the app shows and speaks; English in italics).

| | |
|---|---|
| 🤖 **Haq Saathi** | नमस्ते! मैं हक़ साथी हूँ। सरकारी पैसा रुक गया है? अपनी परेशानी बोलिए। <br>*Namaste! I’m Haq Saathi. Has your government money stopped? Tell me your problem.* |
| 👵 **Kamla Devi** | 🖼️ *taps* **पेंशन** → **बंद हो गई** <br>*Pension → It stopped* |
| 🤖 **Haq Saathi** | आपकी पेंशन नहीं आई। सही है? <br>*Your pension hasn’t come. Is that right?* |
| 👵 **Kamla Devi** | 🖼️ **हाँ, सही है** · *Yes, that’s right* |
| 🤖 **Haq Saathi** · सवाल 1/3 | क्या गाँव में बाकी लोगों का पैसा भी रुका है? <br>*Has other people’s money in the village stopped too?* |
| 👵 **Kamla Devi** | 🖼️ **सिर्फ़ मेरा** · *Only mine* — then two more short questions |
| 🤖 **Haq Saathi** | इस साल का जीवित होने का प्रमाण/सत्यापन दर्ज नहीं हुआ … यह नियम पक्का नहीं है। कृपया काउंटर पर पुष्टि करें। <br>*This year’s life certificate / verification was not recorded … This rule isn’t verified — please confirm at the counter.* |
| 🧾 **The slip** | **Say at the counter:** “मेरा इस साल का जीवित होने का सत्यापन दर्ज कर दीजिए और पेंशन फिर से चालू करवा दीजिए।” <br>*“Please record my annual life verification for this year and restore my pension.”* <br>**Go to:** CSC / e-Mitra or Block office · **Carry:** Aadhaar card, bank passbook, pension ID · **Helpline:** Elderline 14567 |

## 💔 Why this matters

<table>
<tr>
<td align="center" width="25%"><h2>3.09 cr</h2><sub>people on NSAP pensions<br><i>PIB, Nov 2025</i></sub></td>
<td align="center" width="25%"><h2>55%</h2><sub>of PM-KISAN farmers didn’t know why a payment was missed — 89% didn’t know the grievance number<br><i>MicroSave, n = 13,166</i></sub></td>
<td align="center" width="25%"><h2>30.18 lakh</h2><sub>PM-KISAN farmers with Aadhaar not seeded to their bank<br><i>Lok Sabha, Feb 2026</i></sub></td>
<td align="center" width="25%"><h2>13.54 lakh</h2><sub>Rajasthan pensions cancelled amid eKYC failures<br><i>ThePrint, Nov 2024</i></sub></td>
</tr>
</table>

The status, if anyone can see it, is an English flag behind an OTP. **The fix is almost always at a different office** — the government’s own PFMS remedies table sends *“not seeded in NPCI”* to the bank branch, *“account closed”* to the scheme department. Nobody tells the citizen which one, or what to say there. That is the gap Haq Saathi fills.

## ✨ What makes it different

<table>
<tr>
<td width="33%" valign="top"><h3>🎙️ Voice-first, tap-always</h3>Tell the story in Hindi, Hinglish or Kannada. Every step can also be finished with picture tiles. Spoken <i>“dobara”, “wapas”, “shuru se”</i> repeat, go back, restart. Never a dead end.</td>
<td width="33%" valign="top"><h3>⚖️ The AI listens, rules decide</h3>An LLM (if keyed) only extracts facts. The cause, office, documents and sentence come from <b>16 sourced, dated rules</b> — never invented. A <b>“Why this answer?”</b> panel shows the rule and its source.</td>
<td width="33%" valign="top"><h3>🧾 Paper the clerk can act on</h3>A bilingual <b>Action Slip</b>: office, the exact sentence in her language <i>and</i> the clerk’s, documents, helpline, reference + QR — and the bank’s <b>Aadhaar seeding form</b>, number boxes left blank.</td>
</tr>
<tr>
<td width="33%" valign="top"><h3>🗣️ Practice what to say</h3>The counter sentence is spoken slowly, phrase by phrase, so she can rehearse before facing the clerk.</td>
<td width="33%" valign="top"><h3>🚫 “Don’t travel” when it isn’t her fault</h3>If the whole village is affected, it says don’t waste a trip to the bank — and drafts the complaint instead.</td>
<td width="33%" valign="top"><h3>🔒 Private by design</h3>Full Aadhaar, account, OTP and phone numbers are redacted on the server <i>before</i> anything is logged, stored or sent to a model. No audio stored. Slips stay on her phone.</td>
</tr>
<tr>
<td width="33%" valign="top"><h3>🔑 Zero keys, full product</h3>Browser speech + 534 studio-recorded Hindi & Kannada clips + a keyword extractor run everything. Sarvam and Gemini are optional upgrades with graceful fallback.</td>
<td width="33%" valign="top"><h3>🤝 Helper mode</h3>A relative, CSC operator or bank agent can run it for someone else, type or read out a status SMS, and get it decoded.</td>
<td width="33%" valign="top"><h3>🧪 Tested like infrastructure</h3>79/79 scripted scenarios · 21/21 golden-flow runs (voice, tap-only, mishearing) · 1,070 backend tests · 34/34 browser tests at phone size.</td>
</tr>
</table>

## 🧱 Built with

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python_3.11-1F2430?style=flat-square&logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-1F2430?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic_v2-1F2430?style=flat-square&logo=pydantic&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React_19-1F2430?style=flat-square&logo=react&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-1F2430?style=flat-square&logo=typescript&logoColor=white">
  <img alt="Tailwind" src="https://img.shields.io/badge/Tailwind_4-1F2430?style=flat-square&logo=tailwindcss&logoColor=white">
  <img alt="PWA" src="https://img.shields.io/badge/PWA-1F2430?style=flat-square&logo=pwa&logoColor=white">
  <img alt="WeasyPrint" src="https://img.shields.io/badge/WeasyPrint_(Devanagari_PDF)-1F2430?style=flat-square">
  <img alt="Sarvam" src="https://img.shields.io/badge/Sarvam_(optional)-6C4CF1?style=flat-square">
  <img alt="Gemini" src="https://img.shields.io/badge/Gemini_3.5_Flash--Lite_(optional)-6C4CF1?style=flat-square&logo=googlegemini&logoColor=white">
  <img alt="Playwright" src="https://img.shields.io/badge/Playwright-1F2430?style=flat-square&logo=playwright&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-1F2430?style=flat-square&logo=docker&logoColor=white">
</p>

> [!IMPORTANT]
> **Honest by design.** We can’t see government data or release money. 8 of 16 causes are not yet verified and say *“please confirm at the counter”* on screen and on the slip. We have **not yet tested with real users** — the scenario results show the rules behave as designed on cases we wrote, not real-world accuracy. Full list in [§7 Limitations](#7-limitations-honest).

## About

**A voice-first helper for Indians whose government money stopped. You tell it your story in Hindi or Hinglish. It finds the likely cause, says which office can fix it, and prints a bilingual slip with the exact sentence to say at the counter.**

> *Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do. **Spoken in your language, printed in theirs.***

Old-age, widow and disability pensions, LPG subsidy, PM-KISAN and scholarships often stop for reasons nobody explains to the person. Typical causes are an Aadhaar number not seeded to the bank, a KYC freeze, a life certificate that was never recorded, or a fingerprint that won't scan. The status, if anyone can see it, is in English behind an OTP. The fix is usually at a different office from the one showing the status. Haq Saathi:

- listens to the story;
- confirms what it heard;
- asks at most 3 short questions;
- uses **deterministic, sourced rules** to pick the likely cause;
- explains it aloud;
- prints an **Action Slip** in Hindi and English: office, exact sentence, documents and helpline, plus an escalation draft for state-side or unclear cases.

For Aadhaar-seeding problems it also prints the bank's **seeding consent form**. The form is pre-filled except the Aadhaar and account numbers, which the person writes by hand. A helper (relative, CSC operator, bank agent) can run the app for someone else.

---

## 1. Quick start (no keys, no `.env`)

```bash
git clone https://github.com/raghav-shell/Scaler_X_Wispr.git && cd Scaler_X_Wispr
docker compose up --build
# open http://localhost:3000. Works with NO keys (Demo Mode, picture tiles, browser speech in Chrome)
```

One container serves the React app and the API on port 3000. Nothing at build or startup needs a key, a login, a gated model or a paid API. Without keys, the status chip says `SARVAM_API_KEY not set — using browser speech` and the app keeps working.

## 2. How to try it

1. **The 60-second judge demo (no mic needed):**
   - On the home screen tap **60-second demo**, then **"Pension stopped, fingerprint failed"** (G1).
   - A scripted conversation plays through the *real* engine and UI, with English captions.
   - The other demos are G2 "whole village's pension stopped" (*don't travel, escalate*), G3 "gas cylinder at full price" and G5 "pension never came, Aadhaar not seeded" (slip **plus the pre-filled bank form**).
   - The **Simulate mishearing** toggle replays each demo with noisy transcripts, so you can see the app recover.
2. **Tap-only (no mic, any browser):** the app opens in English; pick **हिंदी** or **ಕನ್ನಡ** on the start card if you like, tap **Yes / Haan** at consent, then answer every step with the picture tiles (scheme → problem → questions). Every golden flow can be finished this way.
3. **Your own voice (Chrome desktop or Android Chrome):** press the mic and speak Hindi, for example *"Meri budhapa pension teen mahine se nahi aayi."* Then confirm, answer up to 3 questions and open the slip.
4. On the slip:
   - **🔊 Practice what to say** reads the counter sentence slowly, phrase by phrase.
   - **Why this answer?** shows the facts used, the rule that matched (with its source) and the causes ruled out.
   - You can download the PDF or image, share it, or save it on this device.

Spoken controls work everywhere: *"dobara"* (repeat), *"wapas"* (back), *"shuru se"* (start over).

## 3. Optional keys (`.env.example`)

Copy `.env.example` to `.env` and fill in only what you have. **Never commit `.env`.**

| Variable | What it adds | Without it |
|---|---|---|
| `SARVAM_API_KEY` | Sarvam Saaras v4 speech-to-text (`codemix` Hinglish), Bulbul v4 Flash Hindi voice, sarvam-105b slot extraction | Browser speech (Chrome `hi-IN`) + browser `speechSynthesis` + the keyword/lexicon extractor |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Gemini 3.5 Flash-Lite (default `gemini-3.5-flash-lite`, DECISIONS #73) as the backup slot extractor (redacted text only, never audio), and photo OCR of a status SMS/passbook for helpers. **The OCR photo itself goes to Gemini** (it can't be redacted before reading); with a free-tier key Google may use it, so use OCR only with consent or test images | Lexicon extractor; the photo button is hidden |
| `SESSION_DB` | SQLite file for sessions and anonymous stats | In memory, 24 h TTL |
| `PORT`, `LOG_LEVEL`, `SESSION_TTL_HOURS`, `DEBUG`, `TRUST_PROXY` | Server settings | Defaults |

Every key-dependent feature degrades gracefully: a key error, timeout or outage falls back to the keyless path for that turn, and the conversation continues.

## 4. How it works: *the AI listens and reads; the rules decide*

```mermaid
flowchart TD
  U["Person or helper<br/>speaks Hindi/Hinglish, taps tiles,<br/>or reads out a status SMS"] --> V["Browser (React PWA)<br/>Web Speech hi-IN · Sarvam recorder · tiles · Demo"]
  V -->|"POST /api/turn (contracts.py)"| R["redact()<br/>Aadhaar / account / OTP / phone digits removed first"]
  R --> X["extract slots<br/>lexicon rules ⊕ optional LLM (Sarvam/Gemini)<br/>LLM fills slots only"]
  X --> S["state machine<br/>confirm → ≤3 questions (info-gain)"]
  S --> D["decide()<br/>deterministic rules over causes.yaml<br/>+ outages.yaml, with a decision trace"]
  D --> E["Explanation (spoken) + Why panel"]
  D --> P["Slip A5 PDF/PNG · NPCI consent form A4 · escalation draft"]
  K[("Knowledge (validated YAML)<br/>causes · lexicon · prompts · forms · outages · helplines · sources")] --> D
  K --> S
```

In plain words:

- **Server-driven.** The backend owns the session and tells the frontend which screen to show next. The frontend holds no business rules.
- **Pure engine.** `backend/app/engine/` is deterministic Python with no I/O: `step(session, event, knowledge, now, new_ref)`. The same input always gives the same output, so every flow is unit-tested and replayable.
- **The LLM never decides.** When a key is set, an LLM may turn speech into structured slots (scheme, symptom, since when). The **cause, office, documents and sentence always come from `causes.yaml`**, chosen by rules. We built it this way because real speech-recognition errors hurt LLM form-filling badly: ARMMAN's FormBharo preprint (arXiv, Aug 2026) reports accuracy losses of up to about 41 points.
- **Confirm before deciding.** Any key fact below 0.8 confidence is read back. A summary is confirmed before the diagnosis.
- **Status-optional.** The spoken story alone gives a useful slip. A typed or read-out status string sharpens it (helper mode).
- **Never a dead end.** Every step works by voice or by picture tiles, and every failure has a spoken next step.

Stack: Python 3.11, FastAPI, Pydantic v2, Jinja2 + WeasyPrint (correct Devanagari shaping), `qrcode`, `rapidfuzz`; React + TypeScript + Vite PWA, Tailwind. Noto Sans Devanagari is bundled locally, so the app uses no font CDN.

## 5. Causes covered

These tables are generated from `backend/app/data/causes.yaml` and `sources.yaml` (knowledge version `fe297d663252`). **"Verified" means a teammate or agent opened the cited source and it supports the office and the ask** (log: `docs/VERIFICATION_LOG.md`). No bank officer has reviewed the asks yet, and no helpline has been called. Unverified causes appear on screen and on the slip with *"Kripya counter par confirm karein / please confirm at the counter"*. **There are 16 specific causes plus one fallback (`UNKNOWN_GENERAL_CHECK`). 8 of the 16 are flagged verified**, and one of those (`PMK_LAND_SEEDING_PENDING`) was carried from 28 Nov without an official source for its office.

| Cause id | Schemes | What it means | Office on the slip | Verified | Last checked | Sources |
|---|---|---|---|---|---|---|
| `AADHAAR_NOT_SEEDED_NPCI` | Pension (all), PM-KISAN, LPG, Scholarship | Aadhaar not seeded to bank account / NPCI mapper inactive | Home bank branch | yes | 2026-11-29 | [S_PFMS](https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf), [S_I4I](https://www.ideasforindia.in/topics/governance/consent-to-nothing-aadhaar-based-payment-systems-in-welfare.html), [S_PMK_PORTAL](https://pmkisan.gov.in/), [S_NPCI_FAQ](https://npci.org.in/what-we-do/nach/faqs/customers) |
| `AADHAAR_MAPPED_OTHER_ACCOUNT` | Pension (all), PM-KISAN, LPG, Scholarship | DBT may be mapped to a different account | Branch of the account where DBT is wanted | **no** | 2026-11-29 | [S_I4I](https://www.ideasforindia.in/topics/governance/consent-to-nothing-aadhaar-based-payment-systems-in-welfare.html), [S_NPCI_FAQ](https://npci.org.in/what-we-do/nach/faqs/customers), [S_BANK_FORMS](https://www.indusind.com/content/dam/indusind-corporate/request-forms/English/consent-form-aadhaar-seeding.pdf) |
| `BANK_KYC_FROZEN` | Pension (all), PM-KISAN, LPG, Scholarship | Account frozen/inoperative due to pending KYC | Home bank branch | yes | 2026-11-29 | [S_RBI](https://rbi.org.in/Scripts/NotificationUser.aspx?Id=12750&Mode=0), [S_PFMS](https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf) |
| `ACCOUNT_CLOSED_OR_INVALID` | Pension (all), PM-KISAN, LPG, Scholarship | Account closed, or invalid account/IFSC (e.g. after bank merger) | Scheme office (pension: block/district social welfare; PM-KISAN: agriculture office/CSC; LPG: distributor) | yes | 2026-11-29 | [S_PFMS](https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf) |
| `NAME_DOB_MISMATCH` | Pension (all), PM-KISAN, LPG, Scholarship | Name/DOB mismatch across Aadhaar, bank and scheme records | Bank branch first; Aadhaar Seva Kendra if Aadhaar is wrong | **no** (sources disagree on the first office) | 2026-11-29 | [S_RBI](https://rbi.org.in/Scripts/NotificationUser.aspx?Id=12750&Mode=0), [S_RTIWIKI](https://righttoinformation.wiki/check-status/nsap-payment-stuck), [S_PRINT_RAJ](https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032) |
| `PEN_LIFE_CERT_NOT_RECORDED` | Pension (all) | Annual life certificate / verification not recorded | CSC/e-Mitra or Block office (state-specific) | **no** | 2026-11-29 | [S_RTIWIKI](https://righttoinformation.wiki/check-status/nsap-payment-stuck), [S_PRINT_RAJ](https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032) |
| `PEN_BIOMETRIC_FAIL_VERIFICATION` | Pension (all) | Verification blocked because fingerprint/face authentication fails | Block office (rural: BDO; urban: SDM) | **no** (sourced for Rajasthan only) | 2026-11-29 | [S_PRINT_RAJ](https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032), [S_WIRE_BIO](https://thewire.in/rights/no-match-rajasthans-push-for-facial-authentication-on-pensioners-leaves-many-behind) |
| `PEN_MARKED_DEAD_OR_MIGRATED` | Pension (all) | Wrongly marked deceased / migrated in records | Gram panchayat/ward, then Block office | **no** (sourced for Rajasthan only) | 2026-11-29 | [S_PRINT_RAJ](https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032) |
| `STATE_SIDE_BLOCK` | Pension (all), PM-KISAN, LPG, Scholarship | Systemic/state-side failure (software, budget or batch issue) | No bank visit: escalate to District Social Welfare Officer / CPGRAMS / state helpline | yes | 2026-11-29 | [S_101_ODISHA](https://101reporters.com/article/civic/Odishas_pension_disruption_leaves_elderly_beneficiaries_in_limbo) |
| `LPG_NOT_AUTHENTICATED` | LPG | Aadhaar biometric authentication for LPG not completed | LPG distributor (showroom or at refill delivery), or the OMC app (IndianOil ONE / HelloBPCL / HP PAY) | yes | 2026-11-29 | [S_LPG_PRINT](https://theprint.in/economy/lpg-subsidy-aadhaar-biometric-authentication-mandatory-for-subsidised-refills-from-oct-1/3047670/) |
| `LPG_AUTH_FAILING` | LPG | LPG Aadhaar authentication attempts failing (face/finger/mobile) | LPG distributor | **no** | 2026-11-29 | [S_LPG_GR](https://www.goodreturns.in/lw/wealth/companies/lpg-ekyc-deadline-passed-ekyc-failed-not-working-indane-hp-gas-bharat-gas-what-to-do-1528809.html) |
| `LPG_SUBSIDY_NOT_CREDITED` | LPG | Refill delivered but PAHAL subsidy not credited | Distributor first, then bank branch | yes | 2026-11-29 | [S_LPG_SHRIRAM](https://www.shriramfinance.in/articles/bbps/2026/how-to-check-your-bharat-gas-subsidy-status) |
| `LPG_CONNECTION_LOCKED` | LPG | LPG connection locked for incomplete eKYC | LPG distributor | **no** (reported locally, Chhattisgarh) | 2026-11-29 | [S_LPG_PATRIKA](https://www.patrika.com/en/dhamtari-news/chhattisgarh-lpg-ekyc-not-done-gas-connection-locked-dhamtari-20954892) |
| `PMK_EKYC_PENDING` | PM-KISAN | PM-KISAN eKYC pending | CSC / State Seva Kendra (biometric eKYC), or PM-KISAN app face authentication, or OTP eKYC on pmkisan.gov.in | yes | 2026-11-29 | [S_LS_PMK](https://eparlib.sansad.in/bitstream/123456789/2994453/1/AU2707_9wqkqP.pdf), [S_PMK_PORTAL](https://pmkisan.gov.in/), [S_PMK_EKYC_NOTE](https://pmkisan.gov.in/Documents/Note-on-Modes-and-processes-of-ekyc-13th-Nov-English.pdf) |
| `PMK_LAND_SEEDING_PENDING` | PM-KISAN | PM-KISAN land seeding pending | Tehsil/patwari or district agriculture office | yes (carried from 28 Nov; office not re-checked) | 2026-11-28 | [S_LS_PMK](https://eparlib.sansad.in/bitstream/123456789/2994453/1/AU2707_9wqkqP.pdf), [S_PMK_PORTAL](https://pmkisan.gov.in/) |
| `SCH_LINKED_NOT_SEEDED` | Scholarship | Account Aadhaar-linked but not DBT-seeded | Bank branch | **no** | 2026-11-29 | S_SIH25059 (secondary mirror, no public URL), [S_PFMS](https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf), [S_I4I](https://www.ideasforindia.in/topics/governance/consent-to-nothing-aadhaar-based-payment-systems-in-welfare.html) |
| `UNKNOWN_GENERAL_CHECK` | All | Cause unclear: questions to ask at the counter | Bank branch or CSC | yes | 2026-11-29 | [S_PFMS](https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf), [S_RBI](https://rbi.org.in/Scripts/NotificationUser.aspx?Id=12750&Mode=0) |

`UNKNOWN_GENERAL_CHECK` is the honest fallback. The app says *"Mujhe pakka nahi pata — yeh parchi CSC/bank par dikhaiye"*, and the slip lists the questions to ask at the counter.

### Printable form (`forms.yaml`)

| Form | Printed for | Pre-filled | Always blank (written by hand) | Verified | Sources |
|---|---|---|---|---|---|
| `npci_seeding_consent`: Aadhaar seeding consent for DBT (NPCI mapper), bilingual, A4 | `AADHAAR_NOT_SEEDED_NPCI`, `AADHAAR_MAPPED_OTHER_ACCOUNT` (with a "previous bank" line) | Scheme purpose, slip ref; bank, branch and previous bank only if the person said them | Name, account number, Aadhaar number, signature, date | **no**: no bank officer has looked at a printout yet | [S_NPCI_FAQ](https://npci.org.in/what-we-do/nach/faqs/customers) (cited; could not be opened by our 29 Nov automated check), [S_BANK_FORMS](https://www.indusind.com/content/dam/indusind-corporate/request-forms/English/consent-form-aadhaar-seeding.pdf) (IndusInd form, opened 29 Nov; layout matches) |

The form's footer says: *"Prepared from the NPCI Aadhaar seeding consent form format. If the branch prefers its own form, fill that one; this sheet has the same information. Guidance, not an official document."*

### Known outages (`outages.yaml`)

| Entry | State / scheme | Since | Status | Last checked | Sources |
|---|---|---|---|---|---|
| `OD_NSAP_TREASURY_2026`: NSAP pensions disrupted by a state DBT payment-platform integration (SNA-SPARSH / IFMS) | Odisha / pensions | 2026-04 | **resolved** | 2026-11-29 | [101Reporters, 9 Sep 2026](https://101reporters.com/article/civic/Odishas_pension_disruption_leaves_elderly_beneficiaries_in_limbo); [OrissaPOST, 10 Nov 2026](https://www.orissapost.com/?p=906164) (about 19 lakh beneficiaries' issues addressed; the rest attributed to individual e-KYC issues); [Outlook Money, 27 Sep 2026](https://www.outlookmoney.com/retirement/pension/odisha-pension-dues-2033-lakh-beneficiaries-to-get-pending-payments-by-october) |

Only an `active` entry checked within the last 30 days sends a person straight to "don't travel, escalate". The Odisha entry is marked resolved, so it does not override anything today. A village where everyone is still unpaid still reaches the state-side outcome through the question *"क्या गाँव में बाकी लोगों का पैसा भी रुका है?"* ("Has the money of other people in the village also stopped?"). The override mechanism is tested with a test-only injected outage (scenarios `G7_*`).

Helplines (`helplines.yaml`) are shown with *"(please confirm)"* when unverified and are never the main spoken step. Currently unverified: LPG 1800-2333-555 and NPCI `*99*99*1#`. All sources: `backend/app/data/sources.yaml`; research sources: `research/SOURCES.md`.

## 6. Privacy

- **No Aadhaar or account numbers are stored.** The app never asks for a full Aadhaar or account number, OTP, PIN or password. The server redacts these before any logging, LLM call or storage: 12-digit Aadhaar-like runs, 9–18-digit account-like runs, OTP/PIN followed by digits, and 10-digit mobile numbers. If someone starts saying one, the app interrupts: *"Poora number mat boliye, sirf aakhri 4 ank kaafi hain."*
- **The optional LLM gets no digits from sensitive numbers at all** (DECISIONS #59). At most the last 4 digits are kept on the session or slip, and they never leave the server.
- **No audio is stored.** Raw audio is never persisted. Sessions live in memory (or optional SQLite) with a 24-hour TTL. Logs are structured events with no transcripts.
- **Slips stay on your device** (IndexedDB), not on the server. The consent form's Aadhaar, account number, name and signature boxes are always blank.
- **Where speech goes.** In Chrome, the browser's Web Speech API sends audio to Google's speech service; that is how Chrome speech recognition works. **The tap-only path sends no audio anywhere.** The Sarvam path sends audio to Sarvam instead of Google. Sarvam's data-retention terms are not yet confirmed, so Sarvam speech-to-text is used only where Web Speech is unavailable (DECISIONS #38, #56). Real user audio is never sent to free tiers that train on data.
- A spoken consent line starts every session, and saying "Nahi" ends it.
- Every cause carries its source and last-verified date. Repo fixtures use obviously fake numbers only.

## 7. Limitations (honest)

- **No government API access.** We diagnose from what the person says or shows. We cannot see their real status.
- **Causes and procedures vary by state.** Rules carry sources and last-verified dates and say "confirm at the counter". 8 of the 16 specific causes are still unverified, and several pension offices are sourced for Rajasthan only.
- **We can't release money.** We shorten the path to the office that can.
- **Speech recognition on elderly, dialect and noisy audio is imperfect.** We mitigate it with confirm-back, read-back below 0.8 confidence, and picture tiles.
- **The consent form follows NPCI's format, but each bank has its own layout.** A branch may ask the person to fill its own form; the sheet still has all the information they need.
- **The outages list is curated by hand and can go out of date.** Entries older than 30 days never override the diagnosis.
- **Hindi + Hinglish are the tested languages.** **Kannada is built end to end** (DECISIONS #65–#67): Kannada voice input and output, prompts, causes, screens and a Kannada + English slip. It is machine-written and **awaiting review by a fluent Kannada speaker; all Kannada text is unverified until then.** Sources are listed in `docs/submission/sources_addendum.md`. Other languages are planned. Without a Sarvam key the Hindi voice is the browser's `speechSynthesis` voice, whose quality depends on the phone.
- **Keyless voice:** every fixed prompt, tile, cause line and slow practice clip is pre-recorded (534 Hindi + Kannada clips, Sarvam Bulbul, in `frontend/public/audio/`). Sentences built at runtime (the confirm summary) use the browser voice when no key is set.
- **Photo OCR (helpers) needs a Gemini key**; without it the button is hidden and the helper types or reads the status out.
- **Not built yet:** the offline Vosk profile, phone-call/IVR and WhatsApp follow-up (Round 3 plan in `docs/07`).
- **Changed since Round 1, on purpose:** Round 1 proposed four languages (Hindi, Tamil, Bengali, Marathi), automatic language detection and an offline mode. Our research showed the bigger risk was a wrong office, so Round 2 is pension-first with sourced rules, Hindi/Hinglish plus Kannada (with an offer to switch language when the person speaks another one), and an honest "don't travel, escalate" path. Offline speech is on the Round 3 plan.
- **Small-n evidence.** See §8 and `docs/submission/testing_results.md`.

## 8. Tests

```bash
cd backend && pytest -q                 # engine, knowledge, slip, API and scenario suite
python scripts/run_scenarios.py         # cause accuracy over backend/tests/scenarios.yaml → docs/submission/scenario_results.md
python scripts/validate_data.py         # schema + cross-reference checks on all YAML
docker compose up -d --build && (cd e2e && npm ci && npx playwright test)   # browser tests at 360×800 against the container
scripts/preflight.sh                    # fresh-clone hackathon gate check
```

Current results (working tree on 30 Nov 2026, no keys; **re-run at the final tag**). These are **demonstrated on scripted conversations written by our team, not on real users**:

| Check | Result |
|---|---|
| `pytest` | **1,070 passed, 0 failed** (30 Nov, commit `9be061a`, macOS + GitHub Actions CI) |
| Scenario suite: scenarios passing every check | **79/79** |
| Cause accuracy, all scenarios with an expected cause | **77/77** |
| Cause accuracy, golden flows G1–G7 by voice, by tiles only, and with simulated mishearing | **21/21** |
| Average user turns to the decision / to the slip (golden flows) | **3.4 / 4.4** (longest: tap-only G1, 6 to the decision and 7 to the slip) |
| `validate_data.py` | 17 cause entries (16 + fallback), 21 sources, 7 helplines, 1 form, 1 outage, 195 prompts: **0 errors** (3 warnings: two sources have no public URL) |
| Playwright e2e (Chromium, mobile 360×800) | **34/34 passed** (specs 01–11, 30 Nov, against the keyless Docker container): home, demo G1, tap-only G3, mic denied → tiles, network drop, refresh/resume, controls, spoken "dobara", sensitive-number redaction, "thinking" line |
| `scripts/preflight.sh` (fresh-clone gate) | **PASS** (30 Nov, commit `c61421c`): fresh clone, no `.env`, app on :3000, Playwright smoke, secret scan, `.env.example`, 18,668 lines of own code |
| Real-user tests | Not yet tested with real users. Testing with CSC helpers and pensioners is the first step of the pilot (protocol in docs/submission/testing_results.md). |

"Simulated mishearing" means scripted noisy transcripts (for example *"meri budapa pinshan tin mahine se nahi ai"*). It is not a measure of speech-recognition accuracy on real audio.

## 🗺️ Repository map

```text
├── backend/app/
│   ├── engine/        pure, deterministic: state machine, redaction, extraction, decide (no I/O)
│   ├── data/          causes.yaml (16 sourced causes) · lexicon · prompts · helplines · forms · outages
│   ├── slip/          bilingual Action Slip, bank consent form, complaint letter (WeasyPrint)
│   ├── providers/     STT / TTS / LLM adapters: browser · Sarvam · Gemini · none
│   └── api/           FastAPI routes: session, turn, slip, providers, stats
├── frontend/src/      React PWA: server-driven screens, voice controller, i18n (hi / en / kn)
├── frontend/public/audio/   534 pre-recorded Hindi + Kannada clips
├── e2e/               Playwright tests at 360×800 against the Docker container
├── scripts/           preflight gate, scenario runner, data validator, clip renderer
├── shared/brand.json  the only place the product name lives
└── docs/              specs, DECISIONS.md, submission kit, pitch deck PDF
```

## 9. Team

**Team RE:SET**: Kanishka Mangal, Sarvagya Sharma, Raghav Sharma.

Built during the **Scaler × Wispr Flow "Build for Bharat / India Runs on Voice" hackathon (27–30 Nov 2026)**, Round 2, theme *Public infrastructure and civic services*. Specs: `docs/`. Decision log: `docs/DECISIONS.md`. Research sources: `research/SOURCES.md`. Licence: Apache-2.0 (`LICENSE`).

---

## 🛣️ What’s next (Round 3)

| | |
|---|---|
| 📞 **Phone line** | Call or missed call → callback; the person speaks and hears the answer — same engine, for feature phones |
| 💬 **WhatsApp** | The slip and a voice note sent after the conversation |
| 🔁 **7-day follow-up call** | With separate consent: *was it fixed, and in how many trips?* |
| 🏢 **Pilot** | One block, its CSCs and bank BC points, 60 days — measuring trips to resolution |

**Our ask:** one bank or BC network, one CSC cluster and one district administration willing to track outcomes with us.

<p align="center"><br><b>Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do.</b><br><i>Spoken in your language, printed in theirs.</i><br><br><sub>Made with care by Team RE:SET — Kanishka Mangal · Sarvagya Sharma · Raghav Sharma</sub></p>
