# MASTER RESEARCH REPORT — Round 2 Idea Discovery
### Team RE:SET (Kanishka Mangal, Sarvagya Sharma, Raghav Sharma) · Scaler × Wispr Flow "Build for Bharat / India Runs on Voice"
_Compiled 28 Nov 2026. This report gathers the synthesis sections of files 01–09. The detailed agent research, the full URL index and the red-team review are in the individual files, `SOURCES.md` and `raw/`._

---

## Executive summary

**Decision: IMPROVE (≈65–70% confidence).** Keep the Round 1 problem and rebuild the product as **Haq Saathi 2.0, a "DBT Payment Doctor"**: a pension-first, status-optional voice assistant that turns a stuck welfare payment into the right office, the right request and the right documents, on a bilingual slip the clerk can act on. **Fallback:** pivot to **Padh Ke Sunao** (reading coach with a spoken report to non-literate parents) if the decision gate fails by **Sat 28 Nov, 14:00 IST** (file 09 §5).

**How we got here:**
1. **Requirements (file 01):**
   - Voice must carry the core task.
   - Hard gates: public repo, `docker compose up` with no keys, ~300+ lines of own code, ≤3-min YouTube demo, a text-only PDF deck covering problem, users, dependencies and launch plan.
   - Round 3 continues the same idea.
   - The organisers explicitly ask for **real users finishing the task unaided**.
2. **SIH 2022–2026 (file 02):** ~80 problem statements reviewed. Key finding: **SIH25059 (MoSJE)** names Haq Saathi's exact problem for scholarships. Farmer advisory recurs every year but is now crowded, which shows SIH recurrence doesn't equal unmet need.
3. **Problem discovery (file 03):** 36 problems examined. The strongest pattern: **the system knows a status, the citizen can't interpret it, and the fix sits with a different office that nobody points them to.** Departments build bots for their own systems; nobody owns the cross-department layer.
4. **Competitors (file 04):**
   - Government shipped voice AI fast in 2026: Samadhan Didi, Pension Sahayak, Bharat-VISTAAR, Cyber Sarathi (pilot), NHA–EkaCare.
   - Generic "voice front-end for a portal" ideas are therefore crowded.
   - Pension and cross-scheme payment diagnosis remains class **B**.
5. **20 ideas scored (files 05–06):** weighted 15/15/15/15/10/10/10/10, computed in code and stress-tested under 5 weighting schemes. An independent red-team re-score agreed on the ranking but cut the lead from ~8 to ~4 points.
6. **Top 5 (files 07–08):** Haq Saathi 2.0 (83 / 73 independent), Padh Ke Sunao (75/69), Visit Bolo (72/64), Pehle Bolo (71/64), Turant (70/65). All share one architecture: **"the AI listens and reads; deterministic rules decide."**
7. **Decision (file 09):** Haq Saathi 2.0 wins on problem severity, gap and continuity. Its biggest risk is input availability, now fixed by tiered input (story → photo → helper). Its biggest dependency is weekend validation.

8. **Second sweep (file 10):** 12 previously uncovered areas checked. None beats Haq Saathi 2.0 (best new score 69). Three become branches: LPG biometric-auth blocks (also the weekend-test case), state pension life certificates (core flow), and an Aadhaar name/DOB root-cause node.

**The positioning line:** _"Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do. Spoken in your language, printed in theirs."_

**Facts, assumptions, recommendations.** Throughout, **[V]** marks a verified fact with a source, **[A]** an assumption and **[J]** a judgement. Recommendations sit in files 06–09 only. "Demonstrated impact" is empty everywhere because nothing has been tested yet.

---



<!-- ===== 01_hackathon_requirements.md ===== -->

# 01 — Hackathon Requirements (Phase 1)

_Source: the team's logged-in dashboard at https://hackos.scaler.com/wispr/dashboard.html and the public page https://hackos.scaler.com/wispr/, both read in the browser on 28 Nov 2026, ~04:00 IST. All Round 1 text below was copied from the team's submitted responses on the dashboard._

Labels used: **[Official]** = stated on the hackathon site. **[Inferred]** = our reading of official text. **[Unknown]** = not published; do not assume.

---

## 1. Hackathon identity and objective

| Item | Detail |
|---|---|
| Name | "Build for Bharat" / "India Runs on Voice" — Scaler × Wispr Flow **[Official]** |
| Objective | Build voice-first tools for India, built hands-free with Wispr Flow. Most software assumes a keyboard and English; build for everyone else **[Official]** |
| Format | 3 rounds: R1 warm-up online (5–29 Nov), R2 build online (27–30 Nov), R3 finale on campus (13 Dec) **[Official]** |
| Team | RE:SET — Kanishka Mangal (owner), Sarvagya Sharma, Raghav Sharma. Locked **[Official]** |
| Prize pool | ₹30 L across 15 teams: 1st ₹7 L, 2nd ₹5 L, 3rd ₹3 L, 4th–15th ₹1.25 L each; 12 months Flow Pro per member; finale pitch to investors; a sponsored Singapore trip and a Wispr interview, recipients not specified **[Official]** |

## 2. Themes (pick exactly one)

1. Public infrastructure and civic services (example on the site: voice-based grievance filing)
2. Healthcare access (example: symptom intake in regional languages)
3. Inclusive education (example: spoken quizzes in a student's own language)
4. Livelihoods and small business (example: voice bookkeeping for shopkeepers)
5. Everyday access for all (example: hands-free apps for older users) **[Official]**

There is **no common problem statement** in R2. The public landing page still says "one problem statement for everyone", but the dashboard FAQ, which is newer, says otherwise **[Official]**. We can extend the R1 idea or start a new one **[Official]**.

## 3. Definition of "voice-first"

- "The main task in your product is done by speaking. Think of something people in India do today by typing, tapping or filling forms, and make it work by voice." **[Official]**
- FAQ: end users give the tool input by voice. No stated requirements on real-time speed, accuracy, language or accent **[Official]**.
- **[Inferred]** Voice must carry the core task, not sit on top as a feature. A product where a form would do equally well will look weak.

## 4. Round 2 deliverables (deadline **30 Nov 2026, 11:59 pm IST**, one submission per team)

### 4.1 Code on GitHub — required, and a hard gate ("if it does not start, your build cannot move ahead")
- Public repo, kept public until R2 results (until R3 ends if shortlisted).
- `docker-compose.yml`; one-command start with `docker compose up`.
- Exposes a port (e.g. `3000:3000`) that shows **our app**, not a default server page.
- Starts and shows the main screen **without any secret keys** (OpenAI, Google, etc.) and **without a `.env` file**. Features that need a key may show "key not set".
- `.env.example` listing every variable with placeholder values. Never commit real keys.
- **About 300+ lines of our own code, written during the hackathon.** A starter template with small changes fails.
- Any language or stack is fine as long as it runs with Docker Compose. No template is provided.

### 4.2 YouTube demo — required
Public or unlisted, **≤ 3 minutes**, shows the product working. Vimeo and Drive links are rejected.

### 4.3 Pitch deck PDF — required
≤ 30 pages, ≤ 10 MB. **Only the text is read, not the images.** It must cover:
1. Problem and solution — who has the problem and how we solve it
2. Who it is for — users and how many there could be (addressable market)
3. What it depends on — voice tools, AI models, APIs, with their cost or availability risks and what happens if they get costly or stop working
4. Launch plan — how we reach first users and grow

### 4.4 Live link — optional
Public URL, same prototype as the repo, reachable during evaluation (until about 2 Dec), self-hosted. "A small bonus if it works. Never a reason to fail."

### 4.5 Submission mechanics
Any member can edit the draft. Submit is final. Automated checks run within about a minute; on failure the submission returns to draft and the submitter gets an email. An unsubmitted draft is auto-submitted at the deadline. Organiser tip: have a friend clone the repo and run it before submitting.

## 5. Evaluation criteria

| What we know | Status |
|---|---|
| Four-step approach they describe: (1) Judge the idea — is the problem real and frequent, and does voice make it better? (2) Design it voice-first — people finish the main flow by speaking. (3) Build a working prototype for one narrow use case. (4) Test it — a few real users should finish the task unaided. | **[Official]** |
| R1 score (out of 100) scaled to 10 points of R2. The FAQ also says R1 "has no effect on your Round 2 score", which contradicts this. | **[Official, contradictory]** |
| Prize ranking is by "highest total score" | **[Official]** |
| Numeric R2 rubric (weights per criterion) | **[Unknown]** — not published |
| Who the R2 evaluators are | **[Unknown]**. The masterclass speaker was Rahul Mathur (founder-turned-VC, DeVC); R3 judges are Wispr leadership, AI founders and investors **[Official]** |
| Whether evaluators run the live link or the Docker build, or only watch the video | **[Inferred]** The Docker start is checked (hard gate). The video is likely the main view of the product. |

**[Inferred] What this implies for idea selection:**
- An investor lens: real, frequent, painful problem; a reachable market; a credible distribution path.
- Evidence from real-user testing is explicitly asked for ("a few real users should finish the task unaided"). Few teams will have it, so it can set us apart.
- Since only the deck text is read, numbers, sources and dependency risks must be written out, not shown in charts.

## 6. Round 3 (finale, 13 Dec, on campus)

- Only teams shortlisted from R2 (announced 2 Dec) **[Official]**.
- "Round 3 continues developing the same idea you build in Round 2." **[Official]**
- R2 is the narrow prototype; "you will build the full version at the finale" **[Official]**. The brief also says "where you can extend it or start over", which most likely refers to the code, not the idea **[Inferred]**.
- Build and demo in person to Wispr leadership, AI founders and investors **[Official]**.
- R3 rules and rubric **[Unknown]** — not yet published.

## 7. Technical restrictions

| Area | Rule |
|---|---|
| Stack | Any, as long as it runs under Docker Compose **[Official]** |
| AI models / APIs | No restriction stated. Must not be needed for the app to start **[Official]** |
| Keys | Never committed; app must boot without them **[Official]** |
| Hardware | Nothing stated. **[Inferred]** The evaluator will run on a generic laptop/server, so no GPU can be assumed and Docker images should be modest. |
| Datasets | No restriction stated **[Unknown]** |
| Deployment | Self-hosted, optional **[Official]** |
| Wispr Flow | Used for building (dictating code and prompts). Wispr verification only affects R1 prize eligibility **[Official]**. Not a product dependency. |
| Original work | Code written during the hackathon, about 300+ lines **[Official]** |

**[Inferred] Design consequence:** whatever we build needs a **keyless Demo Mode** (scripted or recorded audio, rule-based logic, browser speech APIs) that still shows the core voice flow on `docker compose up`, with real STT/TTS/LLM providers switched on when keys are present. The R1 spec already planned this.

## 8. Time and team capability

| Item | Detail |
|---|---|
| Time left (at 28 Nov, 04:00 IST) | ~2 days 20 hours to the deadline, including the deck, video and user testing. Realistic build time is about 1.5 days. |
| Team size | 3 |
| Known skills | Raghav: hands-on with agentic coding workflows (Claude Code agent teams), document/XML engineering, ML competition work (Kaggle) and RL (ViZDoom). Kanishka and Sarvagya: **[Unknown]** — the team should fill this in (frontend? backend? design? Hindi or other regional-language fluency? access to real users such as farmers, elders or ASHA workers?) |
| Language fluency in team | **[Unknown]** — matters for demo authenticity and testing |
| Access to real test users this weekend | **[Unknown]** — critical, given the "test it" criterion |

## 9. Round 1 submission — what we already have (idea "Haq Saathi")

**Theme:** Public infrastructure and civic services.

**Activity 1, Idea (144 words, saved by Sarvagya):** Welfare applications and payments get rejected or stuck because of document mismatches, missing paperwork or bank-linking issues. Informal workers, pensioners and rural families can't understand rejection messages or the next step. A regional-language voice assistant asks targeted questions, explains rejections using verified scheme guidance, and generates a printable or shareable action slip for the bank or CSC. Voice comes first because users can say "my pension hasn't come for two months" in their own language without typing, forms or jargon.

**Activity 2, Prompt (789 words, saved by Raghav):** A full product spec —
- Users: pensioners 60+, PM-KISAN farmers and informal workers on shared low-end Android phones over 2G/3G.
- Languages: Hindi, Tamil, Bengali, Marathi, plus code-mixed speech.
- Flow (7 steps): greet and detect language → problem → confirm → up to 3 clarifying questions → decision table → explain with source → bilingual Action Slip.
- Decision table: dormant account, name mismatch, life certificate missing, IFSC change, eKYC pending, Aadhaar seeding, general CSC check.
- Knowledge base: 7 JSON entries; the AI only rephrases them.
- Robustness: confidence thresholds, picture-button fallback, noise meter, Hinglish, sensitive-number interruption, offline mode.
- Demo Mode with 3 scripted cases. Done when each case reaches the correct slip in 6 turns or fewer, offline.

**Activity 3, Impact (479 words, saved by Raghav):**
- About 12.5 crore people on two payments: 9.44 cr PM-KISAN, 3.09 cr NSAP. Over half of PM-KISAN failures trace to Aadhaar mismatches. In Karnataka, 2.29 lakh farmers went unpaid. CSC operators (5.67 lakh CSCs) are a second user group.
- Before/after story: Ramesh, 3 trips → 1.
- Pilot KPIs (50 CSCs, 3 months): 60% restored within 60 days, visits 3 → 1, 85% diagnosis match, 90% finish without typing, under 5 minutes to a slip.
- Risks: wrong diagnosis; mitigated by a knowledge base from PFMS rejection reasons, "last verified" dates, an honest fallback and CSC operator corrections.
- **Note:** these statistics come from the team's R1 text. They are re-checked in files 03/04; until then treat them as unverified.

**Status:** all three activities passed the quality check; scores pending.

## 10. Gaps and open questions for the team

1. Numeric R2 rubric — not published. Ask on Discord (https://discord.gg/ppB3sFzDBV) if needed.
2. The R1-score contradiction (10 points vs no effect).
3. Who gets the Singapore trip and Wispr interview.
4. Teammates' skills, languages and access to real users — fill in before choosing the idea.
5. Whether evaluators try the live link or the Docker build hands-on, or mainly the video.
6. The masterclass recording (https://youtube.com/live/zcuAyQ0ZbEg) has not been watched. It likely shows how the organisers judge ideas, so one teammate should skim the 15-minute "How to evaluate an idea" segment.


<!-- ===== 02_sih_historical_problem_analysis.md ===== -->

# 02 — Smart India Hackathon Historical Problem Analysis (2022–2026) (Phase 2)

_Compiled 28 Nov 2026. Part 1 is the synthesis and how reliable each year's data is. Part 2 is the full extraction (~80 problem statements) by a research agent, using WebSearch/WebFetch._

## Part 1 — Synthesis

### 1.1 How reliable the source data is

| Year | Source | Reliability |
|---|---|---|
| 2023 | sih.gov.in/sih2023PS (official). Includes idea-submission counts per problem | IDs and titles **verified**. Descriptions are based on titles only (pop-ups unreadable) |
| 2024 | sih.gov.in/sih2024PS (official) | IDs and titles **verified**. Descriptions are based on titles only |
| 2025 | Hugging Face dataset + college-hosted PDF (two secondary copies that agree) | Full text available. IDs are **unverified against the official site**, which returned an error |
| 2026 | Secondary Google Sheet, titles only | IDs **unverified** |
| 2022 | MIC results PDF (codes + organisations only) | **Weakest year.** No titles readable |

**Not invented:** every ID in this file appears in one of those sources. Treat 2025/2026 IDs as "reported", not "confirmed", until checked on sih.gov.in.

### 1.2 What SIH tells us (the findings that matter for our decision)

1. **A ministry has formally named Haq Saathi's core problem.** **SIH25059 (MoSJE, 2025, ID unverified against the official site):** SC scholarship payments are delayed because students and families don't understand the difference between an Aadhaar-*linked* account and a DBT-enabled, Aadhaar-*seeded* account. The checks are spread across PFMS, UIDAI and bank channels. The PS asks only for *awareness drives*, so a diagnostic voice tool goes further than the ministry's own ask.
   - It extends Haq Saathi beyond pensions and PM-KISAN to **scholarships**.
   - It sits alongside the Careers360 finding (Oct 2026) of zero disbursal in some 2025-26 NSP schemes (file 03).
2. **"Hand-holding over complex portals" comes up again and again:** SIH1305, SIH25034, SIH26092, SIH26097 (voice in the title), SIH25059. Citizens don't lack services; they can't get through forms and menus.
3. **Ministries treat regional language as an add-on**, not the core: SIH1301, SIH1348, SIH25065, SIH26042, SIH26088. A product designed voice-first in local languages from the start stands out against how departments themselves frame the problem.
4. **Government services already run on phone lines and want AI around them:** SIH1356 (call sentiment), SIH1359 (contact-centre decision trees), SIH26093 (14566 helpline triage). Citizens already *call*; voice agents fit existing behaviour.
5. **Field workers are buried in forms:** SIH25001 (ASHA reporting), SIH25083, SIH1673, SIH25074, SIH1622.
6. **Farmer advisory recurs every year**: four 2025 PSs from three states, three naming voice. But file 04 shows this is now **crowded** (Bharat-VISTAAR, FarmerChat, Kisan e-Mitra, KCC). **Recurrence in SIH ≠ unmet need.**
7. **Know-your-rights / legal literacy** drew the highest idea-submission counts in the 2023 sample: SIH1281 (500), SIH1285 (400), SIH1283 (352). Tele-Law (50 lakh+ beneficiaries) is assisted and appointment-based.
8. **Speech tech itself is still treated as unsolved by government:** NTRO SIH1456 (2023), SIH1680 (2024); DRDO SIH26052 (2026). Noisy and code-mixed ASR is a real risk to design around (confirm-back, fallbacks).

### 1.3 Important principle applied
A problem appearing in SIH does **not** make it unsolved. Cross-checking against file 04:

| SIH pattern | Status today | Verdict for us |
|---|---|---|
| DBT/scholarship payment confusion (SIH25059) | Checks exist but are fragmented; no voice diagnostic found | **Open (B)**: strong candidate |
| Farmer advisory (SIH25010/30/74/76) | Bharat-VISTAAR, FarmerChat, Kisan e-Mitra | **Crowded (D)**: avoid |
| Civic complaints with voice notes (SIH25031) | Samadhan Didi (CPGRAMS voice), state and municipal apps | **C/D** |
| ASHA reporting (SIH25001) | ARMMAN FormBharo pilot; hackathon prototypes | **B**: candidate |
| Telemedicine front door (SIH25018 etc.) | eSanjeevani 50 crore+ consultations; NHA–EkaCare scribe | **C** |
| Know-your-rights (SIH1283) | Tele-Law (assisted) | **C**: legal-accuracy risk |
| Mother-tongue learning / oral reading (SIH26042, SIH1432) | Google Read Along, Wadhwani ORF | **C/D** |

### 1.4 Gaps
- 2022 problem statement content could not be read.
- 2023/2024 descriptions are based on titles only.
- 2025/2026 IDs come from secondary sources.
- Existing-solution checks for railway announcements, eNAM and 112 India were not completed.
- Winners verified for only a handful of problems (SIH1637, SIH1638, SIH1640 in 2024; one 2022 visually-impaired app). We could not verify whether any team built a DBT-payment diagnostic.


_(Detailed appendix continues in `02_sih_historical_problem_analysis.md`.)_


<!-- ===== 03_unsolved_real_world_problems.md ===== -->

# 03 — Genuine Unsolved / Poorly Solved Real-World Problems (Phase 3)

_Compiled 28 Nov 2026. Three parts: (1) a synthesis written for this report, (2) the full catalogue of civic, livelihood and everyday-access problems, (3) the full catalogue of health and education problems. Research agents built the catalogues with WebSearch/WebFetch; every number has a URL. **Assumption:** and **Judgement:** labels mark anything not sourced._

---

## Part 1 — Synthesis: where voice is fundamentally better (and where it isn't)

### 1.1 The central question
**Where does voice create a fundamentally better experience than a website, app, chatbot or human helpline?** Across 36 problems examined, voice clearly wins when **all three** of these hold:

1. **The user cannot comfortably read or type in the system's language.** Evidence:
   - Only 49% of people 15+ can do an online banking transaction (rural women 30%).
   - Only 18% know how to report cyber fraud on the official portal (MoSPI CMS:Telecom 2025, via Factly).
   - About 18 crore Indians are low-literate (ThePrint, 1 May 2025).
2. **The user's situation is easier to *say* than to *fill in*.** Examples: "my pension stopped in March, bank says something about Aadhaar"; "BP 140/90, swelling in feet, 7th month"; "I paid ₹40,000 to this UPI ID ten minutes ago".
3. **The output is a decision or an action, not just information.** If a static FAQ page would do, voice is decoration.

Voice is **decorative or harmful** when:
- the real blocker is identity or OTP architecture (ABHA creation);
- the data is tick-boxes that a tap form does faster (teacher attendance);
- a trained human is the right responder (Tele-MANAS crisis calls);
- the power asymmetry, not the interface, is the problem (gig-worker ID deactivation).

### 1.2 The strongest problem clusters (by evidence quality)

| Cluster | Key verified evidence | Why voice | Status of solutions |
|---|---|---|---|
| **Stuck or rejected DBT payments (pensions, PM-KISAN, other DBT)** | **MicroSave (13,166 farmers, 20 states, pub. Aug 2022):** 34% missed at least one PM-KISAN instalment; **55% did not know why they missed it** (denominator not stated in the PDF; most likely those who missed); **89% did not know the grievance toll-free number** (https://www.microsave.net/wp-content/uploads/2022/08/SI25_PM-Kisan_Challenges.pdf). 30,18,361 PM-KISAN farmers had Aadhaar not seeded to their bank account as of 6 Feb 2026 (Lok Sabha reply). Over 48 lakh lack eKYC (RTI, The Wire, 7 Jan 2026). Odisha's NSAP pension payments (~20 lakh beneficiaries state-wide) were disrupted Apr–Jun 2026 by a state treasury-software integration; ~3.35 lakh still needed Aadhaar-bank seeding (101Reporters, 9 Sep 2026). In Rajasthan, 13.54 lakh of 90.98 lakh pensions were cancelled, linked to eKYC and fingerprint failures (ThePrint, Nov 2024). In CSA's helpline report, farmers said "the system does not notify the farmer" (CSA Kisan Mitra helpline, AP, 10 Apr 2026) | Elderly, low-literacy and biometric-excluded users; the problem is a story; the fix is a specific office action | **B/C**: PM-KISAN partly served (Kisan e-Mitra); pensions and cross-scheme diagnosis largely unserved |
| **Cyber/UPI fraud reporting in the golden hour** | ₹22,495 cr lost in 2025; seniors ₹4,005 cr; only 18% know how to report (rural 12.6%) | Panic; speaking is faster | **C, moving toward D**. Telangana's "Cyber Sarathi" AI voice complaint agent was piloted 5 Feb 2026 (Hyderabad Mail, 6 Feb 2026). The Home Minister ordered an AI + multilingual revamp of 1930 (Jun 2026). State chatbots exist (Surat, Punjab, Rajasthan "ABHAY" May 2026, Karnataka 1930 WebBOT) |
| **Frontline health-worker double documentation** | One ASHA uses 7 apps; ~2 days to enter 200 TB patients (New Lines, 31 Mar 2026); AP ANMs handled ~40 apps (Deccan Chronicle 2022) | Low-literacy workers, English forms, hands and eyes busy | **B**: ARMMAN's FormBharo voice form-filling agent is **in pilot** (arXiv, 6 Aug 2026); hackathon prototypes (Sakhi, Dendrite) |
| **Foundational reading at home with non-literate parents** | Only 23.4% of Std III children read a Std II text (ASER 2024); ~14% of 5–25-year-olds have parents without formal literacy (NCAER 2024); ULLAS has ~4.03 crore adult learners and its app has no voice features (PIB, Sep 2026) | Reading aloud *is* the task; the parent can't read a report | **C/D**: Google Read Along (formerly Bolo) works offline on-device and has helped "30 million+ kids" (Google); Wadhwani ORF covers 12.5M students in 2 states |
| **Patients understanding prescriptions** | 36.8% poor overall understanding; only 40% understood frequency well (Kolkata, n=380, IJP 2025) | Patient can't read the prescription | **A at scale but crowded at hackathons** (DawAI and many 2025–26 prototypes) |
| **OPD history-taking before a ~2-minute consult** | ~2-min consults; registration excludes non-smartphone users (Gandhi Hospital) | Patient can't type or read | **B**; many prototypes (MedScribe AI, DataHealth AI, FOSS Hack 2026); O-Health deployed in private hospitals and public pilots (YourStory, Feb 2026); NHA–EkaCare doctor scribe selected 11 Nov 2026 |
| **Kirana bookkeeping with busy hands** | No sourced paper-ledger share | Hands busy; speaking is faster | **C**: Pilloo AI (voice billing, 5 languages, launched by AP CM, 2 Feb 2026) plus Khatabook/OkCredit/Vyapar |

### 1.3 Policy tailwinds that favour voice-first civic tools (verified)
- **Supreme Court, 30 Apr 2025** (Amar Jain / Pragya Prasun v. UoI): digital access is part of Article 21. The Court issued 20 directions for accessible eKYC (LiveLaw).
- **Government is actively buying voice AI:**
  - Samadhan Didi (CPGRAMS voice bot, 30 May 2026)
  - PFRDA Pension Sahayak (voice grievances in 22 languages via Bhashini, 22 Jun 2026; **PFRDA-regulated schemes (NPS/APY) only, not NSAP**)
  - Bharat-VISTAAR "Bharati" on 155261 (17 Feb 2026)
  - Bhashini VoicERA open-source helpline stack (Feb 2026)
  - NHA–EkaCare scribe (Nov 2026)

  This validates the category, but also means that **any generic "voice front-end for a government portal" will be built by the government itself.** A durable student product needs a **specific, cross-system, citizen-side job** that no single department owns.

### 1.4 The insight that matters most for idea selection
Almost every welfare and service failure we found has the same shape: **(1) the system knows a status, (2) the citizen can't read or interpret it, (3) the fix sits with a *different* office than the one that shows the status, and (4) nobody tells the citizen which office or what to say.**
- MicroSave: 55% didn't know why they missed an instalment (denominator not stated).
- CSA: "the system does not notify the farmer".
- Ideas for India: bankers themselves confuse seeding with NPCI mapping.
- PFMS shows raw English strings like "UID is Disable for DBT".

Departments build bots for *their own* system (e-Mitra for PM-KISAN, Pension Sahayak for NPS, Samadhan Didi for complaints). **The cross-department "translate the status into the right counter, the right document and the right sentence" layer is the gap that no department is structurally positioned to fill.**

### 1.5 Research gaps (explicit)
- No sourced prevalence data for dyslexia, danger-sign awareness, or kirana paper-ledger share.
- Kisan e-Mitra's actual answers to "why didn't my instalment come?" are **not verified first-hand**. Its bank-side remedies and voice output are also unverified. **The team should test it themselves before the deck is written.**
- Some article bodies (The Wire on ONORC, NMMS) could not be read; only metadata loaded.
- Several statistics are from 2020–2022 (LibTech, MicroSave). The 2026 evidence confirms the pattern persists but does not re-measure the shares.


_(Detailed appendix continues in `03_unsolved_real_world_problems.md`.)_


<!-- ===== 04_competitor_and_existing_solutions.md ===== -->

# 04 — Competitor and Existing-Solution Investigation (Phase 4)

_Compiled 28 Nov 2026. Part 1 is a cross-idea competitor summary and the extra checks I ran myself. Part 2 is the full landscape research (Haq Saathi deep-dive plus about 45 Bharat voice products), carried out by a research agent with WebSearch/WebFetch. Labels: **(headline only)** means only a search snippet was seen; **not verified** means we could not confirm it._

---

## Part 1 — Competitive classification for every candidate problem

Key: **A** = no credible solution · **B** = partial · **C** = exists but with major usability, language, access or deployment limits · **D** = strong existing solution.

| Candidate problem | Strongest existing solutions (deployment status) | Class | What they fail to do |
|---|---|---|---|
| Stuck DBT payment diagnosis (PM-KISAN) | **Kisan e-Mitra**: voice in, 11 languages, per-farmer data, 95 lakh+ queries (deployed). Bharat-VISTAAR/155261 (deployed, Hindi and English) | **C** | Only covers PM-KISAN; web/app only; bank-side remedy and counter-ready output not verified; voice output not verified |
| Stuck DBT payment diagnosis (NSAP old-age, widow and disability pensions; multi-scheme households) | PFMS tracker (text, raw strings), state portals, CSCs and bank staff (human), Mobile Vaani (human volunteers, IVR) | **B** (close to A for voice) | No voice tool found. PFRDA Pension Sahayak covers **PFRDA-regulated schemes (NPS/APY)**, not NSAP |
| Cyber fraud reporting | 1930 (human), NCRP (form). **Telangana Cyber Sarathi AI voice agent** (pilot, 5 Feb 2026). MHA ordered an AI + multilingual 1930 revamp (Jun 2026). I4C–S4AI audio complaint classification (Jun 2025). Surat Cyber Mitra (WhatsApp, 3 languages, Feb 2024). Punjab Cyber Mittar. Rajasthan ABHAY (May 2026). Karnataka 1930 WebBOT | **C → D trend** | Fragmented by state; national AI voice not yet live; **but government is actively building exactly this**, which erodes the gap |
| Grievance petition by voice | **Samadhan Didi** (CPGRAMS voice bot, 30 May 2026), PFRDA Pension Sahayak (22 languages, voice) | **D** | Tracking and chasing complaints is weak |
| eKYC/biometric fallback navigation | Official OTP/face/iris options exist; officials can assist (PIB Nov 2025) | **B** | Nobody tells the person which fallback applies to them, or drafts the request |
| ASHA visit voice-to-form | **ARMMAN FormBharo** (phone voice agent filling ANC/PNC enrolment forms, Hindi, **pilot**, arXiv 6 Aug 2026). Sakhi (hackathon, May 2026). Dendrite (hackathon, Sep 2026). Wadhwani HealthVaani and ASHABot (information, not forms) | **B** | No deployed voice entry into RCH/ANMOL; government apps are form-only |
| OPD patient voice intake | O-Health (voice-first clinical platform, private hospitals plus public pilots, 50,000+ consultations, YourStory Feb 2026). NHA–EkaCare doctor scribe (selected Nov 2026). Many hackathon projects (MedScribe AI, DataHealth AI, Swasthya Prakash) | **B/C** | Patient-side pre-consult intake in public OPDs not found deployed |
| Prescription understanding | Pharmacist (human); many hackathon prototypes | **A at scale / crowded** | No deployed product; idea is over-represented at hackathons |
| Reading practice + parent report | **Google Read Along** (formerly Bolo): offline, on-device speech, Hindi + 8 more languages, "30M+ kids"; teacher insights via Classroom. Wadhwani ORF (12.5M students, 2 states). Rocket Learning "Appu" (pilot) | **C/D** | Spoken report to a *non-literate parent* not found; adult-appropriate (ULLAS) reading tutor not found |
| Spoken English practice | SpeakX (10M+ claimed, $16M raised), Stimuler ($3.75M), Apna AI interviews (1.5M+) | **C/D** | Aimed at paying adults; school and shared-device contexts underserved |
| Kirana voice ledger | **Pilloo AI** (voice billing, 5 languages, launched by AP CM 2 Feb 2026), Khatabook, OkCredit, Vyapar, Paytm AI Soundbox (Oct 2025) | **C/D** | Voice-first entrants now exist; incumbents have distribution |
| PM-JAY navigator | Hospital finder, 14555 helpline, Arogya Mitra desks | **C** | Stale empanelment data is the real problem, not the interface |
| Farm advisory | Bharat-VISTAAR, Kisan e-Mitra, FarmerChat, KCC | **D** | Avoid |
| Scheme discovery | Haqdarshak (voice, 14+ languages, 7.6–9.3M families), myScheme bot, Jugalbandi | **D** | Avoid |

## Part 1b — Extra checks run on 28 Nov 2026 (beyond the agent file)

1. **Telangana Cyber Sarathi.** Published 6 Feb 2026, Hyderabad Mail. An AI voice agent from the Telangana Cyber Security Bureau. It asks follow-up questions, turns the conversation into a structured complaint, asks for screenshots on WhatsApp and registers the complaint on NCRP. It takes calls when 1930 human agents are busy. It was launched on a pilot basis; the bureau receives ~1,400 calls/day with 15 staff, and an NCRP registration can take up to 20 minutes. https://hyderabadmail.com/telangana-ai-voice-agent-cybercrime-complaints/
2. **1930 AI revamp.** The Home Minister directed an AI and multilingual revamp of the 1930 helpline (Asianet/NewKerala, 17 Jun 2026). https://newsable.asianetnews.com/india/amit-shah-orders-overhaul-of-cybercrime-helpline-1930-with-ai-languages-articleshow-xteg8ld
3. **ARMMAN FormBharo.** Dalmia, Midha, Doshi; arXiv 2608.06027, 6 Aug 2026.
   - A phone-call voice agent that fills antenatal/postnatal enrolment forms for low-income Hindi-speaking mothers, combining an LLM with deterministic rule-based validation.
   - Piloting with ARMMAN.
   - **Form completion fell by up to ~41 points when the LLM got real ASR transcripts instead of reference transcripts.** Rule-based controls recovered many of those errors, which let smaller models match frontier ones.
   - **Directly informs our architecture:** use an LLM only for extraction, with deterministic rules for decisions and validation.
   - https://arxiv.org/abs/2608.06027
4. **PFRDA Pension Sahayak.** Launched 22 Jun 2026. AI grievance portal replacing CGMS: voice or text in 22 languages via Bhashini, web/mobile/WhatsApp, auto-routing. **It covers subscribers of PFRDA-regulated schemes (NPS and APY), not NSAP social pensions.** https://www.policyedge.in/p/pfrda-launches-ai-powered-pension-sahayak-portal-for-pension-grievance-redressal ; https://caalley.com/news-updates/indian-news/filing-pension-complaints-gets-easier-as-pfrda-rolls-out-ai-enabled-pension-sahayak
5. **Kisan e-Mitra positioning.** Apolitical's case study says farmers previously had few avenues to learn why an instalment was delayed, and that e-Mitra could tell an individual farmer their payment status because PM-KISAN holds per-beneficiary records (https://apolitical.co/en/navigator/case-studies/kisan-e-mitra-indias-voice-enabled-ai-support-for-farmers). Wadhwani says replies use predefined templates filled with beneficiary data. **The implication: for PM-KISAN status, e-Mitra has a structural data advantage we cannot match. We should not compete on PM-KISAN status.**
6. **CSA Kisan Mitra helpline.** Human helpline, Andhra Pradesh and Telangana, FY23-24 to FY25-26, published 10 Apr 2026.
   - 2,393 cases; 82.9% resolved overall, but resolution varies widely by department.
   - Issue types include missing PM-KISAN payments (eKYC incomplete, Aadhaar not linked, land records, account on hold).
   - 88.3% of cases came through field coordinators.
   - **Evidence that an *assisted* model (helper plus a structured case) is what resolves these cases.**
   - https://csa-india.org/kisanmitra-3-years-annual-report2023-2026/
7. **Google Read Along.** Formerly Bolo, launched in India 2019. Speech is processed on-device, offline. Nine languages incl. Hindi, Marathi, Bengali, Tamil, Telugu, Urdu. Google reports 30M+ kids reached (Inverse/9to5Google). Teacher insights via Google Classroom. **A very strong incumbent for child reading practice.**
8. **Pilloo AI.** Voice billing and accounting agent, 5 Indian languages, launched by AP CM on 2 Feb 2026 (The Hindu via webjosh; BizzBuzz 3 Feb 2026).
9. **O-Health.** Voice-first clinical platform; 50,000+ consultations; private hospitals plus public pilots (YourStory brand post, Feb 2026, **sponsored content**). https://yourstory.com/2026/02/startup-showing-voice-first-ai-scale-clinical-care-root-cause-analysis

10. **Added after the independent review (28 Nov 2026):**
    - **UP "Kalyan Sathi"** (app + portal + helpline **14568**). A UP Social Welfare initiative specifically for old-age pension disbursal problems (~53 lakh pensioners), with an integrated command centre. Voice AI is not stated; it appears to be human-run. Outlook Money, 29 Feb 2024: https://www.outlookmoney.com/retirement/invest/life-insurance-pension-plan/up-launches-kalyan-sathi-initiative-to-bolster-delivery-of-pensions-to-senior-citizens. **So "no tool for stuck pensions" is false for UP.** The accurate claim is "no *voice self-diagnosis* that produces a counter-ready slip". It is also a potential partner.
    - **Tamil Nadu CM helpline AI chat + voice bot.** Announced, petitions and status tracking only, no DBT diagnosis (DT Next, upd. 9 Sep 2026): https://www.dtnext.in/news/tamilnadu/tamil-nadu-ai-to-help-track-status-of-cm-helpline-complaints. Separately, the **TN e-Sevai 2.0 "Vetri"** EOI for an AI services platform with IVRS (eGov, Oct 2026): https://egov.eletsonline.com/2026/10/tamil-nadu-ai-esevai-2-0-tnega-1000-services-vetri-platform/
    - **Bhashini × PNB MoU** (15 Jul 2026): voice in PNB channels, with an example of a pensioner checking a credit by voice. Planned. It narrows the "did my money come?" half of the gap, not the "why not / which office" half. https://organiser.org/2026/07/30/372660/bharat/bhashini-pnb-pact-destined-to-take-multilingual-ai-powered-banking-to-every-indian/
    - **CSC × Salesforce AI grievance platform** (Jul 2025, no voice, no DBT): https://www.tribuneindia.com/news/business/csc-collaborates-with-salesforce-to-revolutionise-grievance-redressal-across-rural-india
    - **The knowledge layer is commoditised in English:** Paytm and others publish DBT-rejection explainers (e.g. https://paytm.com/blog/banking/dbt-payment-rejection-reasons-troubleshooting/, 13 May 2026). The moat must be voice + personal case + counter-ready artefact + helper workflow, not "we know the reasons".
    - **Kisan e-Mitra's "95 lakh+ queries / 53 lakh farmers"** appears unchanged in Jul 2025 (PIB) and Mar 2026 (TelecomTalk). It is stale or plateaued; don't present it as current.
    - **Revised class for pensions:** B. Human channels exist in some states; voice channels are planned in TN and at PNB; **no deployed voice tool turns a status into cause → office → exact ask.** Trend: B → C within 12–24 months in some states.

## Part 1c — Lessons for differentiation
- **Do not build a voice front-end for one government portal.** The owning department is already building it (e-Mitra, Samadhan Didi, Pension Sahayak, 1930 revamp).
- **Build the citizen-side layer that spans departments** and produces something a *human at a counter* acts on. No department owns that layer.
- **Assisted mode is a moat, not a fallback.** CSA's 88.3% field-coordinator intake and Haqdarshak's 52,000 agents show that last-mile resolution runs through helpers.
- **Validation and honesty beat breadth.** Hackathon clones exist for almost every idea (HaqSetu, Sakhi, DawAI, MedScribe AI). The differentiator judges can't dismiss is **real-user test evidence plus a sharp, defended scope.**


_(Detailed appendix continues in `04_competitor_and_existing_solutions.md`.)_


<!-- ===== 05_voice_first_idea_opportunities.md ===== -->

# 05 — Voice-First Idea Opportunities (Phase 5a)

_20 different product opportunities drawn from files 02–04. Each has the 16 required fields. Evidence citations point to the detailed sources in files 03/04 and `SOURCES.md`. Labels: **[V]** = verified fact with a source; **[A]** = our assumption; **[J]** = our judgement._

**How to read this:** idea #1 is our Round 1 idea, rebuilt using the research ("Haq Saathi 2.0"). The original R1 version is scored separately as a baseline in file 06. Ideas #18–#20 come from SIH patterns. #20 is included deliberately as a **rejected** idea, to show the crowded-space test.

---

## Idea 1 — Haq Saathi 2.0: "DBT Payment Doctor" (cross-scheme stuck-payment decoder + Action Slip)
1. **Name:** Haq Saathi 2.0
2. **Problem:** Welfare payments stop or never arrive because of bank/Aadhaar/NPCI/KYC/life-certificate issues. The citizen sees a vague status or nothing at all, doesn't know which office can fix it, and makes repeated wasted trips.
3. **Target users:** NSAP old-age, widow and disability pensioners (3.09 cr, per the R1 text, to re-verify); PM-KISAN farmers whose status shows a "No" flag; SC/ST scholarship families (SIH25059); and the **helpers** who assist them (relatives, CSC VLEs, BC agents, ward members, ASHAs).
4. **Current alternatives:**
   - Repeated visits to bank, CSC, block and panchayat.
   - Helplines (155261, 1800-115-526).
   - NGOs (LibTech, MKSS, CSA Kisan Mitra).
   - PFMS/NPCI self-check portals.
   - Kisan e-Mitra (PM-KISAN only).
5. **Why current solutions fail:**
   - Status without remedy [V]: PFMS shows raw English strings like "UID is Disable for DBT".
   - The fix sits with a different office from the one that shows the status [V] (PFMS remedies doc; MicroSave 2021).
   - Of PM-KISAN beneficiaries, 34% missed ≥1 instalment, 55% didn't know why they missed it (denominator not stated), and 89% didn't know the toll-free grievance number [V] (MicroSave, pub. ~Aug 2022, n=13,166).
   - Bankers themselves confuse seeding with mapping [V] (Ideas for India 2019).
   - e-Mitra is PM-KISAN-only and web/app only. For pensions, human channels exist in some states (e.g. UP Kalyan Sathi helpline 14568, 2024) and voice channels are planned in TN and at PNB, but **no deployed voice tool turns a status into cause → office → exact ask** [V, absence-of-evidence search].
6. **Voice-first opportunity:** Users are elderly, often low-literate and biometric-excluded. Their situation is a *story* ("pension stopped since March, bank said something about Aadhaar"). Voice turns that story into a structured case, and a spoken explanation in dialect replaces a portal they cannot read. **The output is deliberately not voice** (a printed slip for the clerk), which is an honest split.
7. **Proposed solution:** A voice assistant (PWA; IVR later) that:
   - takes the story and any status text the user reads out (PFMS string, PM-KISAN flags, bank SMS);
   - asks ≤3 clarifying questions;
   - maps the case to a **deterministic failure taxonomy** built from the PFMS rejection-remedies document, PM-KISAN flags, NPCI mapper states and RBI's frozen-account circular;
   - explains the cause and fix by voice;
   - generates a **bilingual Action Slip** (user's language + English): the office, the exact request sentence, the form name and documents, plus a CPGRAMS-ready escalation draft if the fix isn't made in N days.
8. **Core features:**
   - (a) Voice intake in Hindi/Hinglish (+1 regional language) with confirm-back.
   - (b) Status-string decoder (spoken or pasted PFMS/NPCI/PM-KISAN text → cause code).
   - (c) Rule engine mapping cause → office → ask → documents.
   - (d) Bilingual Action Slip PDF + share.
   - (e) **Helper mode** (a CSC/BC/relative runs it for the beneficiary).
   - (f) Escalation draft.
9. **AI architecture:**
   - STT (Sarvam Saaras v4 codemix / browser Web Speech fallback).
   - LLM used **only for slot extraction** into a JSON schema.
   - Deterministic rules decide the cause (the FormBharo lesson: rules recover ASR errors).
   - Template-based TTS (Bulbul) with pre-rendered fixed prompts.
   - PDF generation.
   - Optional RAG over the curated remedy knowledge base for follow-up questions.
10. **Data requirements:** PFMS rejection-remedies PDF (public); PM-KISAN status flag definitions; NPCI mapper states; RBI inoperative-account circular (Dec 2024); NSAP guidelines; scholarship DBT guidance. **No government API is needed or assumed** [V: none verified public].
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** High. One flow ("old-age pension stopped → slip") is buildable in ~1.5 days, and the R1 prompt already specifies most of it.
13. **Impact:**
    - **Who:** pensioners, small farmers, scholarship students, and the CSC/BC operators who serve them.
    - **What changes:** 3+ trips → 1 trip to the right counter with the right sentence.
    - **Measure:** correct-next-step rate, trips to resolution, time to a correct answer, clerk comprehension of the slip.
14. **Competitors:** Kisan e-Mitra (C for PM-KISAN), PFMS/NPCI portals (text), Haqdarshak (discovery), Mobile Vaani (human), HaqSetu (hackathon prototype, text), Samadhan Didi (files complaints, no diagnosis), PFRDA Pension Sahayak (NPS/APY, not NSAP), UP Kalyan Sathi 14568 (human pension helpline), TN CM-helpline voice bot (announced, petitions only), Bhashini×PNB voice banking (planned).
15. **Differentiation:**
    - Cross-department and cross-scheme diagnosis.
    - Pension-first, where there is no voice competitor.
    - A counter-ready artefact.
    - Helper mode.
    - It complements e-Mitra (e-Mitra gives the PM-KISAN status; Haq Saathi tells the bank what to do).
16. **Round 3 potential:**
    - IVR/missed-call channel (Bhashini VoicERA or a partner's telephony KYC).
    - CSC/BC operator dashboard with case tracking and outcome logging.
    - Taxonomy expansion (ration eKYC, Ni-kshay Poshan, JSY maternity DBT, scholarships).
    - Operator feedback loop that improves rules.
    - NGO partnerships (CSA, Haqdarshak agents) for distribution.

## Idea 2 — Turant: cyber-fraud "golden hour" responder
1. **Name:** Turant
2. **Problem:** Fraud victims (especially seniors and rural users) don't report fast or correctly. Reporting needs a UTR, the fraudster's VPA and the bank, and needs both a 1930 call and an NCRP complaint/FIR.
3. **Target users:** UPI and investment fraud victims; seniors; family helpers.
4. **Current alternatives:** 1930 helpline, cybercrime.gov.in form, bank customer care, police station, state chatbots.
5. **Why current solutions fail:**
   - Only 18% know how to report on the portal (rural 12.6%) [V].
   - 1930 is understaffed by the Home Minister's own admission (Feb 2026) [V].
   - NCRP registration can take 20 min [V].
   - In Karnataka, 1.49 lakh calls to 1930 led to only 20,875 FIRs [V].
6. **Voice-first opportunity:** A panicking victim can say what happened in one breath. The assistant extracts the structured fields from speech and SMS.
7. **Proposed solution:** Voice + SMS paste → structured incident → NCRP-ready complaint text + bank dispute/freeze letter + a "call 1930 now, say this" script.
8. **Core features:** voice incident intake; SMS/UTR parser; NCRP-format output; bank letter; 1930 script; pre-fraud "is this a scam?" check.
9. **AI architecture:** STT → LLM extraction with regex validation for UTR/VPA/amount → templates; scam-check classifier via LLM plus a rules list from I4C advisories.
10. **Data requirements:** NCRP field schema (public form), I4C advisories, bank dispute templates.
11. **Technical difficulty:** Low–medium.
12. **MVP feasibility:** Very high.
13. **Impact:**
    - Faster, complete reporting; more freezes in the golden hour.
    - Measure: time from incident to a complete report; field completeness; % who also file an FIR.
    - Recovery depends on police and banks.
14. **Competitors:**
    - **Telangana Cyber Sarathi AI voice agent (pilot, Feb 2026)** [V].
    - MHA-ordered AI + multilingual 1930 revamp (Jun 2026) [V].
    - I4C–S4AI audio complaint classification (2025) [V].
    - Surat Cyber Mitra, Punjab Cyber Mittar, Rajasthan ABHAY, Karnataka 1930 WebBOT [V].
15. **Differentiation:** Citizen-side, works before the call connects, includes the bank letter. **Weak: government is actively building the same thing.**
16. **Round 3 potential:** Moderate. It risks being made obsolete by an MHA rollout; it would need a bank or NGO partner.

## Idea 3 — Ungli Nahi Chali: biometric/eKYC fallback navigator
1. **Name:** Ungli Nahi Chali ("the finger didn't work")
2. **Problem:** Elderly people and manual workers fail fingerprint/face eKYC and lose rations, pensions or PM-KISAN. Official fallbacks (iris, OTP, face, assisted eKYC, dealer bypass) exist on paper, but people and dealers don't know them.
3. **Target users:** Elderly people, manual labourers, people without an Aadhaar-linked mobile.
4. **Current alternatives:** Repeated CSC trips; activist escalation; a dealer bypass capped at 2/day [V].
5. **Why current solutions fail:** Fallbacks aren't known or applied [V] (DTE 2024); the face app is flaky [V] (Wire Jan 2026).
6. **Voice-first opportunity:** Explaining rights and options to someone who can't read the rules; drafting a request.
7. **Proposed solution:** Voice Q&A → "your options" → a request letter to the DSO/SDM/CSC.
8. **Core features:** scenario intake; rights explainer; letter generator; nearest-office info.
9. **AI architecture:** STT + extraction + rules + templates.
10. **Data requirements:** UIDAI/PDS/PM-KISAN eKYC exception rules (state-specific).
11. **Technical difficulty:** Low–medium.
12. **MVP feasibility:** High.
13. **Impact:** Prevents benefit loss, but **the physical fix is outside the product**, so impact is hard to measure.
14. **Competitors:** None voice-first [A]; official FAQs.
15. **Differentiation:** Moderate. **[J] Best absorbed as a cause branch inside Idea 1.**
16. **Round 3 potential:** Limited on its own.

## Idea 4 — Arzi Bolo: voice-to-grievance petition
1. **Name:** Arzi Bolo
2. **Problem:** Filing a well-formed grievance needs the right department, category and formal writing.
3. **Target users:** Low-literacy citizens.
4. **Current alternatives:** CPGRAMS, state CM helplines, paid application writers [A].
5. **Why current solutions fail:** Writing and categorising is hard.
6. **Voice-first opportunity:** Speaking a story in dialect is easier than writing.
7. **Proposed solution:** Voice → structured petition → CPGRAMS text/PDF.
8. **Core features:** intake, categorisation, petition drafting, tracking reminder.
9. **AI architecture:** STT + LLM drafting.
10. **Data requirements:** CPGRAMS category tree.
11. **Technical difficulty:** Low.
12. **MVP feasibility:** Very high.
13. **Impact:** Diffuse; resolution depends on departments.
14. **Competitors:** **Samadhan Didi** (DARPG + Bhashini voice bot on CPGRAMS, 30 May 2026) [V]; PFRDA Pension Sahayak (voice, 22 languages) [V].
15. **Differentiation:** Low. Government shipped this in 2026.
16. **Round 3 potential:** Low. **[J] Keep only as an escalation module inside Idea 1.**

## Idea 5 — Bolkhata: kirana voice udhaar (credit) ledger
1. **Name:** Bolkhata
2. **Problem:** Shopkeepers record credit and sales while weighing and packing; typing is slow and notebooks get lost.
3. **Target users:** Kirana and micro-shop owners.
4. **Current alternatives:** Paper bahi-khata, Khatabook, OkCredit, Vyapar.
5. **Why current solutions fail:** Tap/type-first [A]; owners lack time to learn tools [V] (Flourish/60 Decibels 2022).
6. **Voice-first opportunity:** Hands are busy, and "Ramesh ke 240 likh do" is faster than typing. This is the purest "voice beats typing" case.
7. **Proposed solution:** Voice → ledger entry → WhatsApp reminder to the customer.
8. **Core features:** voice entry; customer matching; balance query by voice; reminders.
9. **AI architecture:** STT + entity extraction + fuzzy name matching.
10. **Data requirements:** None external.
11. **Technical difficulty:** Low.
12. **MVP feasibility:** Very high.
13. **Impact:** Time saved; fewer disputes. Convenience rather than exclusion.
14. **Competitors:** **Pilloo AI** (voice billing, 5 languages, AP launch 2 Feb 2026) [V], Khatabook (bot reminder calls), Paytm AI Soundbox [V].
15. **Differentiation:** Weak against funded players.
16. **Round 3 potential:** Commercial potential, but crowded.

## Idea 6 — Mazdoori Kahan: rural wage-credit checker
1. **Name:** Mazdoori Kahan ("where are my wages")
2. **Problem:** Job-guarantee workers can't tell whether wages arrived. 36% visited the bank just to check [V] (LibTech 2020).
3. **Target users:** Rural casual workers (VB-G RAM G from 1 Jul 2026).
4. **Current alternatives:** Bank visits, rozgar sevaks, NGOs.
5. **Why current solutions fail:** The MIS is expert-only; the scheme is mid-transition [V].
6. **Voice-first opportunity:** Low-literacy users.
7. **Proposed solution:** Voice status lookup + explanation.
8. **Core features:** job-card lookup, payment explanation, rejection decoder.
9. **AI architecture:** STT + data scrape + rules.
10. **Data requirements:** New-scheme MIS (unknown availability) [A].
11. **Technical difficulty:** Medium–high (data).
12. **MVP feasibility:** Low.
13. **Impact:** High if the data is accessible.
14. **Competitors:** Mobile Vaani (IVR, human).
15. **Differentiation:** Possible, but blocked by data.
16. **Round 3 potential:** **[J] Fold the rejection-decoder logic into Idea 1's taxonomy later.**

## Idea 7 — Visit Bolo: ASHA home-visit voice-to-form
1. **Name:** Visit Bolo
2. **Problem:** ASHAs and ANMs record each visit on paper, then re-enter it across many apps. One ASHA uses 7 apps; 200 TB entries took ~2 days [V] (New Lines, Mar 2026); AP ANMs handled ~40 apps [V].
3. **Target users:** ~1M ASHAs and ANMs.
4. **Current alternatives:** Paper registers, then ANMOL/RCH/Ni-kshay/U-WIN entry; family members help.
5. **Why current solutions fail:** English-heavy forms, timeouts, no save, too many apps [V].
6. **Voice-first opportunity:** Speak one natural account ("BP 140/90, swelling in feet, 7th month") and get structured fields with danger-sign flags.
7. **Proposed solution:** Hindi voice note → ANC visit JSON (RCH-like fields) → read-back confirmation → danger-sign referral flag → CSV export.
8. **Core features:** voice capture; field extraction; numeric read-back; danger-sign rules; offline queue.
9. **AI architecture:** STT + schema extraction + deterministic validation + rules (the FormBharo pattern).
10. **Data requirements:** RCH ANC field list; MoHFW danger-sign thresholds.
11. **Technical difficulty:** Medium (number accuracy is safety-critical).
12. **MVP feasibility:** High.
13. **Impact:** Time and errors per record. But **without a write-back into government apps, voice only removes the paper step** [J].
14. **Competitors:** **ARMMAN FormBharo** (voice form-filling agent, pilot, Aug 2026) [V]; Sakhi and Dendrite (hackathon) [V]; ASHABot/HealthVaani (information, not forms).
15. **Differentiation:** Moderate (field worker vs FormBharo's mother-facing enrolment call).
16. **Round 3 potential:** High in theory (B2G), but integration needs NHM approval. **Validation needs real ASHAs**, which is hard this weekend.

## Idea 8 — Pehle Bolo: OPD patient voice intake
1. **Name:** Pehle Bolo ("speak first")
2. **Problem:** About 2-minute OPD consults [V] leave no time for history; non-smartphone patients struggle with digital registration [V].
3. **Target users:** Low-literacy, elderly and migrant patients at district hospitals and PHCs.
4. **Current alternatives:** Rushed verbal history; a relative interprets.
5. **Why current solutions fail:** Smartphone/OTP prerequisites; language mismatch [V].
6. **Voice-first opportunity:** The patient can't type or read; a 5–6 question spoken interview in the waiting area.
7. **Proposed solution:** Kiosk/phone voice interview → one-screen English summary for the doctor (no triage, no advice).
8. **Core features:** symptom interview; medicines and allergies; summary; queue-token link.
9. **AI architecture:** STT + LLM extraction + templated summary.
10. **Data requirements:** None external.
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** High.
13. **Impact:** Better consult quality; measured by summary accuracy and completeness. Validation is mock-only this weekend.
14. **Competitors:** O-Health (private plus public pilots) [V]; NHA–EkaCare doctor scribe (selected Nov 2026) [V]; many hackathon projects [V].
15. **Differentiation:** Patient-side, as the "front door" to the scribe. Moderate.
16. **Round 3 potential:** Medium; needs a hospital partner.

## Idea 9 — Dawa Samjho: prescription teach-back companion
1. **Name:** Dawa Samjho ("understand your medicine")
2. **Problem:** 36.8% of patients/caregivers poorly understood their prescription; only 40% understood frequency [V] (Kolkata, IJP 2025).
3. **Target users:** Elderly and low-literacy patients and caregivers.
4. **Current alternatives:** Pharmacist explanation, family members, memory.
5. **Why current solutions fail:** Handwriting; literacy-assuming reminder apps.
6. **Voice-first opportunity:** The patient can't read the prescription.
7. **Proposed solution:** Photo of a printed prescription → caregiver confirms the schedule → voice explanation → teach-back quiz → reminder calls.
8. **Core features:** OCR; mandatory human confirmation; voice explanation; teach-back.
9. **AI architecture:** OCR + LLM parse + rules + TTS.
10. **Data requirements:** Drug name list.
11. **Technical difficulty:** Medium (OCR, safety).
12. **MVP feasibility:** High.
13. **Impact:** Teach-back correctness before and after (easy to test with grandparents).
14. **Competitors:** No deployed product, but **many hackathon prototypes** (e.g. DawAI) [V].
15. **Differentiation:** Low novelty for judges.
16. **Round 3 potential:** Medium; liability concerns.

## Idea 10 — Ayushman Raah: PM-JAY coverage and hospital navigator
1. **Name:** Ayushman Raah
2. **Problem:** Families don't know whether they're covered or which empanelled hospital will treat them. 3 in 4 grievances involved demands for payment [V].
3. **Target users:** PM-JAY households; seniors 70+.
4. **Current alternatives:** Hospital finder, 14555, Arogya Mitra desks.
5. **Why current solutions fail:** Stale empanelment lists; web tools need literacy [V].
6. **Voice-first opportunity:** A complex natural-language question.
7. **Proposed solution:** Voice Q&A over district empanelment + "if asked to pay" script.
8. **Core features:** coverage check guidance; hospital search; rights script.
9. **AI architecture:** STT + RAG over scraped lists.
10. **Data requirements:** Empanelment and package lists (stale).
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** Medium.
13. **Impact:** High if the data were accurate; otherwise risky.
14. **Competitors:** NHA tools; NHA–Sarvam outbound agents [V].
15. **Differentiation:** Weak; the data layer is the real problem.
16. **Round 3 potential:** Medium.

## Idea 11 — Maa Suraksha: maternal danger-sign red-flag checker
1. **Name:** Maa Suraksha
2. **Problem:** Families miss pregnancy danger signs and delay going to hospital.
3. **Target users:** Low-income pregnant women and families.
4. **Current alternatives:** ASHA visits, Kilkari push calls (~68–78M reached) [V].
5. **Why current solutions fail:** Push-only; can't answer an in-the-moment question [V].
6. **Voice-first opportunity:** Low literacy; phone is the proven channel [V] (mMitra RCT).
7. **Proposed solution:** Red-flag-only voice checker → "go now / call 108".
8. **Core features:** symptom intake; clinician-reviewed rule list; escalation.
9. **AI architecture:** STT + rules (no LLM advice).
10. **Data requirements:** MoHFW danger-sign list.
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** Medium.
13. **Impact:** Potentially life-saving, but **cannot be validated with real users ethically this weekend**.
14. **Competitors:** Kilkari, ARMMAN, ASHABot.
15. **Differentiation:** Moderate.
16. **Round 3 potential:** Needs clinical partners. **Very high safety risk.**

## Idea 12 — Padh Ke Sunao: reading coach that speaks the progress report to non-literate parents and adult learners
1. **Name:** Padh Ke Sunao ("read it to me")
2. **Problem:** Only 23.4% of Std III children read Std II text [V] (ASER 2024). First-generation learners have no one at home who can listen and correct. ~4.03 crore ULLAS adult learners have no voice tutor [V].
3. **Target users:** Children of non-literate parents; adult learners.
4. **Current alternatives:** Google Read Along (offline, on-device, 9 languages, 30M+ kids) [V]; tuition; older siblings.
5. **Why current solutions fail:** Read Along is child-facing; a spoken report to a non-literate parent was not found; no adult-appropriate tutor found [V/A].
6. **Voice-first opportunity:** Reading aloud *is* the task; the parent can't read a text report.
7. **Proposed solution:** Child or adult reads a passage → alignment scoring (WCPM, missed words) → **voice note in the parent's language**: "Riya read 32 words a minute; she struggles with matras; ask her to read this line again".
8. **Core features:** passage library (child + adult-life content); ASR alignment; parent voice report; weekly progress.
9. **AI architecture:** STT with word timestamps + forced alignment + rules + TTS.
10. **Data requirements:** Graded passages (open: Pratham StoryWeaver [A]).
11. **Technical difficulty:** Medium (child-speech ASR accuracy).
12. **MVP feasibility:** High.
13. **Impact:** Reading fluency gains; parent engagement. Testable with consent.
14. **Competitors:** Read Along (strong), Wadhwani ORF, Rocket Learning Appu.
15. **Differentiation:** The parent-report angle is narrow and a big incumbent could add it quickly.
16. **Round 3 potential:** Medium–high; DPDP child-consent burden.

## Idea 13 — Bol English: spoken English practice for vernacular-medium students
1. **Name:** Bol English
2. **Problem:** Low-income students lack a safe, affordable way to practise speaking English [V] (Delhi schools study, Jan 2026).
3. **Target users:** Government and low-fee school students; ITI students; job seekers.
4. **Current alternatives:** SpeakX, Stimuler, Apna AI interviews, Duolingo [A].
5. **Why current solutions fail:** Aimed at paying adults; not designed for shared devices or classrooms.
6. **Voice-first opportunity:** Speaking is the skill.
7. **Proposed solution:** Role-play conversations with Hindi scaffolding and feedback.
8. **Core features:** scenarios; pronunciation/fluency feedback; teacher summary.
9. **AI architecture:** STT + LLM + TTS (well-trodden).
10. **Data requirements:** None.
11. **Technical difficulty:** Low.
12. **MVP feasibility:** Very high.
13. **Impact:** Confidence and fluency; easy to test.
14. **Competitors:** SpeakX (10M+ claimed, $16M raised), Stimuler ($3.75M) [V].
15. **Differentiation:** Weak; a well-funded category. "AI English tutor" reads as generic.
16. **Round 3 potential:** Commercial, but crowded.

## Idea 14 — Ration Saathi: migrant ration-portability (ONORC) assistant
1. **Name:** Ration Saathi
2. **Problem:** Migrants are refused rations in host states or lose them through eKYC deletions [V partial] (DTE 2024).
3. **Target users:** Inter-state migrant families.
4. **Current alternatives:** Mera Ration app, dealer discretion, home visits.
5. **Why current solutions fail:** Language mismatch with the host state; low literacy [A].
6. **Voice-first opportunity:** Moderate.
7. **Proposed solution:** Voice entitlement explainer + refusal script + complaint.
8. **Core features:** entitlement Q&A; refusal decoder; complaint draft.
9. **AI architecture:** STT + rules.
10. **Data requirements:** State PDS rules.
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** Medium.
13. **Impact:** Food security. Evidence base is thin in our research.
14. **Competitors:** Mera Ration (not voice) [A].
15. **Differentiation:** Possible.
16. **Round 3 potential:** **[J] A natural later branch of Idea 1's taxonomy (ration eKYC).**

## Idea 15 — Kaarigar Catalogue: artisan voice-to-ONDC listing
1. **Name:** Kaarigar Catalogue
2. **Problem:** Artisans can't write product listings.
3. **Target users:** Artisans and micro-sellers.
4. **Current alternatives:** ONDC Sahayak WhatsApp bot (5 languages), seller apps, DigiHaat [V headline].
5. **Why current solutions fail:** Text-first [A].
6. **Voice-first opportunity:** Describe a product by voice.
7. **Proposed solution:** Voice + photo → catalogue JSON.
8. **Core features:** description, pricing help, listing export.
9. **AI architecture:** STT + LLM + vision.
10. **Data requirements:** ONDC schema.
11. **Technical difficulty:** Low–medium.
12. **MVP feasibility:** High.
13. **Impact:** Weak evidence of a "real and frequent" problem [J].
14. **Competitors:** ONDC Sahayak, seller-app tools.
15. **Differentiation:** Moderate.
16. **Round 3 potential:** Medium.

## Idea 16 — Shramik Card: construction-worker welfare-board registration assistant
1. **Name:** Shramik Card
2. **Problem:** Eligible workers miss BOCW registration while ineligible people get registered [V] (CAG Karnataka 2025).
3. **Target users:** Construction workers.
4. **Current alternatives:** Seva Sindhu-type portals, agents.
5. **Why current solutions fail:** Employer certificates; validation gaps.
6. **Voice-first opportunity:** Moderate (low literacy).
7. **Proposed solution:** Voice eligibility check + document checklist.
8. **Core features:** eligibility, checklist, renewal reminders.
9. **AI architecture:** STT + rules.
10. **Data requirements:** State board rules.
11. **Technical difficulty:** Low.
12. **MVP feasibility:** Medium.
13. **Impact:** The bottleneck is not the interface [J].
14. **Competitors:** State portals.
15. **Differentiation:** Weak.
16. **Round 3 potential:** Low.

## Idea 17 — Suno Kitaab: accessible-textbook voice tutor for visually impaired students
1. **Name:** Suno Kitaab ("listen to the book")
2. **Problem:** 52.6% of DIKSHA learning activities were inaccessible to screen readers (80% in maths) [V] (Vidhi, 2021, may be dated).
3. **Target users:** Blind and low-vision students.
4. **Current alternatives:** Screen readers, DAISY, NGOs.
5. **Why current solutions fail:** Diagrams, equations and tables aren't described.
6. **Voice-first opportunity:** Essential, but users are expert screen-reader users; the gap is content.
7. **Proposed solution:** Voice Q&A over one NCERT chapter with figure descriptions.
8. **Core features:** chapter Q&A; figure narration; equation reading.
9. **AI architecture:** RAG + vision LLM + TTS.
10. **Data requirements:** NCERT PDFs.
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** Medium.
13. **Impact:** Real, but **validation needs VI users**, which is unlikely this weekend.
14. **Competitors:** Screen readers; Sugamya Pustakalaya [A].
15. **Differentiation:** Moderate.
16. **Round 3 potential:** Medium.

## Idea 18 — Shikayat Lok: voice civic-issue reporting (SIH25031 / SIH1291 pattern)
1. **Name:** Shikayat Lok
2. **Problem:** Citizens can't easily report potholes, water leaks or garbage in their language [V: SIH PS framing].
3. **Target users:** Urban and rural residents.
4. **Current alternatives:** Municipal apps, CPGRAMS, Swachhata app [A].
5. **Why current solutions fail:** Forms; language.
6. **Voice-first opportunity:** A voice note plus auto-location is faster.
7. **Proposed solution:** Voice + photo → categorised geotagged ticket.
8. **Core features:** voice note, category extraction, routing, voice status check.
9. **AI architecture:** STT + LLM classification.
10. **Data requirements:** Municipal department map.
11. **Technical difficulty:** Low.
12. **MVP feasibility:** Very high.
13. **Impact:** Depends on municipal follow-through.
14. **Competitors:** Samadhan Didi (CPGRAMS voice) [V], municipal apps [A], many SIH teams.
15. **Differentiation:** Low; a very common hackathon idea.
16. **Round 3 potential:** Low without a municipal partner.

## Idea 19 — Haq Jaano: know-your-rights voice navigator with Tele-Law hand-off (SIH1283 pattern)
1. **Name:** Haq Jaano
2. **Problem:** Low legal literacy; legal aid is sought in only ~1 of 100 criminal cases [V weak] (Deccan Herald quoting Justice Lalit).
3. **Target users:** Marginalised citizens.
4. **Current alternatives:** Tele-Law (50 lakh+ beneficiaries, assisted) [V]; NALSA 15100.
5. **Why current solutions fail:** Appointment-based; intimidating.
6. **Voice-first opportunity:** Describe the situation; hear your rights.
7. **Proposed solution:** Voice triage → rights explainer → Tele-Law booking draft.
8. **Core features:** issue classification; rights cards; hand-off.
9. **AI architecture:** STT + RAG over legal-aid content.
10. **Data requirements:** NALSA/Tele-Law content.
11. **Technical difficulty:** Medium.
12. **MVP feasibility:** Medium.
13. **Impact:** Hard to measure; **legal-accuracy liability**.
14. **Competitors:** Tele-Law, NALSA, legal chatbots [A].
15. **Differentiation:** Moderate.
16. **Round 3 potential:** Medium; high risk.

## Idea 20 (rejected on purpose) — Kisan Voice Advisory: crop/pest/weather voice agent (SIH25010/25030/25074/25076)
1. **Name:** Kisan Voice Advisory
2. **Problem:** Farmers want local-language agronomy advice; SIH asked four times in 2025 [V].
3. **Target users:** Farmers.
4. **Current alternatives:** **Bharat-VISTAAR "Bharati" on 155261**, Digital Green FarmerChat (~3M farmers), Kisan e-Mitra, KCC, KissanAI [V].
5. **Why current solutions fail:** Partial regional coverage on phone (VISTAAR Phase I is Hindi/English).
6. **Voice-first opportunity:** Real.
7. **Proposed solution:** —
8. **Core features:** —
9. **AI architecture:** —
10. **Data requirements:** —
11. **Technical difficulty:** —
12. **MVP feasibility:** —
13. **Impact:** —
14. **Competitors:** Strong and government-backed.
15. **Differentiation:** **None credible for a student team** [J].
16. **Round 3 potential:** —

**Verdict:** reject. This shows the principle that **SIH recurrence ≠ unmet need** (file 02 §1.3).


<!-- ===== 06_idea_scoring_and_ranking.md ===== -->

# 06 — Idea Scoring and Ranking (Phase 5b)

_Weighted framework as specified. Each idea is scored on each criterion's own scale (e.g. 0–15 for Severity). Totals were computed in code (`score.py` logic reproduced in the appendix), not by hand. Scored 28 Nov 2026 by the main research session; an independent red-team review is summarised in file 09._

## 1. Framework

| Criterion | Weight | What a top score requires |
|---|---:|---|
| Problem severity and real-world importance | 15 | Recent, sourced evidence of large-scale, recurring harm to people least able to work around it |
| Unmet need and competitor gap | 15 | Class A/B in file 04; no government or funded incumbent covering the same job |
| Importance of voice to the solution | 15 | Users can't read or type the system's language, *and* the input is a story or the task itself is speech |
| Innovation and differentiation | 15 | A specific mechanism no competitor has. Not "X but with voice" |
| Technical feasibility | 10 | Needs no unavailable data or API; risks such as ASR errors are designed around |
| Hackathon MVP feasibility | 10 | One flow in ~1.5 build days, keyless Demo Mode, a ≤3-min demo that judges get instantly |
| Real-world impact and measurability | 10 | Clear beneficiaries, a measurable before/after, and **real-user validation possible this weekend** |
| Round 3 scalability and future potential | 10 | A credible path to a fuller product plus a distribution channel |

**Automatic penalties applied:**
- LLM-wrapper ideas: −innovation.
- "A website would do": −voice.
- Government already shipping the same thing: −gap and −innovation.
- Validation impossible this weekend: −impact.
- Unsafe for real users: −impact.

## 2. Ranking (all 21 entries, including the R1 baseline)

| Rank | # | Idea | Sev /15 | Gap /15 | Voice /15 | Innov /15 | Tech /10 | MVP /10 | Impact /10 | R3 /10 | **Total /100** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Haq Saathi 2.0 (DBT Payment Doctor) | 14 | 11 | 13 | 11 | 9 | 9 | 8 | 8 | **83** |
| 2 | 12 | Padh Ke Sunao (reading coach + parent report) | 13 | 7 | 15 | 8 | 7 | 9 | 8 | 8 | **75** |
| 3 | R1 | Haq Saathi as submitted in Round 1 (baseline) | 14 | 8 | 13 | 8 | 7 | 7 | 8 | 7 | **72** |
| 4 | 7 | Visit Bolo (ASHA voice-to-form) | 13 | 9 | 11 | 9 | 7 | 8 | 6 | 9 | **72** |
| 5 | 8 | Pehle Bolo (OPD patient voice intake) | 11 | 9 | 13 | 8 | 8 | 9 | 6 | 7 | **71** |
| 6 | 2 | Turant (cyber-fraud golden hour) | 14 | 7 | 13 | 7 | 8 | 9 | 7 | 5 | **70** |
| 7 | 9 | Dawa Samjho (prescription teach-back) | 11 | 9 | 12 | 6 | 7 | 8 | 8 | 7 | **68** |
| 8 | 13 | Bol English (spoken English practice) | 9 | 5 | 15 | 5 | 9 | 10 | 7 | 8 | **68** |
| 9 | 3 | Ungli Nahi Chali (eKYC fallback navigator) | 12 | 10 | 10 | 8 | 8 | 8 | 5 | 5 | **66** |
| 10 | 5 | Bolkhata (kirana voice ledger) | 7 | 6 | 14 | 6 | 9 | 10 | 6 | 7 | **65** |
| 11 | 11 | Maa Suraksha (maternal red-flag checker) | 14 | 8 | 13 | 7 | 6 | 7 | 4 | 6 | **65** |
| 12 | 6 | Mazdoori Kahan (wage-credit checker) | 12 | 10 | 12 | 8 | 4 | 4 | 6 | 6 | **62** |
| 13 | 10 | Ayushman Raah (PM-JAY navigator) | 12 | 9 | 10 | 7 | 5 | 6 | 6 | 6 | **61** |
| 14 | 14 | Ration Saathi (ONORC migrant rations) | 11 | 8 | 11 | 7 | 6 | 7 | 5 | 6 | **61** |
| 15 | 17 | Suno Kitaab (VI textbook tutor) | 10 | 9 | 11 | 8 | 6 | 7 | 4 | 6 | **61** |
| 16 | 19 | Haq Jaano (know-your-rights + Tele-Law) | 10 | 8 | 12 | 7 | 6 | 6 | 4 | 6 | **59** |
| 17 | 15 | Kaarigar Catalogue (artisan voice listing) | 7 | 7 | 10 | 7 | 8 | 9 | 4 | 6 | **58** |
| 18 | 4 | Arzi Bolo (voice grievance petition) | 9 | 4 | 12 | 4 | 9 | 9 | 5 | 4 | **56** |
| 19 | 18 | Shikayat Lok (voice civic issue reporting) | 8 | 4 | 11 | 4 | 9 | 9 | 4 | 4 | **53** |
| 20 | 16 | Shramik Card (BOCW registration) | 10 | 8 | 9 | 5 | 6 | 6 | 4 | 4 | **52** |
| 21 | 20 | Kisan Voice Advisory (rejected) | 11 | 2 | 13 | 2 | 7 | 8 | 5 | 3 | **51** |

## 3. Sensitivity check — does the ranking depend on the weights?

Normalised criterion scores re-weighted five ways (top five shown):

| Weighting scheme | 1st | 2nd | 3rd | 4th | 5th |
|---|---|---|---|---|---|
| Given weights (15/15/15/15/10/10/10/10) | #1 (83) | #12 (75) | #R1 (72) | #7 (72) | #8 (71) |
| Equal weights (12.5 each) | #1 (83) | #12 (76) | #7 (72) | #R1 (72) | #8 (72) |
| Novelty-heavy (gap 25, innov 25, rest scaled) | #1 (80) | #7 (68) | #12 (68) | #8 (67) | #R1 (66) |
| Build-and-test-heavy (mvp 20, impact 20, tech 15) | #1 (84) | #12 (78) | #13 (76) | #2 (74) | #8 (74) |
| Investor lens (sev 20, gap 20, r3 20) | #1 (82) | #7 (74) | #12 (74) | #R1 (72) | #8 (69) |

**Reading:**
- **#1 Haq Saathi 2.0 ranks first under every weighting**, with a 4–12 point lead. So the *weights* aren't driving the result.
- The *raw scores* are still our judgement, and idea #1 was refined *after* we saw the research. That risks anchoring in its favour, so it was challenged by an independent reviewer (file 09 §6).
- #12 (reading coach) and #7 (ASHA voice-to-form) are the consistent runners-up.
- #13 (spoken English) and #2 (fraud) rise only when buildability is weighted heavily. They are easy to build but weakly differentiated.

## 4. Score rationale (evidence for each score)

Format: **Sev / Gap / Voice / Innov / Tech / MVP / Impact / R3**, with the reason for each. Sources are in files 03/04 and SOURCES.md.

### #1 Haq Saathi 2.0 — 83
- **Sev 14:**
  - 34% of PM-KISAN beneficiaries missed ≥1 instalment, 55% didn't know why (denominator not stated), 89% didn't know the grievance number (MicroSave, n=13,166).
  - 30.18 lakh unseeded (Lok Sabha, Feb 2026); 48 lakh+ without eKYC (RTI, Jan 2026).
  - Odisha's NSAP payments (~20 lakh beneficiaries) were disrupted Apr–Jun 2026 by a state software failure; Rajasthan cancelled 13.54 lakh pensions.
  - Not 15 because the 34%/55% figures date from 2022.
- **Gap 11:**
  - Pensions and cross-scheme diagnosis are B: no deployed *voice* diagnostic was found, though human helplines exist (UP 14568).
  - PM-KISAN status is C because of Kisan e-Mitra.
  - Government is moving: Samadhan Didi files complaints; Pension Sahayak covers NPS/APY, not NSAP; a Tamil Nadu helpline is planned.
- **Voice 13:**
  - Elderly, low-literacy, biometric-excluded users; the input is a story.
  - Not 15 because the key output (the slip) is paper, and a trained human at a CSC could do the same diagnosis.
- **Innov 11:**
  - A cross-department "status → office → exact ask" decoder, a counter-ready bilingual artefact, and helper mode.
  - Not higher because HaqSetu (hackathon, Jun 2026) did a text version.
- **Tech 9:** Deterministic taxonomy from the public PFMS remedies doc; no API needed; the LLM only extracts (FormBharo lesson).
- **MVP 9:** R1 prompt already specifies the flow; Demo Mode is easy.
- **Impact 8:**
  - Measurable (correct next step, trips, clerk comprehension).
  - Testable with campus staff's families and a bank or BC agent.
  - Not 10 because real stuck-pension cases this weekend are uncertain.
- **R3 8:** IVR, operator dashboard, scheme expansion, NGO/CSC distribution. Depends on partnerships.

### R1 baseline (Haq Saathi as submitted) — 72
Same problem, so **Sev 14** and **Voice 13**. The differences:
- **Gap 8:** It leads with PM-KISAN, putting it head-on against Kisan e-Mitra, which has per-farmer data.
- **Innov 8:** The decision table has 7 rules, including an unverified "IFSC changed" cause, and no status-string decoder or helper mode.
- **Tech 7 / MVP 7:** Spec scope risk: 4 languages, offline on-device ASR, noise meter, A5 PDF and WhatsApp in 2.5 days.
- **Impact 8:** The R1 KPIs were good, but some were too ambitious (60% restored in 60 days) for what the tool controls.
- **R3 7.**

### #12 Padh Ke Sunao — 75
- **Sev 13:** ASER 2024 found 23.4% of Std III children read Std II text; ~4 cr ULLAS adult learners.
- **Gap 7:** Google Read Along is offline, on-device, Hindi + 8 languages, 30M+ kids; Wadhwani ORF at state scale. Only the parent-report and adult angles are open.
- **Voice 15:** Reading aloud *is* the task.
- **Innov 8:** The spoken report to a non-literate parent is new, but narrow and easy for an incumbent to copy.
- **Tech 7:** Child-speech ASR and alignment accuracy is a real risk.
- **MVP 9.**
- **Impact 8:** Testable with consent; measurable WCPM and parent recall.
- **R3 8.**

### #7 Visit Bolo — 72
- **Sev 13:** 7 apps; 2 days for 200 records; ~40 apps in AP.
- **Gap 9:** ARMMAN FormBharo voice form-filling pilot (Aug 2026), Sakhi and Dendrite prototypes, ASHABot/HealthVaani.
- **Voice 11:** Essential for low-literacy workers, but the deepest fix is interoperability.
- **Innov 9.**
- **Tech 7:** Misheard vitals are safety-critical.
- **MVP 8.**
- **Impact 6:** Needs real ASHAs to validate. Without write-back into government apps, it only removes the paper step.
- **R3 9:** Huge B2G potential if NHM integration is achieved.

### #8 Pehle Bolo — 71
- **Sev 11:** ~2-min consults; registration exclusion (one blog, anecdotal).
- **Gap 9:** O-Health, NHA–EkaCare scribe (doctor side), many prototypes.
- **Voice 13.**
- **Innov 8.**
- **Tech 8.**
- **MVP 9.**
- **Impact 6:** Mock validation only; needs a hospital partner.
- **R3 7.**

### #2 Turant — 70
- **Sev 14:** ₹22,495 cr lost in 2025; seniors ₹4,005 cr.
- **Gap 7:** Telangana Cyber Sarathi AI voice agent pilot; MHA-ordered AI + multilingual 1930 revamp; four state chatbots; I4C–S4AI.
- **Voice 13:** Panic, speech is faster.
- **Innov 7.**
- **Tech 8.**
- **MVP 9.**
- **Impact 7:** Reporting completeness is measurable; recovery isn't in our control.
- **R3 5:** Government is building the national version.

### #9 Dawa Samjho — 68
- **Sev 11:** 36.8% poor prescription understanding.
- **Gap 9:** None deployed at scale.
- **Voice 12.**
- **Innov 6:** Over-represented at hackathons (DawAI etc.).
- **Tech 7:** OCR and dose safety.
- **MVP 8.**
- **Impact 8:** Teach-back is easy to test.
- **R3 7.**

### #13 Bol English — 68
- **Sev 9:** Opportunity cost, not exclusion.
- **Gap 5:** SpeakX 10M+ claimed users, Stimuler funded.
- **Voice 15.**
- **Innov 5:** Generic "AI tutor".
- **Tech 9.**
- **MVP 10.**
- **Impact 7.**
- **R3 8:** A commercial market exists.

### #3 Ungli Nahi Chali — 66
- **Sev 12.**
- **Gap 10:** Fallbacks are unknown to users and dealers.
- **Voice 10:** It can't fix a fingerprint.
- **Innov 8.**
- **Tech 8.**
- **MVP 8.**
- **Impact 5:** The physical fix is outside the product.
- **R3 5.**
- **→ Absorbed into #1 as a cause branch.**

### #5 Bolkhata — 65
- **Sev 7:** Convenience.
- **Gap 6:** Pilloo AI launched Feb 2026; Khatabook, OkCredit, Paytm.
- **Voice 14:** Busy hands.
- **Innov 6.**
- **Tech 9.**
- **MVP 10.**
- **Impact 6.**
- **R3 7.**

### #11 Maa Suraksha — 65
- **Sev 14:** Life-threatening.
- **Gap 8:** Kilkari is push-only.
- **Voice 13.**
- **Innov 7.**
- **Tech 6.**
- **MVP 7.**
- **Impact 4:** Cannot ethically test with real pregnant users; very high liability.
- **R3 6.**

### #6 Mazdoori Kahan — 62
- **Sev 12.**
- **Gap 10.**
- **Voice 12.**
- **Innov 8.**
- **Tech 4:** No data access; the scheme is mid-transition to VB-G RAM G.
- **MVP 4.**
- **Impact 6.**
- **R3 6.**

### #10 Ayushman Raah — 61
- **Sev 12.**
- **Gap 9.**
- **Voice 10:** The data layer matters more than the interface.
- **Innov 7.**
- **Tech 5:** Stale empanelment data.
- **MVP 6.**
- **Impact 6.**
- **R3 6.**

### #14 Ration Saathi — 61
- **Sev 11.**
- **Gap 8:** Thin evidence.
- **Voice 11.**
- **Innov 7.**
- **Tech 6:** State rules vary.
- **MVP 7.**
- **Impact 5.**
- **R3 6.**
- **→ Future branch of #1.**

### #17 Suno Kitaab — 61
- **Sev 10:** Evidence is from 2021.
- **Gap 9.**
- **Voice 11:** Users are expert screen-reader users; the gap is content.
- **Innov 8.**
- **Tech 6.**
- **MVP 7.**
- **Impact 4:** Needs VI users to validate.
- **R3 6.**

### #19 Haq Jaano — 59
- **Sev 10.**
- **Gap 8:** Tele-Law is assisted.
- **Voice 12.**
- **Innov 7.**
- **Tech 6.**
- **MVP 6.**
- **Impact 4:** Legal liability; outcomes hard to measure.
- **R3 6.**

### #15 Kaarigar Catalogue — 58
- **Sev 7:** Weak "frequent problem" evidence.
- **Gap 7:** ONDC Sahayak.
- **Voice 10.**
- **Innov 7.**
- **Tech 8.**
- **MVP 9.**
- **Impact 4.**
- **R3 6.**

### #4 Arzi Bolo — 56
- **Sev 9.**
- **Gap 4:** Samadhan Didi (CPGRAMS voice, May 2026); Pension Sahayak.
- **Voice 12.**
- **Innov 4.**
- **Tech 9.**
- **MVP 9.**
- **Impact 5.**
- **R3 4.**
- **→ Escalation module inside #1 only.**

### #18 Shikayat Lok — 53
- **Sev 8.**
- **Gap 4:** Samadhan Didi, municipal apps, a common SIH idea.
- **Voice 11.**
- **Innov 4.**
- **Tech 9.**
- **MVP 9.**
- **Impact 4.**
- **R3 4.**

### #16 Shramik Card — 52
- **Sev 10.**
- **Gap 8.**
- **Voice 9:** Bottleneck is employer certificates.
- **Innov 5.**
- **Tech 6.**
- **MVP 6.**
- **Impact 4.**
- **R3 4.**

### #20 Kisan Voice Advisory — 51 (rejected)
- **Sev 11.**
- **Gap 2:** Bharat-VISTAAR on 155261, FarmerChat (~3M), Kisan e-Mitra, KCC.
- **Voice 13.**
- **Innov 2.**
- **Tech 7.**
- **MVP 8.**
- **Impact 5.**
- **R3 3.**

## 5. Rejected outright (by the stated rejection rules)

| Idea | Rejection rule triggered |
|---|---|
| #20 Kisan Voice Advisory | No meaningful differentiation (strong government incumbents) |
| #4 Arzi Bolo, #18 Shikayat Lok | Government already shipped it (Samadhan Didi); generic LLM drafting |
| #13 Bol English | Close to an LLM wrapper in a funded category |
| #11 Maa Suraksha | No credible, ethical validation path; impact claims can't be tested |
| #6 Mazdoori Kahan | Depends on unavailable data (scheme transition) |
| Not ideated: doctor scribe, Tele-MANAS AI, ABHA voice, teacher data entry | D-class incumbents or voice is decorative (file 03 Part 3) |

## 5b. Independent red-team re-score (anchoring check)

An independent reviewer re-scored the top six from the evidence alone. The full review is in `raw/redteam.md`, summarised in file 09 §6.

| # | Idea | File-06 score | Independent score | Δ |
|---|---|---|---|---|
| 1 | Haq Saathi 2.0 | 83 | **73** | −10 |
| 12 | Padh Ke Sunao | 75 | **69** | −6 |
| R1 | Haq Saathi (R1 as submitted) | 72 | **67** | −5 |
| 2 | Turant | 70 | **65** | −5 |
| 8 | Pehle Bolo | 71 | **64** | −7 |
| 7 | Visit Bolo | 72 | **64** | −8 |

**Main disagreements on #1:**
- **Voice 13→11:** a literate helper reading a status string could use a form.
- **Innovation 11→9:** the cause-and-fix knowledge is in a public CGA PDF, and Paytm and others already explain it in English.
- **Impact 8→6:** real stuck-pension cases are unlikely to be tested by Sunday.

**Conclusion:**
- #1 is **still first under all five weightings, but by 2.4–8.4 points** (4.0 on the given weights), not by 8+.
- #1 received the largest haircut, which fits mild anchoring.
- **Treat the honest ranking as: #1 ≈ 73, #12 ≈ 69, R1 ≈ 67.** The recommendation now depends on the team actually testing with real users (file 09).

## 6. Shortlist carried forward (top 5 distinct problems)

| Rank | Idea | Score (ours / independent) | Theme |
|---|---|---|---|
| 1 | Haq Saathi 2.0 — DBT Payment Doctor | 83 / 73 | Civic services (also Everyday access) |
| 2 | Padh Ke Sunao — reading coach + parent voice report | 75 / 69 | Inclusive education |
| 3 | Visit Bolo — ASHA voice-to-form | 72 / 64 | Healthcare access |
| 4 | Pehle Bolo — OPD patient voice intake | 71 / 64 | Healthcare access |
| 5 | Turant — cyber-fraud golden-hour responder | 70 / 65 | Everyday access |

All five are different problems, beneficiaries and data flows. The R1 baseline (72) is carried into file 09 for the continue/improve/pivot comparison.

_(Detailed appendix continues in `06_idea_scoring_and_ranking.md`.)_


<!-- ===== 07_top_5_technical_feasibility.md ===== -->

# 07 — Top-5 Technical Feasibility (Phase 6)

_Built from the verified tech-stack research (Part 3 of this file, sourced 28 Nov 2026) plus competitor evidence from file 04. Prices and model names were checked against official pages on 28 Nov 2026. Many model names you may know are deprecated (OpenAI gpt-4o-transcribe, Sarvam Saarika and sarvam-30b API, Gemini 2.0 Flash)._

---

## Part 1 — Shared architecture (all five ideas)

All five ideas share one skeleton. That matters: if the team pivots late, most code carries over.

```
[Browser PWA]  mic + Silero VAD (vad-web) ──audio──▶ [API: FastAPI]
  big buttons, live transcript                         │
  plays TTS audio / pre-rendered prompts               ├─ STTProvider   : DemoScript | WebSpeech(client) | Sarvam Saaras v4 (codemix) | Deepgram/Google (alt)
                                                       ├─ Extractor     : LLM → JSON-schema slots (Sarvam-105b | Gemini 2.5 Flash-Lite) + regex/rule validators
                                                       ├─ DecisionEngine: deterministic rules / tables (NO LLM decides outcomes)
                                                       ├─ ResponseComposer: templates per language (+ optional LLM rephrase, constrained)
                                                       ├─ TTSProvider   : PreRendered cache | browser speechSynthesis | Sarvam Bulbul v4 Flash
                                                       └─ Artifact      : PDF/PNG (slip, report, form) + share link
docker-compose: web (port 3000) + api (8000) [+ optional profile: vosk-hi + piper-hi for offline]
No keys → DEMO MODE (scripted audio + transcripts + real UI + real rule engine) ; settings panel shows "SARVAM_API_KEY not set"
```

**Design rules from the evidence:**
1. **The LLM extracts; rules decide.** ARMMAN's FormBharo study found that form completion falls by up to ~41 points when the LLM gets real ASR transcripts instead of clean ones, and that deterministic validation recovers much of that loss (arXiv 2608.06027, Aug 2026).
2. **Confirm back every fact that matters.** Read numbers back digit by digit (as specified in the R1 prompt).
3. **Pre-render fixed prompts.** TTS is ~73% of the per-conversation cost on the Sarvam path (₹3.00 of ₹4.09).
4. **Keyless by default.** Gated Hugging Face models (IndicConformer, Indic Parler-TTS, IndicF5, Indic-Transcribe) need a token, which breaks the "starts without keys" rule. The offline profile should use **Vosk small-hi (Apache-2.0, 42 MB)** and **Piper hi (MIT)**, which are not gated.
5. **Browser speech is a fallback, not the plan.**
   - Chrome sends audio to a server by default; on-device recognition is desktop-only.
   - Not supported in Edge or Opera.
   - On Android, `getVoices()` lists voices that aren't installed and silently falls back to English.
   - Test on a cheap Android phone before demo day.
6. **Privacy by design (DPDP + Aadhaar Act s.29):**
   - Never take a full Aadhaar number (last 4 at most); redact 12-digit patterns before any LLM call.
   - No raw audio retention by default.
   - Spoken consent at the start of each session.
   - Synthetic data only in the demo.
   - Don't send real user audio to Gemini's free tier (its content is used to improve Google's products).

**Cost per 1,000 conversations** (assumes 2 min of user speech, 1,500 characters of bot speech, 9k input and 900 output tokens):
- Demo Mode: ₹0.
- Browser speech + Gemini 2.5 Flash-Lite (paid): ≈ $1.26.
- All-Sarvam: ≈ ₹4,093.
- Gemini Live: ≈ $37.
- Deepgram + ElevenLabs + small OpenAI: ≈ $72.

The ₹100 Sarvam signup credit covers ≈24 full conversations, enough to record the demo. Arithmetic is in Part 3 §7.

---

## Part 2 — Per-idea feasibility

### 2.1 Haq Saathi 2.0 — DBT Payment Doctor (rank 1)

**1. Required components:**
- Voice intake: hi-IN, plus Hinglish codemix, plus one regional language (Tamil or Bengali, depending on team fluency).
- Status-string decoder.
- Failure taxonomy and rule engine.
- Bilingual slip generator (PDF/PNG).
- Helper mode.
- Escalation draft.
- Pre-rendered prompt audio.

**2. Architecture:** the shared skeleton. DecisionEngine = a YAML/JSON table of **cause codes** (~15–25), each holding:
- `triggers`: spoken symptoms plus status strings, e.g. "UID is Disable for DBT", "Aadhaar Number is not seeded in NPCI", "Validation Pending Since Last 6 Month", PM-KISAN flags "e-KYC Status: No" / "Aadhaar Bank Seeding: No", NPCI mapper "Inactive";
- `responsible_office` (bank branch / CSC / block / district social welfare / PFMS via department);
- `exact_ask` (one sentence to say at the counter, in both languages);
- `documents`;
- `form_name` (e.g. NPCI seeding/DBT consent);
- `source_url` and `last_verified`.

Clarifying questions are chosen by **information gain over the remaining candidate causes** (at most 3). Unknown → "General CSC/bank check" slip, which lists what to ask the clerk to look up.

**2a. Design change after the independent review: make the status string optional (three input tiers).** The real pensioner usually *cannot* get or read a PFMS/PM-KISAN status string. Those strings are English and OTP-gated. If the demo relies on a helper reading a perfect string, judges will say "a form would do". So:
- **Tier 1, story only (default, voice-native).** The spoken story narrows the case to the 2–3 most likely causes via clarifying questions. Output: a **"questions to ask at the counter" slip**, e.g. "Is my Aadhaar seeded *and* NPCI-mapped to this account? Is the account KYC-frozen? Has my life certificate been recorded this year?" This alone prevents a wasted trip to the wrong office.
- **Tier 2, photo of an SMS, passbook entry or status screen.** OCR gives the exact string, which is decoded to a precise cause. This is the real AI step, and the user still speaks throughout.
- **Tier 3, a helper reads the status aloud** (helper mode).
- **New cause class: "state/treasury-side block".** For an Odisha-type software failure or a mass cancellation, the slip says **"no bank trip needed"** and gives a Samadhan Didi/CPGRAMS-ready escalation plus the district social welfare office contact. Preventing a wasted trip counts as impact.

**3. Data / integrations:**
- Public documents only: PFMS Validation/Payment Rejection Remedies PDF; PM-KISAN status flag definitions (PIB backgrounder Nov 2025); RBI inoperative-accounts circular (2 Dec 2024); NSAP guidelines; MoSJE scholarship DBT guidance (SIH25059).
- **No government API** (none verified public). Input is what the user reads out, an SMS, or (Round 3) a screenshot via OCR.

**4. Complexity:** Medium. The hard part is curating the taxonomy correctly, not the code. About 600–1,200 lines of own code [A].

**5. Major technical risks:**
- Hinglish ASR mishearing scheme names and numbers. Mitigation: confirm-back, picture-button fallback.
- Users can't read the status string. Mitigation: a symptom-only path plus a "General check" slip.
- Wrong cause leads to a wasted trip (the biggest *product* risk). Mitigation:
  - deterministic rules with sources;
  - a "last verified" date on each rule;
  - the slip tells the clerk what to check, not just what we concluded;
  - a "Mujhe pakka nahi pata" fallback.

**6. Privacy:**
- Only the last 4 digits of the account or Aadhaar number; 12-digit redaction.
- Slips store no Aadhaar.
- Consent line at the start.
- DPDP core obligations from 13 May 2027, but designed for them now.

**7. ASR errors / misunderstanding:**
- Confidence below 0.6 → re-ask shorter.
- Second failure → picture tiles for that question.
- Facts below 0.8 confidence are confirmed back.
- A summary confirmation ("Aapki budhapa pension March se nahi aayi. Sahi?") before deciding.

**8. Demonstrating reliability:**
- A **test-case suite of 25–40 scripted cases** (cause × language × noise), run in CI. Report "cause-correct on N/N scripted cases" and "M/K real-user cases where a bank/BC agent agreed with the slip".
- Demo Mode plays 3 golden cases.
- A live "try it" path uses browser speech.

### 2.2 Padh Ke Sunao — reading coach + parent voice report (rank 2)

1. **Components:** passage library (graded, child and adult content); word-level ASR; forced alignment against the passage; WCPM and miscue scoring; parent voice report (TTS) and WhatsApp-style audio note.
2. **Architecture:** shared skeleton. DecisionEngine = an alignment scorer (Levenshtein on word sequences, tolerant to dialect).
3. **Data:** open graded passages ([A] Pratham StoryWeaver, CC-BY; licence to verify). No external API.
4. **Complexity:** Medium–high. Child speech is hard for ASR; alignment needs word timestamps, which are not available from the browser Web Speech API.
5. **Risks:**
   - ASR under-recognises child speech, so a correct reading is marked as a miss. That is demotivating, and it is the core failure.
   - Google Read Along already does on-device reading feedback for 30M+ kids.
6. **Privacy:** **Children's voice.** DPDP needs verifiable parental consent for under-18s. No audio retention.
7. **ASR errors:** Lenient scoring; report only "struggle patterns" seen 2+ times; a human-listener spot-check mode.
8. **Reliability demo:** Agreement between ASR miscues and a human listener on 10 recorded readings (with consent).

### 2.3 Visit Bolo — ASHA voice-to-form (rank 3)

1. **Components:** Hindi voice note capture; ANC field extraction (RCH-like schema); numeric read-back; danger-sign rules (MoHFW thresholds); offline queue; CSV/JSON export.
2. **Architecture:** shared skeleton. DecisionEngine = field validators (BP ranges, gestational week) and red-flag rules.
3. **Data:** RCH/ANMOL ANC field definitions; MoHFW danger-sign list. **No write-back API into ANMOL/RCH**, so integration needs NHM.
4. **Complexity:** Medium.
5. **Risks:**
   - Misheard vitals hide a danger sign (safety-critical).
   - ASR on rural accents.
   - ARMMAN FormBharo (pilot) and others are already in the space.
6. **Privacy:** Pregnant women's health data; government is the data fiduciary; avoid cloud LLMs for real data.
7. **ASR errors:** Every number read back and confirmed; danger flags only advise referral.
8. **Reliability demo:** Field-level accuracy against a typed gold form on 20 scripted visit notes; time per record, voice vs typing.

### 2.4 Pehle Bolo — OPD patient voice intake (rank 4)

1. **Components:** kiosk/phone interview (5–6 questions); symptom, duration, medicine and allergy extraction; one-screen English doctor summary; token link.
2. **Architecture:** shared skeleton. DecisionEngine = a question script; **no triage logic**.
3. **Data:** None external. A hospital partner is needed for a pilot.
4. **Complexity:** Medium.
5. **Risks:** A wrong or missed symptom misleads the doctor; noisy waiting rooms; competition (O-Health, EkaCare scribe, many prototypes).
6. **Privacy:** Health data; kiosk consent; no retention.
7. **ASR errors:** Read the summary back to the patient before sending; flag low-confidence fields to the doctor.
8. **Reliability demo:** Medical-student raters score summary accuracy on 10 role-played patients.

### 2.5 Turant — cyber-fraud golden-hour responder (rank 5)

1. **Components:** voice incident intake; SMS/UTR/VPA parser; NCRP-format complaint text; bank dispute/freeze letter; "call 1930 now" script; scam-check mode.
2. **Architecture:** shared skeleton. DecisionEngine = fraud-type classifier rules (from I4C advisories) and required-field checklist.
3. **Data:** NCRP form fields (public); bank letter templates. No API to NCRP, so the user still submits.
4. **Complexity:** Low–medium.
5. **Risks:**
   - **Strategic, not technical:** Telangana's Cyber Sarathi AI voice agent is in pilot, and MHA ordered an AI + multilingual 1930 revamp (Jun 2026).
   - Mis-parsed UTR.
6. **Privacy:** Financial identifiers; mask the account number; no OTP/PIN capture (interrupt if spoken).
7. **ASR errors:** Read the UTR and amount back digit by digit; prefer the pasted SMS over speech for identifiers.
8. **Reliability demo:** Field completeness against a gold standard on 20 scripted incidents; time-to-complete-report.

---

## Part 2b — Feasibility comparison

| | Haq Saathi 2.0 | Padh Ke Sunao | Visit Bolo | Pehle Bolo | Turant |
|---|---|---|---|---|---|
| Core AI difficulty | Med (taxonomy curation) | **High** (child ASR + alignment) | Med (numbers safety) | Med | Low–Med |
| External data/API needed | No (public docs) | No | Needs NHM for real use | Needs hospital | No |
| Keyless Demo Mode convincing? | **Yes** (rules run for real) | Partly (scoring needs real ASR) | Yes | Yes | Yes |
| Safety-critical errors | Wasted trip | Demotivation | **Hidden danger sign** | Misleading summary | Wrong UTR |
| Real-user validation this weekend | Medium (campus-staff families, BC agent) | Medium (children + consent) | **Hard** (ASHAs) | Hard (mock only) | Easy (families) |
| Reuse if we pivot late | — | Skeleton only | High | High | **High** |


_(Detailed appendix continues in `07_top_5_technical_feasibility.md`.)_


<!-- ===== 08_impact_and_user_validation.md ===== -->

# 08 — Impact Analysis and User-Validation Plans (Phase 7)

_For each of the top 5 ideas: A. who benefits · B. what changes · C. how significant · D. KPIs · E. validation · F. potential vs expected vs demonstrated impact. **Nothing here is demonstrated impact yet.** Every "demonstrated" row is empty until the team tests with real users. Sources: files 03/04 and SOURCES.md._

**Universal rule for the deck:** label every number as **Potential** (research-based reach), **Expected** (our assumption, stated), or **Demonstrated** (measured by us, with n). Judges reward honesty more than big numbers.

---

## 1. Haq Saathi 2.0 — DBT Payment Doctor

### A. Who benefits
- **Primary:** NSAP pensioners. **3.09 crore NSAP beneficiaries**, incl. **2.21 crore under IGNOAPS (old age)** and 67 lakh widows (PIB backgrounder, Nov 2025: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc2025117686801.pdf). The same PIB note says 2.5 crore have Aadhaar linkage, so **~59 lakh are not yet Aadhaar-linked** (our subtraction). This group is elderly, often low-literate and biometric-excluded: **underserved, rural, limited literacy, digitally excluded**. These are supported by the problem evidence, not assumed.
- **Secondary:**
  - PM-KISAN farmers whose portal shows a "No" flag: 30.18 lakh unseeded (Feb 2026); 48 lakh+ without eKYC (Jul 2025).
  - SC/ST scholarship families with seeding confusion (SIH25059).
- **Institutional:**
  - CSC VLEs (5 lakh+ onboarded for PM-KISAN, PIB Nov 2025) and bank BC agents. They receive a structured case instead of a confused story.
  - Bank branch staff, who get a precise request.

### B. What changes

| | Today | With Haq Saathi 2.0 |
|---|---|---|
| Knowing *why* | 55% didn't know why they missed an instalment (MicroSave; denominator not stated) | A spoken cause in their language within ~5 minutes |
| Knowing *where* | Panchayat → bank → block → bank. "Technical problem" with no timeline (101Reporters 2026); branches up to 30 km away (I4I 2019) | One named office plus one exact sentence for the clerk |
| Knowing *what to carry* | Discovered at the counter | Document checklist on the slip |
| Grievance route | 89% didn't know the toll-free grievance number (MicroSave) | Escalation draft plus helpline numbers on the slip |
| Who does the work | Beneficiary alone, or a paid intermediary | Beneficiary **or a helper** (relative, CSC, BC, ASHA) using helper mode |

### C. Significance
- **Economic:** Pension amounts are small, but the people receiving them often have little other income [A: true for many pensioners, not verified per case]. Each wasted trip costs a day's wage plus fare (R1 narrative; not independently quantified).
- **Social and accessibility:** Restores an entitlement the state already owes. Matches the SC's Apr 2025 Article-21 digital-access ruling.
- **Honest limit:** **The tool cannot release money.** It shortens the path to the office that can. If that office doesn't act, the escalation draft is the only lever.

### D. KPIs (chosen because each maps to a mechanism the product controls)

| KPI | Definition | Why it is the right metric |
|---|---|---|
| **Correct-next-step rate** | % of cases where the slip's office and ask match what a bank/CSC professional says is right | Measures diagnosis quality, which the tool controls |
| **Time to correct next step** | Minutes from first word to a correct slip, vs baseline (portal + helpline) | Measures the voice advantage |
| **Unaided completion rate** | % who finish without typing or help (or with a helper in helper mode, reported separately) | The organisers' explicit criterion |
| **Trips to resolution** (pilot) | Visits from first symptom to the money arriving | The real outcome; needs weeks, so Round 3 or pilot only |
| **Clerk comprehension** | % of slips a bank or CSC clerk can act on without asking clarifying questions | Validates the artefact |
| **ASR robustness** | Slot accuracy on noisy / Hinglish / elderly speech | Technical reliability |

### E. Validation
- **This weekend (by 30 Nov):**
  1. **5–8 problem interviews** with campus support staff (security, housekeeping, mess) about pensions, PM-KISAN or scholarships in their families. Ask: last time money didn't come, what happened, how many trips.
  2. **Task test with 5+ users** (ideally 60+ or low-literacy, with consent): give a scripted scenario card (read aloud to them). Measure unaided completion, time, and correct-next-step. Compare with the same users trying the PM-KISAN portal or a helpline.
  3. **Expert check:** show 5–10 generated slips to **one bank branch officer, BC agent or CSC VLE**. Record the agree/disagree rate and their edits.
  4. **Competitor test:** ask Kisan e-Mitra by voice "mera paisa kyun nahi aaya" and screenshot the answer, as first-hand competitor evidence.
- **Baseline:** time and correctness using the portal or helpline (or "what would you do?") before using the tool.
- **Success criteria for Round 2 claims** [targets, not results]: ≥4/5 users complete unaided; ≥80% of slips judged correct by the expert; median time to slip under 5 min.
- **Feedback collection:** a short structured form per session (consented); quote anonymised user lines in the deck.
- **Pilot environments (Round 3+):** 1–3 CSCs or a BC point in one block; an NGO helpline (e.g. CSA Kisan Mitra, which documented 2,393 cases with 88.3% through field coordinators); a district social welfare office.

### F. Potential vs expected vs demonstrated

| Type | Statement |
|---|---|
| **Potential** (research) | 3.09 cr NSAP + ~9.3 cr PM-KISAN beneficiaries depend on DBT plumbing; 34% of PM-KISAN beneficiaries missed ≥1 instalment (MicroSave, 2022) |
| **Expected** (assumption) | If 1 CSC handles ~X stuck-payment cases a month [A, to measure], a slip that is correct ≥80% of the time saves ≥1 trip per case [A] |
| **Demonstrated** | _Empty until tested. Fill with n, completion %, expert-agreement %_ |

---

## 2. Padh Ke Sunao — reading coach with a spoken parent report

**A. Who benefits:**
- First-generation learners (Std 1–5): about 14% of 5–25-year-olds have parents without formal literacy; about three-quarters of them are in the bottom two expenditure quintiles (NCAER 2024).
- ULLAS adult learners (about 4.03 crore).
- Non-literate parents, who get a way to follow their child's progress.

**B. What changes:** A child who reads to no one gets corrective feedback, and a parent who can't read hears what to practise.

**C. Significance:** Education. Foundational literacy predicts later learning (ASER: 23.4% of Std III read Std II text).

**D. KPIs:**
- ASR-vs-human miscue agreement.
- WCPM change over 2–4 weeks.
- Parent recall of the key feedback point.
- Weekly sessions per child.

**E. Validation:**
- 5–10 children with parental consent and the parent present.
- A human listener scores the same readings.
- Parents asked to repeat the feedback back.
- Pilot: a tuition centre or ULLAS volunteer group.

**F.**
- **Potential:** crores of struggling readers.
- **Expected:** engagement only within days. Fluency gains need weeks.
- **Demonstrated:** empty.
- **Risk:** Read Along already shows gains for children (Bolo pilot: 39% reached the highest ASER level vs control, VentureBeat summary). Our marginal impact is in the parent report.

## 3. Visit Bolo — ASHA voice-to-form

**A. Who benefits:**
- About 1M ASHAs (New Lines).
- Indirectly, pregnant women, who get more complete records and danger-sign flags.

**B. What changes:** The visit is recorded once, by voice, instead of paper plus app re-entry (e.g. ~2 days for 200 records).

**C. Significance:** Health-system data quality and worker time. Women's unpaid labour.

**D. KPIs:**
- Minutes per record, voice vs typing.
- Field-level accuracy.
- % of records with all danger-sign fields filled.

**E. Validation:**
- Needs 2–3 real ASHAs (via family networks, by phone).
- Otherwise role-play with scripts. Must be labelled as such.

**F.**
- **Potential:** large.
- **Expected:** time saved per record.
- **Demonstrated:** empty.
- **Caveat:** no write-back into ANMOL/RCH, so the system-level gain is unproven.

## 4. Pehle Bolo — OPD patient voice intake

**A. Who benefits:** Low-literacy, elderly and migrant OPD patients; doctors with ~2-minute consults.

**B. What changes:** The doctor starts with a structured history, and the patient is "heard" in their own language.

**C. Significance:** Quality of care.

**D. KPIs:**
- Summary accuracy (doctor or medical-student rating).
- Completeness.
- Intake time.
- Patient completion rate.

**E. Validation:**
- Role-played patients with medical-student raters.
- A real OPD test needs hospital permission, so not this weekend.

**F.**
- **Potential:** large.
- **Expected:** better history completeness.
- **Demonstrated:** empty.

## 5. Turant — cyber-fraud golden-hour responder

**A. Who benefits:**
- Fraud victims, especially seniors (₹4,005 cr lost, 1,03,488 complaints in 2025).
- Rural users (only 12.6% of rural people 15+ know how to report).

**B. What changes:** A panicked victim gets a complete report plus a bank letter plus a 1930 script within minutes.

**C. Significance:** Economic. Fast reporting is proven to work: the citizen financial-fraud reporting system has saved ₹7,130 cr+ since 2021.

**D. KPIs:**
- Minutes to a complete report.
- Required-field completeness.
- % who also file the FIR or NCRP complaint.

**E. Validation:** Easy. Family members walk through scripted incidents; a police cyber cell or bank reviews the output.

**F.**
- **Potential:** large.
- **Expected:** faster, more complete reports.
- **Demonstrated:** empty.
- **Caveat:** money recovery is outside the tool's control, and government is building the national AI version.

---

## 6. Cross-idea impact comparison

| | Haq Saathi 2.0 | Padh Ke Sunao | Visit Bolo | Pehle Bolo | Turant |
|---|---|---|---|---|---|
| Clarity of primary beneficiary | **High** (NSAP pensioners, 3.09 cr, verified) | High | High | Medium | High |
| Magnitude of change per user | **High** (entitlement restored) | Medium (weeks) | Medium | Medium | High but uncertain |
| Reach (verified base) | 3.09 cr + ~9.3 cr | Crores (ASER) | ~1M workers | Very large | 28 lakh complaints/yr |
| Measurability in Round 2 | **Good** (correct next step, expert agreement) | Medium | Poor without ASHAs | Poor (mock) | Good |
| Real-user validation feasibility this weekend | **Medium** | Medium | Low | Low | **High** |
| Outcome in our control? | Partly (the right counter, not the payout) | Partly | Partly | Partly | Partly (not recovery) |


<!-- ===== 09_final_continue_or_pivot_recommendation.md ===== -->

# 09 — Final Decision: CONTINUE, IMPROVE or PIVOT? (Phase 8)

_Written 28 Nov 2026, ~05:00 IST (~2 days 19 hours before the 30 Nov 11:59 pm deadline). Builds on files 01–08 and an independent red-team review (`raw/redteam.md`). Facts are cited in earlier files and `SOURCES.md`._

## TL;DR

**Recommendation: IMPROVE.** Keep the Round 1 problem (stuck or rejected welfare payments). Rebuild the product as **Haq Saathi 2.0, a "DBT Payment Doctor"**:
- **pension-first** (NSAP);
- **status-optional voice diagnosis** (story → likely causes; photo of SMS/passbook → exact cause);
- a **deterministic cause → office → exact-ask engine**;
- a **bilingual Action Slip** for the counter;
- a **helper mode**;
- positioned as **complementing Kisan e-Mitra, not competing with it**.

**Confidence: ~65–70%.**
- It ranks first on our scores (83) and on an independent re-score (73), under all five weighting schemes.
- But its lead over the runner-up is only ~4 points, and **it depends on the team testing with real users this weekend.**
- **Fallback:** if by **Sat 28 Nov, 14:00 IST** the team has no realistic path to real-user validation, pivot to **#12 Padh Ke Sunao** (reading coach with a spoken parent report).

---

## 1. Round 1 idea, assessed on the same framework

### 1.1 What makes it strong
1. **The problem is severe, recent and well-evidenced:**
   - MicroSave (n=13,166, 20 states): 34% of PM-KISAN beneficiaries missed ≥1 instalment; 55% didn't know why (denominator not stated); 89% didn't know the grievance number.
   - 30.18 lakh PM-KISAN farmers unseeded (Lok Sabha, Feb 2026).
   - 48 lakh+ without eKYC (RTI, Jan 2026).
   - Odisha NSAP disruption, Apr–Jun 2026.
   - Rajasthan: 13.54 lakh pensions cancelled.
   - RBI: DBT accounts frozen for KYC (Dec 2024).
2. **A ministry has named the same problem:** SIH25059 (MoSJE, 2025) describes the Aadhaar-linked vs DBT-seeded confusion delaying scholarships.
3. **The users are exactly who voice is for:** elderly, low-literacy, biometric-excluded. The input is a story.
4. **The failure reasons are a finite, documented set** (CGA PFMS remedies document; RBI circular). That allows a reliable rules engine rather than LLM guesswork. This matters: ARMMAN's FormBharo found ASR errors cut form completion by up to ~41 points, and rules recover much of that.
5. **The team has already invested:** a 789-word spec, an impact narrative, and three passed R1 activities. Round 3 continues the same idea, and R1 may count for 10 points (the site contradicts itself on this).

### 1.2 Weaknesses
1. **The R1 spec leads with PM-KISAN.** That is where **Kisan e-Mitra** is strongest: government-run, voice input, 11 languages, per-farmer data. Judges will ask "isn't this e-Mitra?"
2. **The diagnosis assumes a status string the real user can't get.** Status strings are English and OTP-gated, so a helper usually does the lookup. That weakens "voice is essential" unless the flow works from the story alone.
3. **Scope risk:** 4 languages, on-device offline ASR, noise meter, WhatsApp and A5 PDF, all in ~1.5 build days.
4. **One of the seven R1 rules is unverified** ("IFSC changed after bank merger"). "Dormant account" needs reframing: credits still land, so the problem is withdrawal and re-KYC.
5. **Some flagship failures aren't citizen-fixable.** Odisha's was a state software migration. The R1 spec has no "don't travel, escalate" outcome.
6. **The cause-and-fix *knowledge* is public** (CGA PDF, Paytm explainers in English). The novelty is in the packaging (voice, personal case, counter-ready artefact, helper workflow), not the knowledge.

### 1.3 Do existing products already solve it?
**Partly.**

| Segment | Class | Who covers it |
|---|---|---|
| PM-KISAN *status* | C | Kisan e-Mitra (bank-side remedy and spoken replies not verified); Bharat-VISTAAR on 155261 |
| NSAP pension diagnosis | B | Human channels only: **UP Kalyan Sathi 14568** (2024), CSCs, banks. Voice channels are *planned* (TN CM helpline bot, Bhashini×PNB). Grievance filing is covered by Samadhan Didi (CPGRAMS) and PFRDA Pension Sahayak (NPS/APY only) |
| **Cause → office → exact ask, by voice, with a counter-ready artefact** | **Gap** | **No deployed product found** |

The closest analogue is HaqSetu, a June 2026 text hackathon prototype.

### 1.4 Is there room to differentiate?
Yes, if we position precisely:
- **Cross-department, citizen-side.** Each department builds a bot for its own system; nobody owns the "which *other* office, what to say" layer.
- **Pension-first**, where no voice diagnostic exists.
- **A counter-ready artefact** for the clerk, not just an answer for the user.
- **Helper mode**, since resolution runs through intermediaries: CSA's helpline took 88.3% of cases via field coordinators; Haqdarshak has 52,000 agents.
- **Status-optional input** (story or photo).

### 1.5 Enough depth for Round 3?
Yes:
- IVR/missed-call channel (Bhashini VoicERA; a partner's telephony KYC).
- Operator dashboard with a case log and outcomes (a data asset).
- More schemes: ration eKYC, Ni-kshay Poshan, JSY, NSP scholarships. That folds in rejected ideas #3, #6 and #14 as branches.
- An operator-correction feedback loop.
- NGO and state partnerships: CSA, LibTech, MKSS, Haqdarshak, UP Kalyan Sathi as a channel.

### 1.6 Meaningful, measurable impact?
Yes, with honest limits.
- **Round 2 KPIs:** correct-next-step rate (expert-checked); time to correct next step; unaided completion; clerk comprehension.
- **Pilot KPI:** trips to resolution.
- **Limit:** the tool can't release money, and state-side failures need escalation. File 08 §1 separates potential, expected and demonstrated impact.

### 1.7 Would a pivot significantly improve our chances?
**Not on current evidence.**

| Alternative | Why it doesn't beat Haq Saathi 2.0 |
|---|---|
| #12 Padh Ke Sunao (69–75) | Strongest voice fit and easiest testing, but **Google Read Along** (free, offline, on-device, 9 languages, 30M+ kids) does the core job; our edge is one feature (the parent report) |
| #7 Visit Bolo (64–72) | **ARMMAN FormBharo** is piloting the same mechanism; validation needs real ASHAs |
| #8 Pehle Bolo (64–71) | Crowded with prototypes and O-Health; validation is mock-only |
| #2 Turant (65–70) | **Telangana Cyber Sarathi** already does voice → NCRP complaint (pilot), and MHA ordered an AI 1930 revamp |

### 1.8 What we'd lose by abandoning it
- The R1 narrative and continuity into R3.
- Possibly up to 10 R1-derived points, if that rule applies.
- The 789-word spec.
- About a day of re-research and re-scoping, out of ~2.8 days left.

---

## 2. Same-framework comparison

| Option | Our score | Independent | Sev | Gap | Voice | Innov | Tech | MVP | Impact | R3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **R1 as submitted (CONTINUE)** | 72 | 67 | 14 | 8 | 13 | 8 | 7 | 7 | 8 | 7 |
| **#1 Haq Saathi 2.0 (IMPROVE)** | **83** | **73** | 14 | 11 | 13 | 11 | 9 | 9 | 8 | 8 |
| #12 Padh Ke Sunao (PIVOT A) | 75 | 69 | 13 | 7 | 15 | 8 | 7 | 9 | 8 | 8 |
| #7 Visit Bolo (PIVOT B) | 72 | 64 | 13 | 9 | 11 | 9 | 7 | 8 | 6 | 9 |
| #8 Pehle Bolo (PIVOT C) | 71 | 64 | 11 | 9 | 13 | 8 | 8 | 9 | 6 | 7 |
| #2 Turant (PIVOT D) | 70 | 65 | 14 | 7 | 13 | 7 | 8 | 9 | 7 | 5 |

Per-criterion columns show our scores. The independent per-criterion scores are in `raw/redteam.md` §1. Under the independent scores, #1 leads by **2.4–8.4 points** across all five weighting schemes.

---

## 3. The three outcomes

### CONTINUE: build R1 as specified
- **For:** zero re-scoping; the spec is ready.
- **Against:**
  - head-on with Kisan e-Mitra on PM-KISAN;
  - status-string dependence;
  - over-scoped;
  - lowest score of the three Haq Saathi variants (72/67).
- **Verdict:** not recommended. On every reading, 2.0 beats R1 as submitted.

### IMPROVE: Haq Saathi 2.0 (recommended)
Keep the problem, users, theme and name. Change the mechanism and positioning:

| # | Change from the R1 spec | Why (evidence) |
|---|---|---|
| 1 | **Lead with an NSAP old-age pension case**; show PM-KISAN only as a "we complement e-Mitra" second case | No voice diagnostic for pensions; e-Mitra has a data advantage on PM-KISAN |
| 2 | **Status-optional input tiers:** story-only → "questions to ask at the counter" slip; photo of SMS/passbook → exact decode; helper read-out third | Real users can't get OTP-gated English status strings (red-team §4) |
| 3 | **Replace the 7-rule table with a sourced cause taxonomy** (~15–25 causes) from the CGA PFMS remedies doc, PM-KISAN flags, NPCI mapper states and the RBI circular, each with `source_url` and `last_verified`. Drop or flag the unverified IFSC rule; reframe dormant accounts as "withdrawal / re-KYC" | Reliability, honesty, judge Q&A |
| 4 | **Add a "state-side block: don't travel, escalate" outcome** with a CPGRAMS/Samadhan Didi-ready draft | Odisha-type failures aren't citizen-fixable |
| 5 | **Cut scope:** Hindi + Hinglish (+1 regional language only if a teammate speaks it fluently). No on-device ASR in Round 2 (roadmap). Keyless Demo Mode + browser speech + Sarvam when a key is present | 1.5 build days; Docker no-key rule |
| 6 | **Frame the deterministic core as a safety feature**: "the AI listens and reads; the rules decide" | FormBharo evidence; answers the "it's just a rules FAQ" objection |
| 7 | **Name the competitors on a slide**: e-Mitra, Samadhan Didi, Pension Sahayak, UP Kalyan Sathi, HaqSetu. Present them as channels and partners | Judges reward honesty; distribution story |

**Positioning line:** *"Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do. Spoken in your language, printed in theirs."*

### PIVOT: switch to #12 Padh Ke Sunao (fallback only)
- **For:**
  - voice *is* the task;
  - easiest real-user testing (children with parental consent);
  - visceral demo.
- **Against:**
  - Google Read Along covers the core job;
  - child-speech ASR plus alignment is technically risky in 1.5 days;
  - needs DPDP child consent;
  - loses R1 continuity.
- **Verdict:** only if a kill criterion below fires.

---

## 4. Recommendation and its defence

**Choose IMPROVE: Haq Saathi 2.0.** It has the best combination of the criteria you set:

| Your criterion | Evidence for Haq Saathi 2.0 |
|---|---|
| Problem importance | 3.09 cr NSAP beneficiaries (PIB Nov 2025); 34% of PM-KISAN beneficiaries missed ≥1 instalment; recurring 2026 pension crises |
| Genuine unmet need | No deployed voice tool turns a status into cause → office → exact ask (absence-of-evidence searches by two independent passes; human-only channels in UP) |
| Voice-first relevance | Elderly, low-literacy users; story input; spoken explanation in dialect. Weakest when a helper reads a string, which is why story and photo tiers lead |
| Differentiation | Cross-department layer + counter-ready artefact + helper mode. **Not** the knowledge itself, which is public |
| Feasibility | Public documents, no API, deterministic engine, keyless Demo Mode; R1 spec ~70% reusable |
| Measurable impact | Correct-next-step rate, expert agreement, unaided completion, time to slip |
| Demo potential | 3 minutes: a grandmother's voice story → spoken cause in Hindi → printed slip → the bank clerk's nod (if we get one on video) |
| Round 3 potential | IVR, operator dashboard, scheme expansion, NGO/state channels |

**Why not the most technically impressive option?** We deliberately didn't optimise for technical complexity. Visit Bolo and Padh Ke Sunao are harder builds, but harder isn't better if the gap is weaker (FormBharo, Read Along).

## 5. Kill criteria and decision gate (Sat 28 Nov, 14:00 IST)

Run these **before** heavy building. Each takes ≤2 hours.

1. **Kisan e-Mitra hands-on test** (15 min). Ask it by voice in Hindi: "mera paisa kyun nahi aaya" and "bank mein kya bolun". Screenshot the answers.
   - **If** it already gives cause + bank-side remedy + what to carry, by voice → the PM-KISAN angle is gone. Pensions still stand; re-check that no state tool does the same for pensions.
2. **Paper-prototype test** (30–60 min). Read 3 case cards to 3–5 people from or near the target group: campus support staff, a grandparent, a CSC/BC operator by phone. Use story-only triage on paper.
   - **If** the questions can't narrow beyond "go to the bank" → the core mechanism fails → **PIVOT to #12**.
3. **Validation access check.** Can we get, by Sunday:
   - ≥1 bank, BC or CSC person to rate 3–5 printed slips, **and**
   - ≥5 helpers or elders to run case cards, ideally ≥1 real late or stuck case?

   **If neither** → #1's impact claim is unsupported (independent score drops to ~71, tying #12) → **PIVOT to #12**, whose testing is easy.

If all three pass, commit fully and don't revisit.

## 6. Independent review summary (anchoring and fact check)

| Check | Result |
|---|---|
| Independent re-score | #1 = 73 (vs our 83); still first under all 5 weightings; lead 2.4–8.4 pts |
| Missed competitors | UP Kalyan Sathi 14568 (human pension helpline, 2024); TN CM-helpline voice bot (announced, petitions only); TN e-Sevai 2.0 AI EOI (Oct 2026); Bhashini×PNB voice banking (planned); CSC×Salesforce grievance AI (no voice); Paytm English explainers. **None does voice cause → office → slip.** |
| Fact spot-check (8 claims) | 5 confirmed, 2 partly, 0 failed. Fixed in files 03–08: Odisha wording (~20 lakh beneficiaries disrupted, not "2M unpaid"); Pension Sahayak = NPS/APY (not "NPS only"); MicroSave 55% denominator not stated; e-Mitra spoken replies not verified; e-Mitra's 95 lakh figure is stale |
| Strongest objection | "Your user can't get the status string; with a helper, a form would do." → fixed by the tiered input design (file 07 §2.1) |
| Verdict | Agrees with IMPROVE at ~65% confidence. Mind-changers are listed in §5 |

## 7. What still needs evidence (honest gaps)
- **Citizen-fixable share** of stuck pensions vs state-side failures: unknown; to be measured in a pilot.
- Kisan e-Mitra's actual answers (needs a hands-on test).
- How many stuck-payment cases a CSC or BC point sees per month (ask the operator during validation).
- Whether NSAP beneficiaries or their helpers can produce SMS/passbook evidence for tier-2 photo input.
- Teammates' language fluency and access to real users (file 01 §8).
- The numeric Round 2 rubric: not published.

## 8. Immediate next steps (before any code)
1. **Team call (30 min):** agree IMPROVE plus the gate. Assign: one person on the e-Mitra test and validation logistics, one on the taxonomy (from the CGA PDF and RBI circular), one on the app skeleton (shared architecture, file 07 Part 1).
2. **Run the three gate tests by 14:00 IST.**
3. If they pass: write a **one-page Round 2 scope** (single flow: old-age pension stopped → story/photo → cause → slip), then build.
4. Book validation sessions for Sat evening and Sun morning. Record consent. Capture numbers for the deck (n, completion %, expert agreement %).
5. Start the deck text early. Only text is read, so put numbers and sources in words. Use file 07's provider-risk table for the "dependencies" section.

<!-- ===== 10_second_sweep.md ===== -->

# 10 — Second Sweep: 12 Previously Uncovered Problem Areas

_Run 28 Nov 2026, ~05:20–06:00 IST, after the team asked whether better alternatives had been missed. Three parallel research agents used WebSearch/WebFetch on four areas each and scored them on the **same weighted framework** as file 06 (Sev 15 / Gap 15 / Voice 15 / Innov 15 / Tech 10 / MVP 10 / Impact 10 / R3 10). The most decision-relevant claim (LPG biometric rule) was re-verified by the main session. The detailed findings with every URL are in Parts 2–4._

## Part 1 — Synthesis

### 1.1 Result: nothing beats Haq Saathi 2.0

| # | Area | Score /100 | Class | Verdict |
|---|---|---|---|---|
| A3 | **LPG subsidy: biometric Aadhaar authentication (PAHAL/PMUY)** | **65** | B | **Strong branch: add NOW as the weekend-test case** |
| B1 | **State social pensioners' life certificates / annual verification** | **65** | B | **Strong branch: core of the pension flow** |
| C1 | Migrant workers' wage theft / disputes | 69 | B/C | Strong branch: Round 3 |
| A4 | PMAY-G housing instalments | 59 | A/B | Strong branch: Round 3 |
| B4 | Aadhaar name/DOB update failures | 57 | C | Strong branch: **root-cause node** in the taxonomy |
| A1 | PMFBY crop insurance claims | 60 | C | Reject (Kisan e-Mitra covers PMFBY; Bharat-VISTAAR; off-season); keep one "claim to wrong account" leaf |
| B2 | Court case status | 57 | B | Reject: status alerts already at scale (eCourts app); legal liability; speaking a case number is worse than typing it |
| C2 | Elderly isolation and emergency | 58 | C/D | Reject: Saathi AI voice companion (Apr 2026), Emoha, 14567; SOS button beats speech |
| A2 | Land records / mutation | 52 | B/C | Reject as standalone: state-specific legal paperwork. Keep a "land seeding" leaf for PM-KISAN |
| C3 | Women's safety reporting | 54 | C | Reject: speaking aloud can be unsafe; Hyderabad "AI Copwriter" (May 2026); no ethical weekend test |
| B3 | Police FIR / complaint status | 52 | C | Reject: ≥5 police voice/AI tools launched in 2026 (e.g. Anantapur AI Prajavani) |
| C4 | Deaf / hard-of-hearing captioning | 50 | D | Reject: the user isn't the speaker; free captioning exists (Live Transcribe) |

Highest new score: **69 (migrant wages)**. The comparison points are Haq Saathi 2.0 at **83** (ours) / **73** (independent) and the reading coach at 75/69. **Decision unchanged: IMPROVE (Haq Saathi 2.0).**

### 1.2 The real finding: the sweep strengthens Haq Saathi rather than competing with it
Six of the 12 areas have **the same failure shape**: a status the citizen can't read, a cause in Aadhaar/bank/KYC/records plumbing, and a fix at another office. Each strongest branch reuses the same causes (Aadhaar–bank seeding, name/DOB mismatch, biometric failure, KYC freeze). That supports pitching Haq Saathi as a **cross-scheme DBT cause engine**, not a pension bot.

### 1.3 Three changes to make to the Round 2 plan

1. **Add LPG as the second demo case and the main weekend-test case.**
   - **Verified [V]:** from 1 Oct 2026, domestic LPG consumers must complete biometric Aadhaar authentication to book subsidised refills. As of 19 Sep 2026, 27.43 crore consumers (89.9%) had completed it. Unauthenticated consumers can still buy LPG, but only at market price (ThePrint/PTI, 19 Sep 2026: https://theprint.in/economy/lpg-subsidy-aadhaar-biometric-authentication-mandatory-for-subsidised-refills-from-oct-1/3047670/).
   - The ~3.1 crore still unauthenticated is **our arithmetic** (27.43 ÷ 0.899 ≈ 30.5 crore total), not a published figure.
   - **Ground evidence:** in one district (Dhamtari, Chhattisgarh), 18,000+ connections were software-locked for incomplete eKYC (Patrika, 3 Oct 2026).
   - **Why it matters:** almost every household on and around campus has an LPG connection (mess staff, guards, housekeeping, families). This gives a **realistic real-user test this weekend**, which was the weakest point in the independent review.
   - **Caveat:** time-limited, and a small sum per refill (~₹210–300, agent figure). So it is a test and second-case vehicle, not the headline.
2. **Make the pension life-certificate failure the core pension flow**, with concrete Action Slip requests:
   - Rajasthan cancelled 13.54 lakh of 90.98 lakh pensions; causes include people wrongly marked "dead" or "out of state" (ThePrint, 8 Nov 2024).
   - Pensioner face authentication succeeded 69.11% of the time and fingerprint 76.27% (Jan–Apr 2025; The Wire, 6 Jan 2026).
   - Requests the slip can carry: when biometrics fail, ask for OTP verification by the BDO (rural) or SDM (urban); when wrongly marked dead, get a panchayat letter to the department (sweep B file).
3. **Add an "Aadhaar name/DOB mismatch" root-cause node** checked early in the taxonomy. It sits upstream of many pension, LPG and PM-KISAN failures.

**New deck statistic [V]:** pension issues were the **largest category of serviceable calls to the national elder helpline 14567**: 22,430 of 79,051 serviceable calls (~28%; 84% of all 5.07 lakh calls were non-serviceable) (PTI, 8 May 2022). The helpline has had 29 lakh+ calls since 2021 (PIB, 23 Sep 2026). This directly supports going pension-first. Sources are in Part 4.

### 1.4 Newly found near-competitors (add to the deck's competitor slide)
- **UIDAI × Sarvam voice agent** for Jeevan Pramaan (life certificate) onboarding, Mar 2026. Whether it covers *state* social pensioners or takes incoming calls is **not verified**.
- **Anantapur "AI Prajavani"** (Jun 2026): spoken police complaint → printed copy. The same voice-to-paper pattern, in a different domain.
- Kisan e-Mitra also covers PMFBY; Bharat-VISTAAR is an AI voice-call line.
- **Positioning stays:** Haq Saathi *diagnoses failures across schemes and prepares the counter visit*. It doesn't file complaints or give generic guidance.

### 1.5 Round 3 roadmap (from the sweep)
Pensions (R2) → LPG eKYC (R2 test case) → PMAY-G instalment stuck (geo-tag/FTO) → migrant wage-claim evidence builder → PM-KISAN land-seeding and PMFBY wrong-account leaves → ration eKYC (file 05 #14).

### 1.6 Not verified in this sweep
- Whether the UIDAI–Sarvam agents cover state pensioners.
- Whether the new Aadhaar app allows name/DOB changes.
- The eCourts SMS number.
- Elderly fall rates (papers blocked).
- Post-UPI remittance costs.
- An absolute Census count of hearing disability.

_(Detailed sweep findings continue in `10_second_sweep.md`.)_


<!-- ===== 09 addendum ===== -->


---

## 9. Addendum (28 Nov 2026, ~06:00 IST): second sweep of 12 uncovered areas

The team asked whether better alternatives had been missed. A focused second sweep covered:
- crop insurance, land records, LPG subsidy, PMAY-G;
- state pension life certificates, court status, FIR status, Aadhaar updates;
- migrant wages, elderly isolation, women's safety, Deaf captioning.

All were scored on the same framework (file 10).

- **No area beats Haq Saathi 2.0.** The highest new score was 69 (migrant wages).
- **Decision unchanged: IMPROVE.**
- **Plan changes:**
  1. Add **LPG biometric-authentication blocks** (mandatory for subsidised refills from 1 Oct 2026; 89.9% done by 19 Sep 2026, ThePrint/PTI) as the **second demo case and main weekend-test case**. Campus staff households give a real testing path.
  2. Make **life-certificate failures** the core pension flow. Slip requests: BDO/SDM OTP verification when biometrics fail; a panchayat letter when wrongly marked dead.
  3. Add an **Aadhaar name/DOB mismatch** root-cause node.
- **New deck statistic:** pension issues were ~28% of serviceable calls (79,051 of 5.07 lakh total, to ~May 2022) to elder helpline 14567 (PTI, May 2022).
- **Kill-criterion update (§5, check 3):** the validation-access check can now be met by LPG cases among campus staff households. That lowers the chance the fallback pivot is triggered.
