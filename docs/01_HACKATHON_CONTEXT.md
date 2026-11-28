# 01 — Hackathon Context, Rules, and Round 1 Submissions

_Source: team dashboard https://hackos.scaler.com/wispr/dashboard.html and public page https://hackos.scaler.com/wispr/, read 28 Nov 2026. Round 1 text copied verbatim from the team's submitted responses._

## 1. The hackathon

| Item | Detail |
|---|---|
| Name | **Build for Bharat / India Runs on Voice**, by Scaler × Wispr Flow |
| Mission | Build voice-first tools for India. "Most software still assumes a keyboard and English. Build for everyone else." |
| Team | **RE:SET**: Kanishka Mangal (owner), Sarvagya Sharma, Raghav Sharma. Team locked |
| Prizes | ₹30 L across 15 teams: 1st ₹7 L, 2nd ₹5 L, 3rd ₹3 L (ranked by highest total score), 4th–15th ₹1.25 L each; 12 months Flow Pro per member; finale pitch to investors and AI leaders; a sponsored Singapore trip and a Wispr interview (recipients not specified) |
| Help | Discord https://discord.gg/ppB3sFzDBV · wispr.support@scaler.com |

### Timeline
| Date | Milestone |
|---|---|
| 5 / 13 / 20 Nov | R1 activities: Idea, Prompt, Impact (**all passed**; scores pending) |
| 25 Nov | Masterclass "From idea to prototype" (Rahul Mathur, DeVC). Recording: https://youtube.com/live/zcuAyQ0ZbEg |
| 27 Nov | Round 2 opened |
| **30 Nov, 11:59 pm IST** | **Round 2 submission deadline. One submission per team; final once submitted** |
| 2 Dec | R2 results + finale shortlist. Live link should stay up until then |
| 13 Dec | Round 3 finale on campus: build + demo to Wispr leadership, AI founders, investors. **Continues the same idea** |

### Themes (we chose #1, with overlap into #5)
1. **Public infrastructure and civic services** ← Haq Saathi
2. Healthcare access · 3. Inclusive education · 4. Livelihoods and small business · 5. Everyday access for all

## 2. Round 2 brief (verbatim essentials)

- "The main task in your product is done by speaking. Think of something people in India do today by typing, tapping or filling forms, and make it work by voice."
- "Build a working voice-first prototype for India. One core flow that works end to end. Not a full product." (We are deliberately building beyond this; see the spec priorities.)
- The organisers' approach: **(1) Judge the idea**: is the problem real and frequent, and does voice make it better? **(2) Design it voice-first**: people finish the main flow by speaking. **(3) Build a working prototype**. **(4) Test it**: a few real users should finish the task unaided.

## 3. Submission requirements: hard gates

### 3.1 Code on GitHub (required; "if it does not start, your build cannot move ahead")
- Public repo, kept public until R2 results (until R3 ends if shortlisted).
- `docker-compose.yml`; `docker compose up` starts the app with one command.
- Opens on a port (e.g. `3000:3000`) that shows **our app**, not a default server page.
- **Starts and shows its main screen without any secret keys and without a `.env` file.** Features that need a key may show "key not set".
- `.env.example` with every variable and placeholder values. Don't commit real keys.
- About **300+ lines of own code written during the hackathon**. A starter template with small changes fails.
- Any stack. No template provided (Docker's getting-started guide is fine).
- Organiser tip: have a friend clone and run it before submitting.

### 3.2 YouTube demo (required)
Public or unlisted, **≤ 3 minutes**, shows the product working. Vimeo and Drive links are rejected.

### 3.3 Pitch deck PDF (required)
≤ 30 pages, ≤ 10 MB. **Only the text is read, not the images.** Must cover:
1. Problem and solution: who has the problem and how we solve it
2. Who it is for: users and how many there could be (addressable market)
3. What it depends on: voice tools, AI models, APIs, their cost or availability risks, and what happens if they get costly or stop working
4. Launch plan: how we reach first users and grow

### 3.4 Live link (optional)
Public URL showing the same prototype as the repo, reachable during evaluation. A small bonus, never a reason to fail. Self-hosted.

### 3.5 Mechanics
Any member can edit the draft. After Submit, links and deck are auto-checked within about a minute; on failure (private repo, video too long) it returns to draft with an email. A draft that is never submitted is auto-submitted at the deadline. Once verified, it can't be changed.

## 4. Evaluation (what we know)

- No numeric R2 rubric is published. The criteria are implied by the 4-step approach above.
- The R1 score is "scaled to 10 points" of R2 per one panel. The FAQ also says R1 has "no effect". Contradictory; ignore.
- Prize ranking is by "highest total score". R3 judges: Wispr leadership, AI founders, investors (investor lens: real problem, market, distribution).
- **Implication:** real-user test evidence plus an honest, text-rich deck plus a smooth 3-min demo matter as much as code.

## 5. Round 1 submissions (verbatim)

### Activity 1: Idea (144 words, last saved by Sarvagya Sharma)
> The problem: Welfare applications and payments get rejected or stuck because of document mismatches, missing paperwork, or bank-linking issues. Citizens struggle to understand rejection messages and identify the next step.
>
> Who has it, where and how often: Informal workers, pensioners, and rural families across India accessing benefits through banks, Common Service Centres (CSCs), and government portals—during applications, renewals, or missed payment cycles.
>
> The voice–first product: A regional-language voice assistant that asks targeted questions, explains rejection messages using verified scheme guidance, and generates a printable or shareable action slip listing required documents and next steps for the bank or CSC.
>
> Why voice comes first: Users can explain "My pension hasn't arrived for two months" in their own language without typing, navigating complex forms, or understanding official terminology. Spoken follow-ups help clarify the issue, while the action slip makes the guidance usable at the service counter.

### Activity 2: Prompt (789 words, last saved by Raghav Sharma)
> Build "Haq Saathi", a mobile-first voice assistant that tells people in India why a welfare payment is stuck or rejected, and gives them an Action Slip for the bank or Common Service Centre (CSC). It must run in Demo Mode without API keys.
>
> USERS
> Pensioners 60+, PM-KISAN farmers and informal workers on shared low-end Android phones, weak 2G/3G; many cannot read. Languages: Hindi (incl. Bhojpuri/Haryanvi accents), Tamil, Bengali, Marathi, mixed with English ("account band hai"). A CSC operator or relative may hold the phone.
>
> RULES FOR EVERY STEP
> Every app line is spoken and shown as 20px+ text. The mic opens when the app finishes speaking; if the user talks over it, the app goes quiet. Every question accepts voice or a tap on a large picture button. Nothing needs typing or reading.
>
> VOICE FLOW (lines in Hindi; same lines in every language)
> 1. Greeting. App: "Namaste! Apni bhasha mein boliye, kya pareshani hai?" Detect the language from the first sentence and confirm: "Hindi mein baat karein?" (Language tiles as backup.)
> 2. Problem. User: "Do mahine se pension nahi aayi." Extract scheme, duration, status (stopped / never came / rejected) and whether an SMS arrived. Understand everyday names: "budhapa/vridha pension" = old-age pension; "Kisan nidhi", "6000 wala paisa", "2000 ki kisht" = PM-KISAN.
> 3. Confirm. App: "Aapki budhapa pension do mahine se nahi aayi. Sahi hai?" Haan continues; Nahi goes back to step 2.
> 4. Clarify. Ask only for missing facts the table below needs, at most 3 questions, one at a time: "Paisa band hua, ya kabhi aaya hi nahi?" / "Is saal jeevan pramaan patra diya?" / "eKYC karwaya?" / "Aadhaar bank khate se juda hai?" / "Bank doosre bank mein mila?" / "Koi SMS aaya? Padhkar sunaiye."
> 5. Decide. Use this table; the first matching rule wins:
> - SMS says "inactive/dormant" → Dormant account
> - SMS says "name mismatch" → Name mismatch
> - Pension, stopped, no life certificate this year → Life certificate missing
> - Bank merged → IFSC changed
> - PM-KISAN, stopped, eKYC not done → eKYC pending
> - Never came, Aadhaar not linked to bank → Aadhaar seeding
> - Otherwise → General CSC check
> 6. Explain. App: "Is saal ka jeevan pramaan patra jama nahi hua, isliye pension ruki hai. Aadhaar aur pension passbook lekar CSC jaiye." Screen shows the cause, documents as icons, and the source ("NSAP guidelines, checked Nov 2026").
> 7. Action Slip. App: "Aapki parchi taiyaar hai. Print, WhatsApp, ya save?" One page in the user's language AND English for counter staff: problem, cause, document checklist, where to go, one sentence to say at the counter, reference ID, date and QR code. The app confirms each action aloud.
>
> KNOWLEDGE BASE
> Seven JSON entries, one per outcome: explanation per language, documents, where to go, counter sentence, official source link, last-checked date. The AI only rephrases entries; it never invents causes, documents or rules. For "General CSC check" the app says: "Mujhe pakka nahi pata. Yeh parchi CSC par dikhaiye, woh DBT status check karenge."
>
> WHEN THINGS GO WRONG
> - Speech confidence below 0.6 or empty: "Maaf kijiye, theek se sunai nahi diya. Thoda dheere boliye." Ask the question again, shorter.
> - Second failure: show picture buttons for that question (read aloud), then go back to voice.
> - Noise: show a live sound meter. If noise stays high for 3 seconds: "Phone munh ke paas laaiye."
> - Possible mishearing: confirm any fact below 0.8 confidence ("Aapne PM-Kisan kaha?"). Read numbers back digit by digit.
> - Mixed languages: accept Hinglish and code-mixed answers and reply in the chosen language. If two answers in a row come in another language: "Kya Tamil mein baat karein?"
> - Slow speakers: end a turn after 2.5 seconds of silence. After 8 seconds, repeat once, then show "Mic dabaiye."
> - Off-topic: "Main sirf sarkari paise mein madad karta hoon," then repeat the last question.
> - Sensitive numbers: if the user starts saying a full Aadhaar or account number, OTP or PIN, interrupt with "Poora number mat boliye, sirf aakhri 4 ank kaafi hain." Never store it.
> - No internet: the flow, decision table, recorded prompts and slips work offline. Use on-device speech recognition, or picture buttons if there is none. WhatsApp shares are sent once back online.
>
> BUILD DETAILS
> Screens: Talk (big mic, live transcript, app's line), Confirm, Question, Explanation, Slip, Saved Slips. One speech interface with three options: Bhashini/Sarvam, browser speech fallback, Demo Mode (scripted conversations plus a "Simulate noise / mishearing" toggle). Demo scripts: Hindi pensioner missing a life certificate; Tamil farmer with pending eKYC; Bengali worker whose bank merged. Slips save on-device and download as A5 PDF/image.
> Done when every demo reaches the correct slip within 6 turns, without typing, and works offline after first load.

### Activity 3: Impact (479 words, last saved by Raghav Sharma)
> Who benefits, and roughly how many:
> About 12.5 crore people depend on two payments alone: 9.44 crore PM-KISAN farmers (23rd instalment, June 2026) and 3.09 crore NSAP pensioners, including 2.21 crore elderly people. Most are small farmers, widows and pensioners aged 60+ with low literacy. When a payment fails, the cause is usually a data problem, not ineligibility: in PM-KISAN, over half of failures trace to Aadhaar mismatches. In Karnataka alone, 2.29 lakh farmers went unpaid in one year over name mismatches and unseeded accounts. Even if only 1% of these payments fail, that is over 12 lakh households per cycle who have to work out why. A second group benefits too: operators at India's 5.67 lakh Common Service Centres (CSCs), who answer these questions every day.
>
> What changes compared with today:
> Before: Ramesh, a farmer in Gaya, sees no ₹2,000 instalment. The only message he gets is in English. He loses a day's wage travelling to the bank, is sent to the block office, then back again. Three trips later, someone tells him his Aadhaar is not linked to his account on the NPCI mapper.
> After: Ramesh says in Hindi, "Kisan wala paisa nahi aaya." Haq Saathi asks three spoken questions, explains the cause in his language, and gives him a slip in Hindi and English: "Go to your bank branch. Ask them to seed Aadhaar and update the NPCI mapper. Carry Aadhaar and passbook." One trip, the right counter, the right sentence.
> Voice is what makes this possible: he never has to read a portal, type an Aadhaar number or understand words like "DBT failure". The CSC operator gets a clear slip instead of a confused story, so each case takes minutes, not a long conversation.
>
> How we'd know it worked:
> A 3-month pilot in 50 CSCs in one district, tracked using each slip's reference ID:
> - 60% of slip holders get their payment restored within 60 days (checked on PM-KISAN "Know Your Status" or the bank passbook).
> - Visits per case drop from about 3 to 1.
> - 85% of diagnoses match what the CSC operator finds.
> - 90% of users finish the conversation without typing.
> - Under 5 minutes from first word to printed slip.
>
> The main risk:
> A wrong diagnosis sends a vulnerable person on a wasted trip, and every lost trip costs trust. Rules change and differ by state. We reduce this by answering only from a knowledge base built on official PFMS rejection reasons, showing a "last verified" date on every answer, and saying "I'm not sure, show this slip at the CSC" instead of guessing. Each CSC operator's correction goes back into the knowledge base. We are also honest about the limit: Haq Saathi explains and guides. It cannot release money itself. Its job is to get the person to the right counter with the right documents on the first trip.

### What changed from Round 1 → Round 2 (decided after research; see `research/09_…` and `research/10_…`)
| R1 | R2 (Haq Saathi 2.0) | Why |
|---|---|---|
| Led with PM-KISAN | **Leads with old-age pension**; LPG subsidy is case 2; PM-KISAN only as a "complements Kisan e-Mitra" case | Kisan e-Mitra (govt) already does PM-KISAN status by voice with per-farmer data; pensions have no voice diagnostic |
| Diagnosis assumed a status string | **Status-optional** tiers: story only → status text → helper reads screen (photo OCR P1) | Real users usually can't get or read English, OTP-gated status screens |
| 7 hard-coded rules incl. "IFSC changed" | **Sourced taxonomy** (`04_CAUSE_TAXONOMY.md`), each rule with source + last-verified; IFSC folded into "account closed/invalid"; "dormant" reframed as "frozen/inoperative: re-KYC" | Accuracy, honesty, judge Q&A |
| No outcome for state-side failures | **"Don't travel, escalate"** outcome + escalation draft | Odisha 2026 treasury-software failure was not citizen-fixable |
| 4 languages + on-device offline ASR | **Hindi + Hinglish first**; architecture i18n-ready; offline Vosk optional | Time; quality over breadth |
| Impact numbers unverified | Re-verified; use the numbers in §6 | Integrity |

**Note on R1 numbers:** "9.44 crore PM-KISAN (23rd instalment, June 2026)", "Karnataka 2.29 lakh" and "5.67 lakh CSCs" were **not re-verified** in research. Use the verified numbers in §6 for the deck.

## 6. Verified evidence to reuse (all accessed 28 Nov 2026; full list in `research/SOURCES.md`)

| Fact | Source |
|---|---|
| **3.09 crore NSAP beneficiaries**; 2.21 crore under IGNOAPS (old age); 2.5 crore Aadhaar-linked (so ~59 lakh not linked: our subtraction) | PIB backgrounder, Nov 2025: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc2025117686801.pdf |
| PM-KISAN survey (n=13,166, 20 states): **34% missed ≥1 instalment; 55% didn't know why** (denominator not stated); **89% didn't know the grievance toll-free number** | MicroSave, ~Aug 2022: https://www.microsave.net/wp-content/uploads/2022/08/SI25_PM-Kisan_Challenges.pdf |
| 30,18,361 PM-KISAN farmers had Aadhaar not seeded to bank (6 Feb 2026) | Lok Sabha reply via Global Agriculture, 12 Feb 2026 |
| 48 lakh+ PM-KISAN beneficiaries without eKYC (Jul 2025, RTI) | The Wire (LibTech authors), 7 Jan 2026 |
| Rajasthan: 13.54 lakh of 90.98 lakh pensions cancelled; causes incl. wrongly marked dead/out of state, failed fingerprints, mismatched name/age | ThePrint, 8 Nov 2024 |
| Rajasthan pensioner authentication success: face 69.11%, fingerprint 76.27% (Jan–Apr 2025) | The Wire, 6 Jan 2026 |
| Odisha: NSAP payments (~20 lakh beneficiaries) disrupted Apr–Jun 2026 by a state treasury-software integration; ~3.35 lakh still needed Aadhaar-bank seeding | 101Reporters, 9 Sep 2026 |
| **LPG: from 1 Oct 2026, biometric Aadhaar authentication mandatory to book subsidised refills**; 27.43 crore (89.9%) authenticated by 19 Sep 2026; unauthenticated users pay market price. ~3 crore not yet authenticated (our arithmetic) | ThePrint/PTI, 19 Sep 2026: https://theprint.in/economy/lpg-subsidy-aadhaar-biometric-authentication-mandatory-for-subsidised-refills-from-oct-1/3047670/ |
| Elder helpline 14567: pension was the top category of serviceable calls, 22,430 of 79,051 (~28%) (to ~May 2022); 29 lakh+ calls since 2021 | PTI via Telangana Today, 8 May 2022; PIB, 23 Sep 2026 |
| RBI told banks to urgently fix accounts frozen for pending KYC, incl. DBT/scholarship accounts (2 Dec 2024) | RBI supervisory circular |
| PFMS rejection reasons map to the responsible office (e.g. not seeded in NPCI → bank re-seeds/updates mapper) | CGA PFMS Validation/Payment Rejection Remedies: https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf |
| SIH25059 (MoSJE, 2025): scholarships delayed because students don't understand Aadhaar-linked vs DBT-seeded accounts | SIH 2025 PS (secondary mirror; ID unverified on sih.gov.in) |
| Supreme Court, 30 Apr 2025: digital access is part of Article 21; directions for accessible eKYC | LiveLaw |

## 7. Competitors (must appear honestly in the deck)

| Product | What it does | Gap we fill |
|---|---|---|
| Kisan e-Mitra (govt, 2023) | PM-KISAN voice/text chatbot, 11 languages, per-farmer status | PM-KISAN only; web/app only; bank-side remedy and spoken replies not verified |
| Samadhan Didi (DARPG, 30 May 2026) | Voice bot that files CPGRAMS grievances | Files complaints; doesn't diagnose |
| PFRDA Pension Sahayak (22 Jun 2026) | Voice/text grievances, 22 languages | NPS/APY only, not NSAP social pensions |
| UP Kalyan Sathi, 14568 (2024) | Human helpline for old-age pension disbursal | Human, UP only |
| UIDAI × Sarvam voice agent (Mar 2026) | Jeevan Pramaan (life certificate) guidance by phone | Guidance for one step; state-pensioner coverage unverified; no cross-scheme diagnosis |
| PFMS / NPCI / PM-KISAN status portals | Show status flags/strings | English text, OTP-gated, no remedy |
| Haqdarshak (NGO/social enterprise) | Scheme discovery + application via agents | Discovery, not stuck-payment diagnosis |
| HaqSetu (hackathon project, Jun 2026) | Text-based rejection check + printable plan | Text only; prototype |
| QuickLink-DBT (SIH 2025 grand-finale runner-up, per its README) | Twilio IVR + WhatsApp demo explaining Aadhaar-linked vs DBT-seeded accounts (scholarships), 3 languages | Prototype, not deployed; DigiLocker login is a dummy; one cause, one scheme; no printed slip/form |
| Jugalbandi (AI4Bharat × Microsoft) / myScheme | Scheme information and eligibility discovery (chat/voice; myScheme portal) | Discovery, not diagnosis of a payment that already stopped |
| Paytm and other explainers | English articles on DBT rejection reasons | Generic, not personal, not voice |

**Note on Kisan e-Mitra's numbers:** an October 2026 OAJMR study (https://oajmr.com/October2026/v2i1002.pdf) says the published query counts measure activity, and "resolved" may be an internal interaction category rather than a verified welfare outcome. The authors don't conclude it failed, only that the public record is insufficient to infer outcomes. Use this fairly in the deck.

**Round 3 details from press coverage (unverified; check the dashboard):** a 24-hour in-person build at Scaler's Bengaluru campus on 13 Dec 2026, with investors such as Nexus Venture Partners and Together Fund on the jury (ANI release, as cited in the team's own research doc).

## 8. Team and constraints
- 3 members; ~47 hours from Sun 29 Nov 01:00 to deadline (incl. deck, video, testing, sleep).
- Build tools: Claude Code; Wispr Flow for dictation.
- **Unknown, fill in:** each member's strengths, Indian languages spoken fluently (decides whether we add a regional language), access to test users (campus staff, elders, a bank/BC/CSC person).
