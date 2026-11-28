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
