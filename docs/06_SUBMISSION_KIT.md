# 06 — Submission Kit: README, Deck, Video, User Testing

## 1. README.md (repo root): required sections
1. **One-liner + positioning line.**
2. **Quick start:**
   ```bash
   git clone <repo> && cd <repo>
   docker compose up --build
   # open http://localhost:3000 — works with NO keys (Demo Mode + browser speech in Chrome)
   ```
3. **How to try it:** tap Demo → "Pension stopped" (G1); or press the mic in Chrome and speak Hindi: "Meri budhapa pension teen mahine se nahi aayi."
4. **Optional keys** (`.env.example`): `SARVAM_API_KEY` (better Hindi/Hinglish STT/TTS + LLM extraction), `GEMINI_API_KEY` (alternative LLM). Without keys: "key not set" + browser/demo fallback.
5. **How it works:** diagram from docs/03 §1; "The AI listens and reads; the rules decide."
6. **Causes covered** (table from causes.yaml: id, scheme, verified) + **the printable forms** (forms.yaml) and the known-outages list (outages.yaml), each with its sources.
7. **Privacy:** no Aadhaar/account numbers stored; redaction; no audio stored.
8. **Limitations** (spec §15).
9. **Tests:** `pytest`, scenario accuracy.
10. **Team RE:SET** + "Built during the Scaler × Wispr Flow Build for Bharat hackathon (27–30 Nov 2026)". Sources → `research/SOURCES.md`.

## 2. Pitch deck (PDF, ≤30 pages, ≤10 MB): **only text is read, so write it all out in sentences**

Suggested 14 slides. Every number gets an inline source in words.

1. **Title:** {productName}: "Find out why your government money stopped — and exactly what to say at the counter. By voice, in Hindi." Team RE:SET. Theme: Public infrastructure & civic services.
2. **The problem in one story:** Kamla Devi, 68: pension stopped, three trips, an English SMS, the fingerprint wouldn't scan. (Composite persona; say so.)
3. **The problem at scale (text):**
   - NSAP serves 3.09 crore pensioners (PIB, Nov 2025).
   - In a 13,166-farmer survey, 34% of PM-KISAN beneficiaries missed at least one instalment, 55% didn't know why, and 89% didn't know the grievance number (MicroSave).
   - 30.18 lakh PM-KISAN farmers' Aadhaar was not seeded to their bank (Lok Sabha, Feb 2026).
   - Rajasthan cancelled 13.54 lakh pensions amid eKYC failures; pensioner face authentication succeeded only 69% of the time (ThePrint 2024; The Wire 2026).
   - From 1 Oct 2026, subsidised LPG needs biometric Aadhaar authentication; about 3 crore consumers weren't authenticated by mid-September (ThePrint/PTI; our arithmetic).
   - Pension issues were the largest category of serviceable calls to elder helpline 14567 (PTI 2022).
4. **Why it happens:**
   - The status lives in English, OTP-gated portals.
   - The fix lives at a different office.
   - Nobody tells the citizen which office or what to say (CGA PFMS remedies; Ideas for India).
5. **Why voice:**
   - Users are elderly and low-literacy; the input is a story.
   - Speaking takes seconds; forms are impossible.
   - The output is paper for the clerk: "spoken in your language, printed in theirs".
6. **Solution: how it works:** speak → confirm → ≤3 questions → cause → spoken explanation → bilingual Action Slip (office, exact sentence, documents, helpline, escalation). Helper mode for CSC/BC/relatives.
   - **"Practice what to say":** the app speaks the counter sentence slowly, phrase by phrase, so the person can rehearse it before facing the clerk.
   - **The form the bank actually needs:** for Aadhaar-seeding problems, the app also prints the Aadhaar seeding consent form in NPCI's format, pre-filled except the Aadhaar and account numbers, which the person writes by hand. NPCI's customer FAQ says the bank seeds the mapper on the basis of this form, submitted in person at the branch.
   - **"Don't travel" when it isn't your fault:** a sourced list of known state payment outages (e.g. Odisha's 2026 pension disruption) sends affected people straight to escalation instead of the bank.
7. **What's under the hood:**
   - The AI listens and reads; deterministic, sourced rules decide (FormBharo evidence: ASR errors cut LLM form accuracy by up to 41 points).
   - Works with no keys; Sarvam/Gemini are enhancements.
   - Privacy by design.
8. **Who it's for and how many (market):**
   - **Primary:** 3.09 cr NSAP pensioners (plus state pension schemes).
   - **Also:** PM-KISAN beneficiaries; ~3 cr unauthenticated LPG consumers; scholarship students.
   - **Channel users:** 5 lakh+ CSCs onboarded for PM-KISAN (PIB Nov 2025), bank BC agents, NGOs.
   - Say clearly what is potential reach vs a serviceable first market (e.g. one district's pensioners + LPG households).
9. **Competitors and why we're different:** the table from docs/01 §7, in prose. "Each department builds a bot for its own system; nobody owns 'which other office, what to say'." Name these explicitly:
   - **QuickLink-DBT** (Smart India Hackathon 2025 grand-finale runner-up, per its own GitHub README): a Twilio IVR + WhatsApp demo that explains Aadhaar-linked vs DBT-seeded accounts for scholarships; its DigiLocker login is a dummy and it is not deployed. Our difference: cross-scheme diagnosis (pension, LPG, PM-KISAN), the printed slip and form, and helper mode.
   - **Jugalbandi (AI4Bharat/Microsoft) and myScheme:** scheme information and eligibility discovery, not diagnosis of a payment that already stopped.
   - **Kisan e-Mitra, fairly:** an October 2026 OAJMR study notes that its published query counts measure activity, and that "resolved" may be an internal interaction category rather than a verified welfare outcome. The authors don't say it has failed; they say the public record isn't enough to infer outcomes. That's why we measure trips to resolution, not queries.
10. **What it depends on and the risks (required):**

    | Dependency | Cost | If it gets costly or stops |
    |---|---|---|
    | Browser speech (Chrome) | Free | Pre-recorded prompts + tiles; Sarvam |
    | Sarvam STT ₹0.49/min, TTS ₹2/1K chars, LLM ₹10/₹25 per M tokens | ≈₹4.1 per conversation all-Sarvam (≈₹4,093/1,000) | Fall back to browser speech + lexicon; offline Vosk/Piper |
    | Gemini 3.5 Flash-Lite (optional) | ≈$1.26 per 1,000 conversations with browser speech | Lexicon extractor |
    | Government rules/procedures | Free, but they change | Sources + last-verified dates; operator corrections; "confirm at counter" |
    | No government API | — | Status-optional design; partnerships later |

    Sarvam had a ~3h outage on 26 Mar 2026 (third-party monitor), so keyless fallbacks are mandatory.
11. **Evidence we tested it (real users):**
    - n testers, unaided completion %, median time to slip.
    - Expert (bank/BC/CSC) agreement % on slips.
    - Scenario suite N/N correct.
    - 2–3 anonymised quotes.
    - Numbers come from the app's anonymous stats page (F29) and `docs/submission/scenario_results.md`.
    - **Label these as demonstrated (measured by us, small n).**
12. **Impact and how we'll measure it:**
    - KPIs: correct-next-step rate; trips to resolution; time to slip; clerk comprehension.
    - Pilot design: 1 block, CSCs + BC points, 60 days, ref-ID tracking.
    - Keep potential vs expected vs demonstrated separate.
13. **Launch plan:**
    1. **Helpers first:** campus NSS/volunteers, CSC VLEs, BC agents, NGOs (CSA Kisan Mitra helpline, LibTech/MKSS, Haqdarshak agents).
    2. **Channels:** WhatsApp-shared slips spread peer to peer; elder helpline / panchayat referrals.
    3. **Pilot:** one district, measure trips to resolution.
    4. **Scale:** IVR/missed-call line for feature phones; state social welfare departments (e.g. UP's Kalyan Sathi 14568 as a partner channel); more schemes (PMAY-G instalments, ration eKYC, migrant wage claims).
    5. **Business model (assumptions, label them as such):**
       - **Banks and BC networks** pay per resolved DBT case: every fixed seeding or KYC problem is a retained customer and fewer repeat counter visits.
       - **CSCs and assisted-access networks (Haqdarshak-type agents)** pay a monthly subscription for helper mode, with a per-case fee they can charge citizens as they already do for other services.
       - **State social welfare departments** license anonymised, aggregated "where are payments failing, and why" data by block and cause (no personal data).
       - Free forever for the citizen.
14. **Round 3 roadmap + ask:** phone call + missed-call callback, WhatsApp slip and voice note, and a **7-day follow-up call** that records whether the problem was fixed (docs/07); operator dashboard with outcomes; more languages (Kannada first if the finale and testers are in Bengaluru); more schemes, including the **VB-G RAM G (ex-MGNREGA) worker-count drop**: LibTech reports a net drop of 67,58,121 workers (about 2.5%) between 29 Jun and 14 Jul 2026 and says the reason for each worker leaving the count is not established. Say "net drop", never "deleted". What we need: pilot partners (a bank/BC network, a CSC cluster, one district).

**Honesty lines to include:** we can't see government data or release money; procedures vary by state; small-n testing; the consent form follows NPCI's format but a branch may ask for its own; the business model is untested.

**Sources for the new deck points:** NPCI customer FAQ https://npci.org.in/what-we-do/nach/faqs/customers · QuickLink-DBT https://github.com/MeGaurav4/QuickLink-DBT/blob/main/README.md · OAJMR, Oct 2026 https://oajmr.com/October2026/v2i1002.pdf · LibTech VB-G RAM G briefing https://libtech.in/wp-content/uploads/2026/07/VB-G_RAM_G_Worker_deletions_Jun29-Jul14_15July2026.pdf · Jugalbandi https://www.hindustantimes.com/technology/jugalbandi-microsoft-ai-chatbot-features-open-source-language-technology-news-ai4bharat-project-101685111840575.html · myScheme https://www.myscheme.gov.in/faqs

**Do not use in the deck:** the label "NPCI Circular 268" (unconfirmed), the "68.8% missed facial eKYC" figure (not in the LibTech source), or "clerks can legally refuse your slip".

## 3. Demo video script (≤3:00; YouTube unlisted)
| Time | Shot | Voice-over / on screen |
|---|---|---|
| 0:00–0:20 | Elderly hands, passbook, a bank queue (own footage or simple graphics; no real faces without consent) | "3 crore pensioners. When the money stops, nobody tells them why." Text: 55% don't know why; 89% don't know whom to call. |
| 0:20–0:35 | App Home on a phone | "{productName}: speak your problem in Hindi. That's it." |
| 0:35–1:35 | **Live G1** on a real phone (Chrome): a tester or teammate speaks "Meri budhapa pension teen mahine se nahi aayi" → confirm → 3 tile/voice answers → spoken explanation | Captions in English. Show the mic states. Show the sensitive-number interruption briefly (5 s). |
| 1:35–2:00 | Slip on screen → PDF → printed slip handed across a table; 3 s of "Practice what to say" playing; (if built) the pre-filled bank form next to the slip | "Spoken in your language, printed in theirs." Highlight office / exact sentence / documents / the form the bank needs. |
| 2:00–2:20 | Quick G3 (LPG) and G2 (state-side: "don't travel, escalate"); 2 s of the "Why this answer?" panel | Shows breadth, honesty and that rules (with sources) decide. |
| 2:20–2:40 | Testing montage + numbers | "We tested with n people: x finished unaided; a bank agent agreed with y/z slips." |
| 2:40–3:00 | Architecture one-liner + no-keys Docker + roadmap | "Works without API keys. Rules with sources decide. Next: IVR for feature phones." End card. |

Record at 1080p, clear audio, captions burned in. Keep under 2:55.

## 4. User-testing protocol (Sunday evening)
**Consent script (read aloud, Hindi):** "Hum ek app test kar rahe hain jo sarkari paise ki dikkat samjhati hai. Aapka naam, Aadhaar ya bank number nahi lenge. Aap kabhi bhi ruk sakte hain. Kya hum aapki awaaz/haath ka video le sakte hain? (Haan/Nahi)". Record yes/no.

**Case cards** (read aloud to the tester; they role-play OR use their real situation if they want):
1. LPG: "Since October the cylinder costs the full price."
2. Pension: "Mother's pension stopped 3 months ago; the e-Mitra fingerprint failed."
3. Pension: "Pension shows in the passbook but the bank won't let her withdraw; they said KYC."
4. Pension: "Everyone in the village hasn't got their pension for 2 months."
5. Real case (if any).

**Measure per tester:** finished unaided (Y/N); number of turns; time to slip; where they got stuck; would the slip help (1–5); quote.
**Expert check:** a bank/BC/CSC person reads 5–10 slips: "Would you act on this? What would you change?" → agreement %. Also show them the printed consent form: "Would your branch accept this, or ask for its own form?" → record the answer (it decides `verified` in forms.yaml).
**Language:** if the testers (or the Round 3 venue, Bengaluru) speak Kannada rather than Hindi, note it; it decides whether Kannada is the one extra language (spec F19).
**Baseline (optional):** "Without the app, what would you do first?" Record whether the answer is the right office.

**Results table (paste into deck slide 11):**
| Tester (anon) | Case | Unaided | Turns | Time | Correct office? | Helpful (1–5) | Note |
|---|---|---|---|---|---|---|---|

**Judge Q&A prep:** `docs/submission/judge_qa.md` (written by pitch-writer, docs/09 §4.11): the 15 hardest questions with 2–3 sentence answers. Rehearse them before Round 3.

## 5. Final submission checklist (Mon 19:00)
- [ ] Repo public; latest commit tagged; README complete; `.env.example`; no secrets
- [ ] A friend's fresh clone runs `docker compose up` → app on :3000 without `.env`
- [ ] YouTube link (unlisted/public), ≤3:00, plays logged out
- [ ] Deck PDF ≤30 pages, ≤10 MB, all key points as text
- [ ] Optional live link works on mobile Chrome
- [ ] `scripts/preflight.sh` green on a fresh clone; final gatekeeper review all PASS
- [ ] Submit; watch for the auto-check email (~1 min); fix and resubmit if it bounces to draft
