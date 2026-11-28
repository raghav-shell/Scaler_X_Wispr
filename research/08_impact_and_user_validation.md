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
