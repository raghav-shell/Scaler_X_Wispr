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

## Appendix — scoring code (reproducible)
```python
import json
W = dict(sev=15, gap=15, voice=15, innov=15, tech=10, mvp=10, impact=10, r3=10)
# scores are on each criterion's own scale (0..weight)
ideas = [
 ("1",  "Haq Saathi 2.0 (DBT Payment Doctor)",          dict(sev=14,gap=11,voice=13,innov=11,tech=9,mvp=9,impact=8,r3=8)),
 ("R1", "Haq Saathi as submitted in Round 1 (baseline)",dict(sev=14,gap=8, voice=13,innov=8, tech=7,mvp=7,impact=8,r3=7)),
 ("2",  "Turant (cyber-fraud golden hour)",              dict(sev=14,gap=7, voice=13,innov=7, tech=8,mvp=9,impact=7,r3=5)),
 ("3",  "Ungli Nahi Chali (eKYC fallback navigator)",    dict(sev=12,gap=10,voice=10,innov=8, tech=8,mvp=8,impact=5,r3=5)),
 ("4",  "Arzi Bolo (voice grievance petition)",          dict(sev=9, gap=4, voice=12,innov=4, tech=9,mvp=9,impact=5,r3=4)),
 ("5",  "Bolkhata (kirana voice ledger)",                dict(sev=7, gap=6, voice=14,innov=6, tech=9,mvp=10,impact=6,r3=7)),
 ("6",  "Mazdoori Kahan (wage-credit checker)",          dict(sev=12,gap=10,voice=12,innov=8, tech=4,mvp=4,impact=6,r3=6)),
 ("7",  "Visit Bolo (ASHA voice-to-form)",               dict(sev=13,gap=9, voice=11,innov=9, tech=7,mvp=8,impact=6,r3=9)),
 ("8",  "Pehle Bolo (OPD patient voice intake)",         dict(sev=11,gap=9, voice=13,innov=8, tech=8,mvp=9,impact=6,r3=7)),
 ("9",  "Dawa Samjho (prescription teach-back)",         dict(sev=11,gap=9, voice=12,innov=6, tech=7,mvp=8,impact=8,r3=7)),
 ("10", "Ayushman Raah (PM-JAY navigator)",              dict(sev=12,gap=9, voice=10,innov=7, tech=5,mvp=6,impact=6,r3=6)),
 ("11", "Maa Suraksha (maternal red-flag checker)",      dict(sev=14,gap=8, voice=13,innov=7, tech=6,mvp=7,impact=4,r3=6)),
 ("12", "Padh Ke Sunao (reading coach + parent report)", dict(sev=13,gap=7, voice=15,innov=8, tech=7,mvp=9,impact=8,r3=8)),
 ("13", "Bol English (spoken English practice)",         dict(sev=9, gap=5, voice=15,innov=5, tech=9,mvp=10,impact=7,r3=8)),
 ("14", "Ration Saathi (ONORC migrant rations)",         dict(sev=11,gap=8, voice=11,innov=7, tech=6,mvp=7,impact=5,r3=6)),
 ("15", "Kaarigar Catalogue (artisan voice listing)",    dict(sev=7, gap=7, voice=10,innov=7, tech=8,mvp=9,impact=4,r3=6)),
 ("16", "Shramik Card (BOCW registration)",              dict(sev=10,gap=8, voice=9, innov=5, tech=6,mvp=6,impact=4,r3=4)),
 ("17", "Suno Kitaab (VI textbook tutor)",               dict(sev=10,gap=9, voice=11,innov=8, tech=6,mvp=7,impact=4,r3=6)),
 ("18", "Shikayat Lok (voice civic issue reporting)",    dict(sev=8, gap=4, voice=11,innov=4, tech=9,mvp=9,impact=4,r3=4)),
 ("19", "Haq Jaano (know-your-rights + Tele-Law)",       dict(sev=10,gap=8, voice=12,innov=7, tech=6,mvp=6,impact=4,r3=6)),
 ("20", "Kisan Voice Advisory (rejected)",               dict(sev=11,gap=2, voice=13,innov=2, tech=7,mvp=8,impact=5,r3=3)),
]
rows=[]
for i,n,s in ideas:
    for k,v in s.items(): assert 0<=v<=W[k], (i,k,v)
    rows.append((i,n,s,sum(s.values())))
ranked = sorted(rows,key=lambda r:-r[3])
hdr="| Rank | # | Idea | Sev /15 | Gap /15 | Voice /15 | Innov /15 | Tech /10 | MVP /10 | Impact /10 | R3 /10 | **Total /100** |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n"
out=hdr
for r,(i,n,s,t) in enumerate(ranked,1):
    out+=f"| {r} | {i} | {n} | {s['sev']} | {s['gap']} | {s['voice']} | {s['innov']} | {s['tech']} | {s['mvp']} | {s['impact']} | {s['r3']} | **{t}** |\n"
open('/home/claude/research/_score_table.md','w').write(out)
print(out)

# ---- sensitivity: re-weight normalized criterion scores
norm = {i:(n,{k:v/W[k] for k,v in s.items()}) for i,n,s in ideas}
schemes = {
 "Given weights (15/15/15/15/10/10/10/10)": W,
 "Equal weights (12.5 each)": {k:12.5 for k in W},
 "Novelty-heavy (gap 25, innov 25, rest scaled)": dict(sev=10,gap=25,voice=10,innov=25,tech=7.5,mvp=7.5,impact=7.5,r3=7.5),
 "Build-and-test-heavy (mvp 20, impact 20, tech 15)": dict(sev=10,gap=10,voice=10,innov=5,tech=15,mvp=20,impact=20,r3=10),
 "Investor lens (sev 20, gap 20, r3 20)": dict(sev=20,gap=20,voice=10,innov=10,tech=5,mvp=5,impact=10,r3=20),
}
s2="| Weighting scheme | 1st | 2nd | 3rd | 4th | 5th |\n|---|---|---|---|---|---|\n"
for name,w in schemes.items():
    tot=sorted(((sum(w[k]*v for k,v in d.items()),i,n) for i,(n,d) in norm.items()), reverse=True)[:5]
    s2+=f"| {name} | "+" | ".join(f"#{i} ({t:.0f})" for t,i,n in tot)+" |\n"
open('/home/claude/research/_sens_table.md','w').write(s2)
print(s2)
```
