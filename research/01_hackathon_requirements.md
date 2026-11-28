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
