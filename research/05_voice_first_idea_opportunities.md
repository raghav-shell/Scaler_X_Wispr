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
