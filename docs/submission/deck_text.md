<!--
  Deck text (source for the PDF). Judges read only the text, so every key point is a full sentence.
  One "## Slide" = one page. Target: 14 pages + 1 sources page (≤30 pages, ≤10 MB).
  Product name is a placeholder from shared/brand.json ("Haq Saathi" today).
  Evidence labels: POTENTIAL = size of the problem / reach (public sources).
                   EXPECTED  = what we predict, untested (assumptions).
                   DEMONSTRATED = measured by us (scenario suite, e2e, user tests; small n).
  Placeholders [[TESTING: ...]] must be filled from docs/submission/testing_results.md and /api/stats
  after the user tests. Never fill them with guesses. Each placeholder has an "If no tests:" line to use instead.
  Export: A4 portrait, body text about 12 pt, one "## Slide" per page (page break before each). Longest slide is
  about 370 words (an A4 page at 12 pt holds roughly 500), so each slide fits one page: 15 pages in total. Do NOT export as 16:9 slides at 18 pt+
  (the longer slides would spill onto 2–3 pages each).
-->

## Slide 1: Haq Saathi (हक़ साथी)

**Find out why your government money stopped, and exactly what to say at the counter. By voice, in Hindi.**

Haq Saathi is a voice-first web app for pensioners, farmers and poor households whose welfare payment has stopped or never started. The person tells their story in Hindi or Hinglish. The app asks at most three short questions and uses sourced rules to find the likely cause. It then prints a slip in Hindi and English that tells the clerk what to do.

Our line is: **"Spoken in your language, printed in theirs."**

Team RE:SET: Kanishka Mangal, Sarvagya Sharma, Raghav Sharma.
Theme: Public infrastructure and civic services. Scaler × Wispr Flow "Build for Bharat", Round 2.

---

## Slide 2: The problem in one story

This is a composite persona, built from the reports cited on the next slide, not a real person.

Kamla Devi is 68 and lives in a village. Her old-age pension stopped three months ago. She has made three trips: to the bank, to the e-Mitra kiosk and back to the bank. At the kiosk her fingerprint would not scan. The only message she got was an English SMS she cannot read. Nobody told her which office can fix the problem, or what she should ask for when she gets there.

Her problem is not that she is ineligible. Her problem is that the fix sits at a different office from the one she keeps visiting, and nobody tells her which one.

---

## Slide 3: The problem at scale (POTENTIAL)

- **3.09 crore people** receive pensions under the National Social Assistance Programme, 2.21 crore of them under the old-age scheme, according to a PIB backgrounder from November 2025.
- In a MicroSave Consulting survey of 13,166 PM-KISAN farmers in 20 states (about 2022):
  - 34% had missed at least one instalment;
  - 55% did not know why (the survey does not state the denominator);
  - 89% did not know the grievance toll-free number.
- **30,18,361 PM-KISAN farmers** had Aadhaar not seeded to their bank account as of 6 February 2026, according to a Lok Sabha reply reported by Global Agriculture.
- In Rajasthan, 13.54 lakh of 90.98 lakh pensions were cancelled amid eKYC failures. The reported causes included people wrongly marked dead, failed fingerprints and mismatched names (ThePrint, 8 November 2024).
- Pensioner face authentication in Rajasthan succeeded only 69.11% of the time between January and April 2025, according to The Wire (6 January 2026). Our 29 November re-check could not load the article body, so this figure is cited as reported.
- From 1 October 2026, subsidised LPG refills need biometric Aadhaar authentication. By 19 September, 27.43 crore consumers (89.9%) had done it (ThePrint/PTI). By our own arithmetic, that leaves about 3 crore who had not.
- Pension issues were the largest category of serviceable calls to the national elder helpline 14567: 22,430 of 79,051 calls, about 28%, up to about May 2022 (PTI via Telangana Today).

---

## Slide 4: Why it happens

- **The status is in English and behind OTP-gated portals.** A typical status reads "UID is Disable for DBT" or "Aadhaar Number is not seeded in NPCI", which means nothing to an elderly pensioner.
- **The fix is at a different office.** The government's own PFMS rejection-remedies document (Controller General of Accounts) shows that each rejection reason belongs to a different office:
  - "not seeded in NPCI": the beneficiary's bank branch must seed Aadhaar and update the NPCI mapper;
  - "account closed" or "invalid IFSC": the scheme department needs a valid account;
  - pending KYC: the bank branch.
- **Nobody tells the citizen which office, or what to say.** Ideas for India (2019) documents that even bankers confuse Aadhaar "seeding" with NPCI "mapping". It also shows that customers have no way to find out which account their Aadhaar is mapped to.
- The result is repeated wasted trips, lost wages and people who simply give up.

---

## Slide 5: Why voice

- **The users are elderly and often cannot read.** They cannot type an Aadhaar number into a portal or understand "DBT failure", but every one of them can tell their story.
- **The input is a story, not a form.** "Meri budhapa pension teen mahine se nahi aayi" takes five seconds to say. Turning that into the right portal, the right menu and the right status code is impossible for this user.
- **Questions work better spoken.** The app asks one short spoken question at a time ("Has everyone in the village stopped getting it too?"), and every answer can also be a tap on a picture tile.
- **The output is paper for the clerk.** The person speaks Hindi. The bank clerk needs precise English banking terms: "seed my Aadhaar and enable it for DBT on the NPCI mapper". The slip carries both. This is what we mean by "spoken in your language, printed in theirs".

---

## Slide 6: The solution, step by step

1. **Speak.** The person, or a helper, tells the problem in Hindi or Hinglish. Typing and tiles also work.
2. **Confirm.** The app reads back what it understood, for example "Your old-age pension hasn't come for three months. Is that right?". It reads back any fact it is less than 80% sure of.
3. **At most three questions,** chosen so that each one rules out the most causes. Each can be answered by voice or by tapping a picture.
4. **Cause.** Deterministic rules pick the likely cause from 16 sourced causes, or fall back honestly and say "I'm not sure; show this slip at the CSC or bank".
5. **Spoken explanation** in Hindi, with the office, the documents and the source on screen.
6. **Bilingual Action Slip** (A5 PDF or image): which office, the exact sentence to say, the documents to carry, the helpline, a reference ID with a QR code. For state-side and unclear cases it adds a complaint draft for escalation.

Three features matter most at the counter:

- **"Practice what to say":** the app speaks the counter sentence slowly, phrase by phrase, so the person can rehearse it before facing the clerk.
- **The form the bank actually processes:** for Aadhaar-seeding problems, the app also prints an Aadhaar seeding consent form in NPCI's format, pre-filled except the Aadhaar and account numbers, which the person writes by hand. The PFMS remedy tells the beneficiary to ask their branch to seed Aadhaar and update the NPCI mapper. Our form's layout matches a bank's published consent form (IndusInd, opened 29 November). NPCI's customer FAQ is also cited, but our automated check could not open it.
- **"Don't travel" when it isn't your fault:** if everyone in the village is affected, or a known state payment outage matches, the app says not to go to the bank and prepares a complaint draft instead. Odisha's April–June 2026 NSAP disruption (101Reporters, 9 September 2026) is the example. Our outages list now marks it resolved (OrissaPOST, 10 November), so today a still-unpaid village reaches this outcome through the "others affected" question.

**Helper mode** lets a relative, CSC operator or bank agent run the app for someone else, and type or read out a status message.

---

## Slide 7: What's under the hood

- **The AI listens and reads; deterministic, sourced rules decide.** When an API key is set, a language model only turns speech into structured facts (scheme, symptom, since when). The cause, office, documents and counter sentence always come from our rule table, and the AI never invents them. Evidence for this design comes from ARMMAN's FormBharo preprint (arXiv, August 2026), which reports that real speech-recognition errors cut LLM form-filling accuracy by up to about 41 points.
- **Every rule carries its source and a last-verified date.** We have 16 specific causes plus an honest fallback. 8 of the 16 are flagged verified, meaning a cited source was opened and supports the office and the ask (one was carried from an earlier check). The other 8 are shown on screen and on the slip with "please confirm at the counter".
- **A "Why this answer?" panel** shows the facts used, the rule that matched (with its source) and the causes that were ruled out.
- **It works with no API keys.** In Chrome it uses the browser's own Hindi speech recognition and voice, and a keyword-based extractor. Sarvam (speech and language models) and Gemini are optional upgrades. A judge can run `docker compose up` with no keys and use the whole product.
- **It never reaches a dead end.** Every step works by voice or by picture tiles. Spoken commands ("dobara", "wapas", "shuru se") repeat, go back or start over.
- **Privacy by design:**
  - full Aadhaar, account, OTP and phone numbers are redacted on the server before anything is logged, stored or sent to a model;
  - no audio is stored;
  - slips are saved only on the person's own phone.

---

## Slide 8: Who it's for and how many

**Primary users (POTENTIAL):** the 3.09 crore NSAP pensioners (PIB, November 2025), plus beneficiaries of state pension schemes, who are not counted here.

**Also served by the same engine (POTENTIAL):**
- PM-KISAN farmers with payment problems (for example the 30.18 lakh with unseeded Aadhaar, Lok Sabha via Global Agriculture);
- the roughly 3 crore LPG consumers not yet authenticated in September 2026 (our arithmetic from ThePrint/PTI figures);
- scholarship students whose accounts are Aadhaar-linked but not DBT-seeded.

**Channel users (POTENTIAL):**
- the more than 5 lakh Common Service Centres onboarded for PM-KISAN (PIB backgrounder, November 2025);
- bank business-correspondent agents;
- NGO field workers, who answer these questions every day and receive a structured case instead of a confused story.

**Serviceable first market (EXPECTED, not yet measured):** one district's pensioners and LPG households, reached through that district's CSCs and bank BC points. These large numbers show the size of the problem, not users we have. We have no users yet beyond our test sessions.

---

## Slide 9: Competitors, and why we're different

Each department builds a bot for its own system, and nobody owns the question "which other office, and what to say".

- **Kisan e-Mitra** (government, 2023): a PM-KISAN voice and text chatbot in 11 languages that can give a farmer their own payment status (Wadhwani AI; PIB reports about 20,000 queries a day, July 2025). It covers PM-KISAN only, and it has the per-farmer data access we don't have, so we complement it rather than compete. An October 2026 OAJMR study notes that its published query counts measure activity, and that "resolved" may be an internal interaction category rather than a verified welfare outcome. The authors do not say it has failed. They say the public record is not enough to infer outcomes. That is why we plan to measure trips to resolution, not queries.
- **QuickLink-DBT** (Smart India Hackathon 2025 grand-finale runner-up, according to its own GitHub README): a Twilio IVR and WhatsApp demo that explains Aadhaar-linked versus DBT-seeded accounts for scholarships. Its DigiLocker login is a dummy, and it is not deployed. We differ by diagnosing across schemes (pension, LPG, PM-KISAN, scholarship), printing the slip and the bank form, and offering helper mode.
- **Jugalbandi (AI4Bharat with Microsoft) and myScheme:** scheme information and eligibility discovery, not diagnosis of a payment that already stopped.
- **Samadhan Didi** (DARPG, May 2026) files CPGRAMS grievances by voice but does not diagnose. **PFRDA Pension Sahayak** (June 2026) covers NPS and APY, not NSAP social pensions. **UP Kalyan Sathi 14568** is a human helpline for Uttar Pradesh only.
- **HaqSetu** (a hackathon project, June 2026) is a text-based rejection check with a printable plan; it is a prototype, and it is text only. **The UIDAI and Sarvam voice agent** (March 2026) guides people through one step, the Jeevan Pramaan life certificate, by phone; it does not diagnose across schemes.
- **Status portals (PFMS, NPCI, PM-KISAN)** show English status flags behind OTPs and give no remedy. **Haqdarshak** helps people discover and apply for schemes through agents, not fix stuck payments.

---

## Slide 10: What it depends on, and the risks

| Dependency | Cost | If it gets costly or stops |
|---|---|---|
| Browser speech (Chrome Web Speech, `speechSynthesis`) | Free | Picture tiles always work; Sarvam path where a key is set |
| Sarvam: speech-to-text ₹0.49 per minute, text-to-speech ₹2 per 1,000 characters, LLM ₹10 / ₹25 per million input / output tokens (Sarvam pricing page, read 28 Nov 2026) | EXPECTED (our estimate): about ₹4.1 per conversation if everything uses Sarvam, about ₹4,093 per 1,000 conversations | Fall back to browser speech and the keyword extractor; the rules don't change |
| Gemini 3.5 Flash-Lite (optional backup extractor and helper photo OCR) | EXPECTED: low cost per conversation; our earlier $1.26 per 1,000 estimate was for 2.5 Flash-Lite, which new keys can no longer use, so it needs re-pricing | Keyword extractor; photo button hidden |
| Government rules and procedures | Free, but they change and vary by state | Sources and last-verified dates on every rule; operator corrections; "confirm at the counter" |
| No government API | None | Status-optional design: the spoken story alone gives a useful slip; partnerships later |

Sarvam had an outage of about three hours across all its APIs on 26 March 2026, according to a third-party monitor (isdown.app). This is why every keyed feature has a keyless fallback, and why the whole product runs with no keys at all.

The cost estimates are our arithmetic from the vendors' published prices, for a typical conversation of about two minutes of speech. They are not measured bills.

---

## Slide 11: Evidence we tested it (DEMONSTRATED, small n)

**Real users** (filled from our user tests and the app's anonymous stats page):
- `[[TESTING: n testers]]` people tested it; `[[TESTING: x of n]]` finished unaided.
- Median time from first word to slip: `[[TESTING: median time to slip, from /api/stats by tester tag]]`.
- `[[TESTING: y of z]]` testers' first office was correct.
- A bank, BC or CSC person read `[[TESTING: z]]` slips and agreed with `[[TESTING: y]]` of them. On the bank form they said: `[[TESTING: expert verdict on the consent form]]`.
- Quotes (anonymised, real, with consent): `[[TESTING: 2–3 verbatim quotes, or delete this line]]`.
- *If no tests:* replace the five lines above with: "We have not yet tested with real users. Testing with CSC helpers and pensioners is the first step of the pilot, and we will report the numbers above from the app's stats page."

**Our scenario suite** (scripted conversations written by our team, run through the real rule engine with no keys, 30 November 2026):
- 79 of 79 scenarios pass every check. Cause accuracy is 77 of 77.
- The seven golden flows pass 21 of 21 times: by voice, by tiles only, and with simulated mishearing (scripted noisy transcripts).
- The golden flows reach a decision in 3.4 user turns on average and the slip in 4.4. The longest, tap-only G1, takes 6 turns to the decision and 7 to the slip.
- All 1,056 automated backend tests pass, and 34 of 34 browser tests pass at phone size.
- The browser tests cover microphone denied, network drop, page refresh, spoken controls and sensitive-number redaction.

The scenario numbers show the rules behave as designed on cases we wrote. They are not a measure of real-world accuracy.

---

## Slide 12: Impact, and how we'll measure it

**What we expect (EXPECTED, untested):** one trip to the right counter instead of several, with the right documents and the right sentence. When the failure is on the state's side, no wasted trip at all.

**KPIs we will track:**
- **correct-next-step rate:** does the office on the slip turn out to be the office that fixed it?
- **trips to resolution;**
- **time to slip;**
- **clerk comprehension:** did the clerk act on the slip without asking the person to explain?

**Pilot design:** one block, its CSCs and bank BC points, 60 days. Each slip carries a reference ID, so we can follow up on whether the payment was restored and in how many trips.

**Keeping the claims separate:**
- POTENTIAL is the size of the problem (slide 3).
- EXPECTED is the pilot targets above, which are assumptions until measured.
- DEMONSTRATED is only what slide 11 shows, from our scenario suite and our small user test.

---

## Slide 13: Launch plan

1. **Helpers first.** We start with people who already help: campus NSS volunteers, CSC village-level entrepreneurs, bank BC agents and NGO field workers (for example the CSA Kisan Mitra helpline, LibTech and MKSS, and Haqdarshak agents). Helper mode is built for them.
2. **Channels.** Slips shared on WhatsApp spread peer to peer. The elder helpline and panchayats can refer callers.
3. **Pilot.** One district, measuring trips to resolution.
4. **Scale.** An IVR and missed-call line for feature phones. State social welfare departments as partners (for example UP's Kalyan Sathi 14568 as a channel). More schemes: PMAY-G instalments, ration eKYC, migrant wage claims.
5. **Business model.** These are assumptions, and none of them has been tested:
   - **Banks and BC networks** pay per resolved DBT case. Every fixed seeding or KYC problem is a retained customer and fewer repeat counter visits.
   - **CSCs and assisted-access networks (Haqdarshak-type agents)** pay a monthly subscription for helper mode. They can charge citizens a per-case fee, as they already do for other services.
   - **State social welfare departments** license anonymised, aggregated "where are payments failing, and why" data by block and cause. No personal data is shared.
   - The app stays free for the citizen, always.

---

## Slide 14: What's built, what's next, and our ask

**Built and working today, with no keys** (our feature audit, docs/submission/feature_audit.md):
- the Hindi and Hinglish voice conversation and the tap-only path;
- the rule engine with 16 sourced causes plus a fallback;
- the slip (PDF and image), the bank consent form and the complaint draft;
- helper mode with status-text decoding, the "Why this answer?" panel, saved slips, the stats page and the judge demo;
- studio-quality pre-recorded Hindi and Kannada voice (534 clips), so the app speaks well with no keys;
- "Practice what to say", slowed down and phrase by phrase;
- an offer to switch language when the person answers in another one;
- photo reading of a status SMS or passbook for helpers (needs a Gemini key).

**Kannada is built end to end:** voice in and out, screens, engine, a Kannada + English slip and form, and a Kannada demo. It is machine-written and is waiting for review by a fluent Kannada speaker, so the app labels it "not yet reviewed".

**Partly built:**
- Sentences built at runtime (the confirm summary) use the phone's browser voice when no key is set; every fixed line is pre-recorded.
- The app shell is cached, but it still needs the server.

**Changed since Round 1, on purpose:** Round 1 proposed four languages, automatic language detection and an offline mode. Research showed the bigger risk was sending people to the wrong office, so Round 2 is pension-first with sourced rules, Hindi/Hinglish plus Kannada, a language-switch offer, and a "don't travel, escalate" path. Offline speech moves to Round 3.

**Round 3 roadmap (not built):**
- **A phone channel:** a call or missed call, then a callback in which the person speaks and hears the answer, using the same engine.
- The slip and a voice note sent on WhatsApp.
- **A 7-day follow-up call,** with separate consent, that records whether the problem was fixed.
- Offline speech, and an operator dashboard with outcomes.
- Kannada testing with Kannada-speaking users in Bengaluru.
- More schemes, including the **VB-G RAM G (ex-MGNREGA) worker-count drop**. LibTech reports a net drop of 67,58,121 workers (about 2.5%) between 29 June and 14 July 2026, and says the reason each worker left the count is not established.

**What we need:** pilot partners, meaning one bank or BC network, one CSC cluster, and one district administration willing to track outcomes with us.

**What we can't do, said plainly:**
- We cannot see government data or release money.
- Procedures vary by state, and 8 of our 16 specific causes still say "confirm at the counter".
- Our user testing is small-n.
- The consent form follows NPCI's format, but a branch may ask for its own form.
- The business model is untested.

---

## Sources (named inline above; full list in research/SOURCES.md, docs/submission/sources_addendum.md and backend/app/data/sources.yaml)

- PIB backgrounder on NSAP, November 2025: static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc2025117686801.pdf
- MicroSave Consulting, "Challenges in the PM Kisan program" (n=13,166), about August 2022: microsave.net/wp-content/uploads/2022/08/SI25_PM-Kisan_Challenges.pdf
- Lok Sabha reply via Global Agriculture, 12 February 2026 (30,18,361 unseeded)
- ThePrint, 8 November 2024 (Rajasthan 13.54 lakh pensions cancelled)
- The Wire, 6 January 2026 (Rajasthan face authentication 69.11%)
- ThePrint/PTI, 19 September 2026 (LPG biometric authentication from 1 October 2026; 27.43 crore, 89.9%)
- PTI via Telangana Today, 8 May 2022 (elder helpline 14567: 22,430 of 79,051 serviceable calls)
- CGA, PFMS Validation/Payment Rejection Remedies: gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf
- Ideas for India, 23 August 2019, "Consent to nothing"
- IndusInd Bank Aadhaar seeding consent form (layout reference); NPCI NACH customer FAQ: npci.org.in/what-we-do/nach/faqs/customers
- 101Reporters, 9 September 2026 (Odisha); OrissaPOST, 10 November 2026
- ARMMAN FormBharo preprint, arXiv 2608.06027, August 2026
- PIB backgrounder, 19 November 2025 (5 lakh+ CSCs onboarded for PM-KISAN)
- Wadhwani AI on Kisan e-Mitra (6 November 2025); PIB, 22 July 2025 (about 20,000 queries a day)
- OAJMR, October 2026: oajmr.com/October2026/v2i1002.pdf
- QuickLink-DBT README: github.com/MeGaurav4/QuickLink-DBT
- Jugalbandi (Hindustan Times); myScheme FAQs: myscheme.gov.in/faqs
- Samadhan Didi (Devdiscourse, 30 May 2026); PFRDA Pension Sahayak (PolicyEdge, 22 June 2026)
- Sarvam pricing (docs.sarvam.ai, read 28 November 2026); Sarvam incident of 26 March 2026 (isdown.app)
- LibTech VB-G RAM G briefing, 15 July 2026: libtech.in/wp-content/uploads/2026/07/VB-G_RAM_G_Worker_deletions_Jun29-Jul14_15July2026.pdf
