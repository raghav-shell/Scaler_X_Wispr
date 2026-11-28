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

---

# Part 2 — Sweep A: crop insurance, land records, LPG, housing (agent file)


Access date for every URL: 28 Nov 2026. Method: WebSearch and WebFetch only. Most figures come from WebFetch summaries of the pages; spot-check the key ones before putting them on a slide.
Baseline to compare against: Haq Saathi 2.0 (pension-first DBT Payment Doctor), scored 83 by us and 73 by the independent reviewer.
Conventions: "Derived" means my own arithmetic, not a figure from the source. "Not verified" means I could not confirm it. "Assumption:" marks my judgement.

---

## 1. PMFBY crop insurance claims

### Who has it
Insured farmers, both loanee and non-loanee. The problems are a claim that is delayed or never paid, a claim that is rejected, an absurdly small payout, or a missed 72-hour loss intimation.

### Evidence of severity and frequency
- **National pendency.** Lok Sabha Starred Q125, answered 29 Jul 2025, covers 2020-21 to Kharif 2024 with data as of 30 Jun 2025. About Rs 5,405.2 crore (5.9%) of the Rs 91,711.85 crore in reported claims was still pending. Rajasthan had Rs 947.72 crore pending. Andhra Pradesh's pendency was attributed to unpaid state subsidy and farmer premium shares.
  https://eparlib.sansad.in/bitstream/123456789/2993761/1/AS125_opgcdx.pdf
- **Helpline volume (same answer).** KRPH 14447 attended 92.13 lakh calls, of which 62.36 lakh were complaints or grievances. The government says 99.43% were resolved. About 69% of claims for Kharif 2023 to Kharif 2024 were settled within 30 days. *This is strong evidence of demand, and also evidence of a strong human incumbent.*
- **Official reasons for delay.** The state's subsidy share is released late. Banks submit insurance proposals late or incorrectly. Yield data is disputed between the state and the insurer. Sources: LS Starred Q36, answered 2 Dec 2025 (Odisha), https://eparlib.sansad.in/bitstream/123456789/3015769/1/AS36_U80S8R.pdf, and LS Q125 above. A 12% penalty for late payment is automatic from Kharif 2024.
- **Rejections.** In Rajasthan, the Agriculture Minister said on 17 Oct 2025 that about 1.7 lakh farmers' compensation claims for 2023 and 2024 were rejected by insurers. He also alleged forgery. Both are allegations, not findings. Down To Earth, 20 Nov 2025: https://www.downtoearth.org.in/agriculture/pradhan-mantri-fasal-bima-yojana-why-are-farmers-in-rajasthan-protesting-about-insurance-claims
- **Tiny payouts.** A Palghar farmer whose whole crop was lost received Rs 2.30 in Oct 2025. Over 2016–2023, the scheme collected Rs 1,97,657 crore in premiums and paid Rs 1,40,038 crore in claims. Down To Earth, 7 Apr 2026: https://www.downtoearth.org.in/agriculture/when-crop-insurance-fails-farmers-pmfby-needs-a-rethink
- **Causes of rejection** (secondary explainers, medium reliability):
  - Land area doesn't match the land parcel.
  - The insured crop doesn't match the crop sown.
  - The name doesn't match Aadhaar.
  - Proof of land or tenancy is missing.
  - Loss was not intimated within 72 hours (this applies to localized calamities, not to area-based claims).
  - Aadhaar or bank errors.

  Sources: Global Agriculture, 18 Dec 2025, https://www.global-agriculture.com/india-region/pmfby-operational-guidelines-explained-why-crop-insurance-applications-get-rejected-and-how-farmers-can-appeal/ ; Patrika, 2 Aug 2026, https://www.patrika.com/patrikaplus/pmfby-crop-insurance-claim-rejected-solution-complaint-process-20798025
- **The 72-hour rule.** Farmers must report localized losses such as hail within 72 hours. Officials must forward reports to the insurer within 48 hours. Reporting channels are the Crop Insurance app, 14447, the insurer's call centre, the bank, or a gram sevak or agriculture officer. GoodReturns, 22 Mar 2026: https://www.goodreturns.in/news/pmfby-crop-loss-reporting-rules-hailstorm-alert-india-011-1497555.html

### How it is solved today
- Escalation runs: the insurer's district office → District Level Monitoring Committee (DLMC) → state committee (SLCCCI or SGRC), with the consumer commission as a further option.
- KRPH (14447 and the portal) runs 24×7 with 500+ executives (Global Agriculture, above).
- Insurers can reject an application only with state approval recorded on the National Crop Insurance Portal (NCIP).

### Existing solutions
| Solution | Type | Voice? | Languages | Status |
|---|---|---|---|---|
| KRPH 14447 | Government human helpline | Yes (human phone) | Multi (not verified) | Live, 62 lakh grievances (LS, Jul 2025) |
| PMFBY WhatsApp bot 7065514447 | Government chatbot | No (menu) | not verified | Live. Menu covers Policy Status, Crop Loss Information, Claim Status (Lokmat, 27 Nov 2024, https://www.lokmattimes.com/national/pmfby-whatsapp-number-save-and-check-crop-insurance-status-online-a-step-by-step-guide-a505/amp/) |
| Crop Insurance app | Government app | No | not verified | Live, used for loss intimation |
| Kisan e-Mitra | Government AI bot | **Yes** (voice input) | Multiple regional languages | Covers PM-KISAN, **PMFBY**, KCC. TechObserver, article undated: https://techobserver.in/news/egov/kisan-e-mitra-ai-chatbot-farmers-government-schemes-321965/ |
| Bharat-VISTAAR ("Bharati") | Government AI voice-call platform | **Yes** (phone call) | Hindi and English in Phase I | Launched Feb 2026. Covers PMFBY eligibility and application status, not claims (Zee Biz, undated, https://www.zeebiz.com/india/news-what-is-bharat-vistaar-ai-tool-that-helps-farmers-get-crop-advice-through-a-simple-phone-call-explained-390612 ; NITI Frontier Tech, updated 29 Jun 2026, https://frontiertech.niti.gov.in/story/how-bharat-vistaar-is-connecting-140m-farmers-to-smarter-agriculture/) |
| KshemaGPT (Kshema General Insurance) | Private insurer | **Yes** (Whisper speech-to-text) | English, Hindi, Telugu, Tamil | Offers claim status and grievance submission. Deployment scale not stated (https://kshema.co/2025/06/24/) |
| MahaVISTAAR-AI | Maharashtra government | Yes | Local languages | 3 million+ downloads. Advisory only; help with DBT forms is only planned (World Bank, 27/31 Aug 2026, https://www.worldbank.org/en/news/feature/2026/08/27/small-ai-transforms-farming-in-india) |

### Why they fail
- There is little visible diagnosis of *why* a claim was rejected or underpaid. Area-yield and satellite assessments are opaque to farmers.
- Many causes are systemic (state subsidy, yield disputes), so a farmer-side tool cannot fix them.
- Assumption: KRPH's 99% resolution rate counts tickets closed, not money received.

### Is voice essential?
- **For loss intimation in the field within 72 hours: fairly essential.** The farmer is standing in the field, often has low literacy, and is under time pressure.
- **But 14447 is already a voice channel** (a human call). Kisan e-Mitra and Bharat-VISTAAR add AI voice. A new voice tool would mainly add structure: capturing survey number, crop and date, and generating a dated record.

### Competitive class
**C.** Voice tools exist (Kisan e-Mitra, Bharat-VISTAAR, KshemaGPT) and a large human helpline is live. Their limits: they are information or status tools, not rejection diagnosis plus appeal drafting.

### Hackathon feasibility
- A demo is feasible: a voice intimation form, plus a rejection-reason explainer that drafts a DLMC complaint.
- Domain correctness is moderate risk because rules vary by state and crop notification.

### Weekend validation
**Weak.** Few farmers are on a college campus. It is now the Rabi sowing season (late November), so active loss events are rare. You could only interview students about their families, which is second-hand.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 12/15 | Rs 5,405 cr pending nationally, 62 lakh grievances, absurd payouts. But it is seasonal and about 69% of claims settle within 30 days. |
| Unmet need & gap | 7/15 | KRPH, the WhatsApp bot, Kisan e-Mitra, Bharat-VISTAAR and KshemaGPT already cover status and complaints. The only gap is rejection diagnosis and appeals. |
| Importance of voice | 11/15 | Voice is natural for field intimation, but the incumbent 14447 is itself voice. |
| Innovation & differentiation | 7/15 | Hard to stand apart from the government's own voice bots. |
| Technical feasibility | 7/10 | Fields to extract are simple, but rules vary by state and crop. |
| Hackathon MVP feasibility | 7/10 | A narrow flow is buildable. |
| Impact & measurability | 3/10 | Off-season, and no farmers on campus. |
| Round-3 potential | 6/10 | Large market, but heavy government competition. |
| **Total** | **60/100** | |

### Verdict
**(c) REJECT as a standalone.** Take only a **small branch**: a "claim credited to the wrong or no account" leaf covering Aadhaar or bank mismatch and name mismatch. This reuses Haq Saathi's existing nodes.
Rejection causes that come from land or crop mismatches belong to land records and agriculture offices. They are not the same shape as a payment problem.

---

## 2. Land records and mutation errors

### Who has it
Landholders, especially heirs after a death (inheritance not mutated), buyers, and people whose records carry errors (wrong name, extent, classification or survey number). Wrong land records block PM-KISAN land seeding, KCC loans, crop insurance and land sales.

### Evidence
- **PM-KISAN.** Land seeding, Aadhaar-based payment and eKYC are mandatory. Benefits stop for farmers who do not complete them. LS Unstarred Q2707, 5 Aug 2025: https://eparlib.sansad.in/bitstream/123456789/2994453/1/AU2707_9wqkqP.pdf . No count of farmers with land seeding pending was found (**not verified**).
- **Goa.** Of 51,800 Krishi Card holders, only 6,357 had availed PM-KISAN. The official reason: inherited land was never mutated into their names, plus name discrepancies. The Goan, 10 Mar 2025: https://thegoan.net/goa-news/thousands-of-goas-landless-farmers-denied-pm-kisan-aid/127209.html
- **Telangana.** More than 8.5 lakh applications came in during the Bhu Bharati Revenue Sadassulu (village revenue camps), many about Dharani-era record errors. News On AIR, 22 Jun 2025: https://www.newsonair.gov.in/over-8-5-lakh-applications-received-during-telanganas-revenue-sadassulu-under-bhu-bharati-act
  - By Oct 2026 the Bhu Bharati correction option was limited to pilot villages.
  - In Medchal, more than 8,000 of about 15,201 applications were reportedly rejected.
  - The portal suffered outages.

  Telangana Today, 30 Oct 2026: https://telanganatoday.com/telangana-landowners-face-fresh-hurdles-on-bhu-bharati-portal
- **Uttar Pradesh mutation (Section 34).** 14,70,133 cases were instituted and 10,96,814 disposed between 1 Jan and 31 Jul 2026. A special drive targeted cases pending more than 45 days. Free Press Journal, 13 Aug 2026: https://freepressjournal.in/uttar-pradesh/up-revenue-courts-clear-over-1096-lakh-mutation-cases-pending-land-disputes-reduced-through-special-drives . Derived: about 4.2 lakh pending at 31 Jul 2026.

### How it is solved today
- Visits to the patwari, lekhpal or VAO, then the tehsildar, then the revenue court.
- State portals: Bhulekh, Bhoomi, Bhu Bharati.
- Revenue camps and lok adalats.
- Agents and middlemen.

### Existing solutions
| Solution | Voice? | Languages | Status |
|---|---|---|---|
| Haryana Bhu-Mitra WhatsApp bot (95933 00009) | Not mentioned | Hindi, English | Launched Mar 2026. Offers jamabandi, mutation copy, demarcation and complaint tracking (Babushahi, 14 Mar 2026, https://babushahi.com/view-news.php?id=218402) |
| Chhattisgarh Bhuiyan WhatsApp bot (7289056060) | Not mentioned | Not stated | Launched 9 Feb 2026. Offers **mutation applications**, Aadhaar linking, Kisan book (NIC Informatics, Apr 2026, https://informatics.nic.in/files/websites/april-2026/chhattisgarh-launches-bhuiyan-whatsapp-chatbot-and-auto-diversion-facility-for-land-services.php) |
| Odisha Ama Sathi revenue-grievance WhatsApp bot | not verified | not verified | Launched (only the search result title was seen, not opened) |
| Tamil Nadu land records on WhatsApp | not verified | not verified | Launched Nov 2025 per the Business Standard URL slug (not opened) |
| Bharat-VISTAAR | Yes | Hindi, English | NITI says it integrates state land records. Correction or mutation guidance is **not verified**. |

### Why they fail
- Errors are state-specific and legally complex: succession, partition, court orders.
- Fixes need offline documents and verification by officials.
- Portals themselves break (the Bhu Bharati correction service was unavailable in Oct 2026).
- Assumption: the real bottleneck is official capacity and discretion, not knowing what to do.

### Is voice essential?
**Mostly decorative.** Voice helps the user tell their story, but the work is documentary: death certificate, legal-heir certificate, deeds, khasra numbers. The exact survey and khata numbers are better read from a photo or document than spoken.

### Competitive class
**B/C.** State text bots are spreading fast in 2026. No voice "what's wrong with my record and which route to take" tool was found (**not verified exhaustively**).

### Hackathon feasibility
**Low to moderate.** You would have to pick one state's law. The cost of giving a wrong legal route is high.

### Weekend validation
- **Moderate on paper.** Many students' families have inherited land that was never mutated, and students could interview parents by phone.
- **But outcomes take months**, so nothing measurable can happen this weekend.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 12/15 | High stakes, since records gate PM-KISAN, KCC and insurance. Lakhs of cases per state. Rare per person. |
| Unmet need & gap | 8/15 | Diagnosis and routing are a real gap, but state bots and portals are multiplying. |
| Importance of voice | 7/15 | The work is document-heavy. Voice is mainly for intake. |
| Innovation & differentiation | 7/15 | Moderate. |
| Technical feasibility | 5/10 | 28+ state regimes. Legal accuracy risk. |
| Hackathon MVP feasibility | 5/10 | Only a single-state, single-case demo is possible, and it is hard to make credible. |
| Impact & measurability | 3/10 | Resolution takes months. Only second-hand validation. |
| Round-3 potential | 5/10 | Weak scaling story. |
| **Total** | **52/100** | |

### Verdict
**(c) REJECT** as a standalone and as a full branch.
Add only one **leaf** to Haq Saathi's taxonomy: "PM-KISAN stopped: land seeding pending or inherited land not mutated → patwari or tehsil, with the request sentence and document list". Then hand off.

---

## 3. LPG subsidy (PAHAL/DBTL) and PM Ujjwala (PMUY)

### Who has it
- Domestic LPG consumers who have not completed biometric Aadhaar authentication. This hits elderly people, manual workers with worn fingerprints, and women without smartphones hardest.
- PMUY households, who have about 10.3–10.6 crore connections.
- Anyone whose PAHAL subsidy is not credited because of broken Aadhaar–bank links.

### Evidence (very fresh, 2026)
- **New rule from 1 Oct 2026.** Domestic consumers cannot book refills at the regulated, subsidised price without biometric Aadhaar authentication. Hans India, 20 Sep 2026: https://www.thehansindia.com/news/cities/new-delhi/aadhaar-authentication-must-for-subsidised-lpg-from-oct-1-1123502
- **Scale.** ThePrint, 19 Sep 2026: https://theprint.in/economy/lpg-subsidy-aadhaar-biometric-authentication-mandatory-for-subsidised-refills-from-oct-1/3047670/
  - 27.43 crore active domestic consumers (89.9%) were authenticated as of 19 Sep 2026.
  - Derived: about 3.1 crore were not authenticated on the eve of the rule.
  - Implicit subsidy per 14.2 kg cylinder was about Rs 210 in Sep 2026, down from Rs 721 in June.
  - Unauthenticated consumers get market-price LPG and must register that choice.
- **On the ground.** More than 18,000 domestic connections were software-locked for incomplete eKYC in one district (Dhamtari, Chhattisgarh). That district has 2.31 lakh consumers, of whom 1.36 lakh are PMUY. Unlocking needs an in-person fingerprint or iris check, then 24–48 hours. Patrika, 3 Oct 2026: https://www.patrika.com/en/dhamtari-news/chhattisgarh-lpg-ekyc-not-done-gas-connection-locked-dhamtari-20954892
- **Failure modes.** GoodReturns, 17 Aug 2026: https://www.goodreturns.in/lw/wealth/companies/lpg-ekyc-deadline-passed-ekyc-failed-not-working-indane-hp-gas-bharat-gas-what-to-do-1528809.html
  - OMC apps crash.
  - AadhaarFaceRD face scans fail midway.
  - The Aadhaar-linked mobile number is inactive.
  - Servers are down.
  - Deadlines kept shifting (16 Aug, 23 Aug, 31 Aug, 30 Sep).
- **Exclusion concerns.** Moneylife, 17 Mar 2026: https://www.moneylife.in/article/aadhaar-ekyc-for-lpg-is-the-govt-using-the-war-crisis-to-force-biometric-linking-it-could-not-mandate-earlier/79956.html
  - Elderly people and manual and farm workers have worn fingerprints.
  - The apps need a smartphone and digital literacy that many rural women lack.
  - The push came during a West Asia war LPG supply crunch.
- **PMUY specifics.**
  - 69% of existing PMUY users were biometrically authenticated as of 1 Nov 2025. Grievance channels are CPGRAMS, 1800-2333-555, 1906, distributors, apps and WhatsApp. Devdiscourse (citing government), 1 Dec 2025: https://www.devdiscourse.com/article/law-order/3715652-govt-strengthens-pahal-lpg-subsidy-framework-with-biometric-verification-database-cleanup-and-improved-grievance-system
  - PMUY users must authenticate once per financial year to receive the targeted subsidy on their 8th and 9th refills. News On AIR, 17 Mar 2026: https://www.newsonair.gov.in/govt-clarifies-lpg-biometric-aadhaar-authentication-required-only-for-unauthenticated-customers
  - The Rs 300/cylinder PMUY subsidy was continued for 2025-26 at a cost of Rs 12,000 crore (PM India, https://www.pmindia.gov.in/en/news_updates/cabinet-approves-continuation-of-targeted-subsidy-for-pradhan-mantri-ujjwala-yojana-consumers-for-2025-26-at-rs-12000-crore/ , date not opened, **not verified**).
- **Why a PAHAL credit goes missing.** Shriram Finance explainer, 29 May 2026: https://www.shriramfinance.in/articles/bbps/2026/how-to-check-your-bharat-gas-subsidy-status
  - Aadhaar is not seeded to the LPG account.
  - The bank account is not linked to the same Aadhaar or not enabled for DBT.
  - The account is flagged as ineligible.
  - The user changed bank or mobile number.
  - The bank is delaying the credit.
  - Status can be checked on MyLPG.in using the 17-digit LPG ID.

### How it is solved today
- Visit the distributor for biometric or iris authentication.
- Ask the delivery person, some of whom carry biometric devices.
- Use OMC apps (IndianOil ONE, Hello BPCL, HP Pay) with AadhaarFaceRD.
- Call 1800-2333-555 or the OMC helplines.
- Check status on MyLPG.in.
- Go to the bank for seeding.

### Existing solutions
- OMC apps, WhatsApp, IVR and missed-call booking: these handle *booking*, not diagnosis.
- BPCL's voice-based booking and UPI 123PAY payment for feature phones (080-4516-3554): it handles booking and payment only, not subsidy status or KYC (Zee Biz, date not stated, https://zeebiz.com/personal-finance/news-bpcl-launches-voice-based-lpg-booking-payment-facility-181136).
- No voice tool was found that diagnoses "why is my subsidy or refill blocked and what exactly should I do" (**not verified exhaustively**).

### Why they fail
- Apps assume a smartphone, a working camera, and an active Aadhaar-linked mobile.
- Helplines and distributors are overloaded around deadlines.
- Communication about who must authenticate was confusing (the MoPNG clarification of 17 Mar 2026).
- Biometric failures for elderly and manual workers have no clear fallback path. Iris is possible at some distributors (**not verified as universal**).

### Is voice essential?
- **Moderately.** The target users are elderly people, homemakers and low-literacy users, and a spoken explanation of a confusing rule helps.
- **But the final fix is a physical biometric step**, and the decision tree is small. Voice explains and routes; it does not complete the task.

### Competitive class
**B.** Booking and payment are well served. Diagnosis, routing and escalation are not.

### Hackathon feasibility
**High.**
- The cause tree is small: not authenticated → which channel; face auth failing → mobile-Aadhaar link or distributor; fingerprint failing → iris or delivery-agent device; PMUY 8th/9th refill rule; subsidy released but not credited → bank NPCI/Aadhaar seeding.
- It shares the Aadhaar–bank (NPCI mapper) nodes with Haq Saathi.
- It needs no government APIs. Photo inputs are an OMC SMS, a MyLPG screenshot, or the passbook.

### Weekend validation
**Best of the four areas.**
- Every household uses LPG.
- On campus you can reach mess staff, housekeeping and guards, and students can call parents and grandparents.
- The 1 Oct 2026 rule is current.
- Measurable: percentage of users who get the correct next step, time to the correct answer versus calling a helpline, and percentage of locked users who actually got unlocked within 48 hours. That last one is follow-up, so it may slip into the week.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 11/15 | Hits every household. About 3.1 crore were unauthenticated (derived). Cooking gas is a daily need and connections are being locked. But the money per refill is modest (about Rs 210–300) and the drive is a one-time catch-up. |
| Unmet need & gap | 9/15 | No diagnostic tool, only booking tools. But the main fix ("go to the distributor") is widely publicised. |
| Importance of voice | 10/15 | Elderly and low-literacy users, and app-first channels fail them. The final action is still physical biometrics. |
| Innovation & differentiation | 7/15 | Clear "doctor" framing, but a thin problem space with few branches. |
| Technical feasibility | 8/10 | Small deterministic tree, easy to make correct. |
| Hackathon MVP feasibility | 9/10 | Very buildable in 2.5 days. Reuses Haq Saathi components. |
| Impact & measurability | 7/10 | Real users reachable on campus this weekend, with clear metrics. |
| Round-3 potential | 4/10 | Time-limited problem that shrinks as authentication completes. Weak standalone story. |
| **Total** | **65/100** | |

### Verdict
**(b) STRONG BRANCH. This is the most useful one to add now.** It is the same shape: status/SMS → cause → office (distributor, bank, OMC helpline) → exact request sentence.
- It gives Haq Saathi a **weekend-validation path that is easier than pensions**: campus staff and students' families all have LPG.
- It shows the taxonomy generalises across DBT schemes.

Recommendation: add 4–6 LPG leaves to the cause taxonomy and test them with campus staff alongside the pension flow. It **does not beat** Haq Saathi as a standalone because the problem is time-limited and the stakes per incident are lower.

---

## 4. PMAY-G / PMAY-U housing instalments

### Who has it
Rural (and urban BLC) beneficiaries whose 2nd or 3rd instalment is stuck. Causes include:
- the stage geo-tag photo was not uploaded;
- the inspection was not recorded;
- the payment was not generated;
- the account is frozen or dormant, or Aadhaar seeding lapsed;
- the state lacks funds;
- middlemen demand money.

### Evidence
- **Scale.** NBM&CW (citing MoRD in the Lok Sabha), 12 Aug 2026: https://www.nbmcw.com/news/infra-development/pmay-g-3-12-crore-rural-houses-completed-79-lakh-under-construction.html
  - 3.91 crore PMAY-G houses sanctioned.
  - 3.12 crore completed.
  - **79 lakh under construction** as of 3 Aug 2026. Each still needs instalments.
- **Delays.** As of 22 Oct 2024, 12.59 lakh incomplete houses were delayed by more than 12 months. 2.12 lakh landless beneficiaries had received no assistance. ThePrint (Standing Committee), 1 Jan 2025: https://theprint.in/india/governance/37-of-landless-pmay-gramin-beneficiaries-yet-to-get-a-house-parliamentary-panel-says/2426714
- **CAG audit of Uttar Pradesh (Report No. 8 of 2025).**
  - 20,215 houses sanctioned in 2016-23 were incomplete as of Mar 2025.
  - In Hardoi, 60% of identified beneficiaries were left out of AwaasPlus because they had not been geo-tagged.
  - There were large backlogs of SECC-versus-bank name mismatch cases.

  https://cag.gov.in/uploads/download_audit_report/2025/Ch-IV_PA_PMAY-ReportNo-8_English_05-15-2025-signed-copy-2-0694bb7854c4153.00092569.pdf
- **Lived experience.** Manipur (Kakching) beneficiaries have waited since Dec 2023 for their 2nd and 3rd instalments, and families went into debt. Middlemen allegedly took cuts (an allegation). Sangai Express, 15 Dec 2025: https://www.thesangaiexpress.com//Encyc/2025/12/15/by-our-staff-reporter-imphal-dec-14-beneficiaries-of-the-pradhan-mantri-awas-yojanagramin-pmay-g-housing-for-a.html
- **Formal grievances are rare.** Only 2,486 CPGRAMS complaints came in between Apr 2016 and Jul 2025. Grievance officers are designated at panchayat, block, district and state level, with a 15-day disposal rule. The Awaas+ 2024 app has self-survey, face authentication and eKYC. LS Unstarred Q2722, 5 Aug 2025: https://eparlib.sansad.in/bitstream/123456789/2994468/1/AU2722_aI7DLK.pdf
  - Assumption: the low count reflects how hard formal channels are to use, not a lack of problems. **Not verified.**
- **PMAY-U instalment-stuck data: not verified** (nothing solid found in this sweep).

### How it is solved today
- Gram panchayat secretary or rozgar sahayak → BDO → DRDA or Collector.
- CPGRAMS and state CM helplines.
- RTI.
- A step-by-step guide exists on righttoinformation.wiki (created 2 Jul 2026, updated 24 Nov 2026), but it is an unofficial wiki with low reliability: https://righttoinformation.wiki/practical-guides/pmay-rural-instalment-stuck-geotag-inspection

### Existing solutions
- AwaasApp (geo-tagging, used by officials and beneficiaries), the Awaas+ 2024 survey app, the PMAY-G dashboard, social audits and the CPGRAMS portal.
- No voice or AI beneficiary assistant was found for "instalment stuck" (**not verified exhaustively**).

### Why they fail
The beneficiary cannot see which stage is blocking. Most fixes sit with officials (the geo-tag upload, the inspection, the FTO). Local power dynamics, including middlemen, discourage complaints.

### Is voice essential?
**Moderately for intake, weak for the fix.** Users are rural and low-literacy, so voice fits. But the beneficiary's own power to act is limited to "push the panchayat or BDO in writing" and "fix the bank seeding". A printed, dated written request actually matters here, which fits Haq Saathi's Action Slip.

### Competitive class
**A/B.** No beneficiary-side diagnosis tool was found.

### Hackathon feasibility
**Moderate.** The stage taxonomy is clear: sanction → 1st instalment → plinth geo-tag → 2nd → lintel/roof geo-tag → 3rd → completion. Without the PMAY MIS or APIs, it would be a diagnostic built from what the user says or a screenshot of the AwaasSoft beneficiary report.

### Weekend validation
**Weak.** Beneficiaries are rural. On campus you could at best find construction workers or support staff from villages. The sample would be small and opportunistic.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 11/15 | Rs 1.2–1.3 lakh at stake, half-built houses and debt. 79 lakh houses under construction. Per-family frequency is low (3 instalments). |
| Unmet need & gap | 9/15 | Clear gap: no beneficiary-side diagnosis tool, and formal grievances are almost unused. |
| Importance of voice | 8/15 | Fits the users, but the fixes are administrative. |
| Innovation & differentiation | 8/15 | Little competition. |
| Technical feasibility | 7/10 | Stage logic is straightforward without APIs. |
| Hackathon MVP feasibility | 7/10 | Buildable, but the demo data is synthetic. |
| Impact & measurability | 3/10 | Hard to reach real beneficiaries this weekend. |
| Round-3 potential | 6/10 | Good fit as a Haq Saathi branch for a large rural audience. Low standalone pull. |
| **Total** | **59/100** | |

### Verdict
**(b) STRONG BRANCH for Round 3, not for this weekend.** The shape is the same:
- stage geo-tag pending → panchayat secretary or BDO, with a dated written request;
- payment failed → bank Aadhaar/NPCI seeding, reusing the Haq Saathi node;
- not resolved in 15 days → grievance officer or CPGRAMS draft.

It is useful in the Round-3 deck to show that the taxonomy extends to big-ticket DBT. It does not beat Haq Saathi as a standalone.

---

## Cross-area summary

| Area | Score | Class | Verdict | Weekend validation vs pensions |
|---|---|---|---|---|
| PMFBY crop insurance | 60 | C | REJECT standalone. Keep only a tiny "claim payment failed" leaf. | Worse (off-season, no farmers) |
| Land records / mutation | 52 | B/C | REJECT. Keep one PM-KISAN land-seeding leaf. | Worse (outcomes take months) |
| LPG PAHAL / PMUY eKYC | 65 | B | **STRONG BRANCH, add now** | **Better** (every household; campus staff; rule went live 1 Oct 2026) |
| PMAY-G instalments | 59 | A/B | STRONG BRANCH for Round 3 | Worse |

- None of the four areas beats Haq Saathi 2.0 (73–83).
- **Clearest unmet gap:** PMAY-G. There is no beneficiary-side tool and CPGRAMS is barely used. But it cannot be validated this weekend.
- **Best validation path:** LPG.
- **Strategic note.** All four share the Aadhaar–bank–NPCI seeding and name-mismatch nodes. That supports pitching Haq Saathi as a *cross-scheme DBT cause engine*, with pensions first, LPG as a second leaf set to test this weekend, and PMAY-G and PM-KISAN land seeding on the Round-3 roadmap.
- **Competitive caution for the deck.** Kisan e-Mitra (voice; PM-KISAN, PMFBY, KCC) and Bharat-VISTAAR (AI voice call, launched Feb 2026, Hindi and English) are the government's own voice agents in the farm space. Avoid pitching a farm-first product against them.

## Source reliability notes
- **High:** Lok Sabha answers (eparlib), the CAG report, and PIB / News On AIR.
- **Medium:** ThePrint, Down To Earth, Telangana Today, Patrika, Business Today, GoodReturns, Free Press Journal.
- **Low:** righttoinformation.wiki, citizennest, and bank or fintech explainers (Shriram, Bajaj). Use them only for process descriptions.
- Some article dates came from page metadata via WebFetch summaries. The Kisan e-Mitra (TechObserver) and BPCL voice-booking (Zee Biz) dates were not available.


---

# Part 3 — Sweep B: life certificates, courts, FIR, Aadhaar (agent file)


Access date for every source below: 28 Nov 2026. Publication dates are given next to each source. Research used WebSearch/WebFetch only.
Benchmark: Haq Saathi 2.0 (pension-first DBT Payment Doctor), scored 83 by us and 73 by the independent reviewer.
Conventions: "Not verified" means I could not confirm it from a fetched source. "Assumption:" marks our own reasoning. Quotes are kept under 15 words.

---

## Area 1: How state social pensioners prove they are alive each year

### Who has the problem
Elderly, widow and disability pensioners in state social-security schemes, including the state-run part of NSAP. NSAP alone has covered roughly 3 crore pensioners since 2011-12 ([The Wire, 4 Feb 2025](https://thewire.in/news/budget-for-national-social-assistance-programme-remains-stagnant-yet-again); the figure comes from the page summary). Their children and helpers (e-Mitra/CSC operators, panchayat staff) carry the problem with them.

### Evidence of severity and frequency (sourced)
- **Rajasthan, mass cancellations.** 13.54 lakh of 90.98 lakh pensioners had their pensions cancelled (government figures). Causes reported: mandatory eKYC (since Dec 2022), people wrongly marked "dead" or "out of state", Jan Aadhaar records deleted with no reason shown, fingerprints that would not scan, and mismatched age or name. An MKSS activist called it "digital murder". Source: [ThePrint, 8 Nov 2024](https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032).
- **Earlier wave.** At least 15.5 lakh Rajasthan social-security pensioners stopped receiving payments after January 2024 over "verification issues" ([Deccan Herald, 5 Mar 2024](https://www.deccanherald.com/amp/story/india%2Frajasthan%2Frajasthan-govt-stops-pension-of-155-lakh-social-security-pensioners-2923239)).
- **The annual cycle is still running in 2026.** In Jaipur district, 1,36,936 of about 5.95 lakh pensioners had not finished their annual physical verification before the 31 Mar 2026 deadline. The penalty for missing it is a proposal to stop their pension ([Patrika, 20 Mar 2026](https://www.patrika.com/en/jaipur-news/rajasthan-pension-scheme-1-36-lakh-beneficiaries-risk-losing-pension-if-task-not-completed-by-march-31-20439716)). Statewide, about 89 lakh pensioners were 96.5% verified. The minister ordered a 15-day district drive for the rest; my arithmetic puts that at about 3.1 lakh people ([Patrika, 29 May 2026](https://www.patrika.com/jaipur-news/rajasthan-pension-verification-campaign-for-pending-pensioners-15-days-drive-20621938)).
- **Biometric failure rates (Rajasthan SJED data, Jan–Apr 2025, 59.2 lakh transactions).** Fingerprint requests succeeded 76.27% of the time and face requests 69.11%. On one day in May 2025, only 390 of 747 face attempts succeeded. OTP succeeded more than 90% of the time, but officials do not trust OTP because family members might keep drawing a dead person's pension. Fixing biometric data is slow, and failures come with no stated reason. Source: [The Wire, 6 Jan 2026](https://m.thewire.in/article_pdf/government/no-match-rajasthans-push-for-facial-authentication-on-pensioners-leaves-many-behind) (Pulitzer-supported; the Pulitzer page itself failed to load).
- **Wrongly marked dead.** Gattu Devi, 85, a widow pensioner in Ajmer, was declared dead by the panchayat samiti without verification. She made three or four e-Mitra visits, but her fingerprints would not register. The case was resolved only after it reached officials, and then a field worker verified her ([ThePrint/PTI, 30 Apr 2023](https://theprint.in/india/85-yr-old-woman-stops-receiving-pension-after-being-declared-dead-on-paper/1547734/)).

### How it is solved today
- Rajasthan offers three routes: an e-Mitra centre, a smartphone (RajSSP app plus UIDAI FaceRD, launched 15 Feb 2023, with a blink check), or an authorised officer ([Indian Masterminds, 11 Mar 2023](https://indianmasterminds.com/features/change-makers/pensioners-in-rajasthan-need-not-run-around-to-prove-they-are-alive-thanks-to-this); Patrika, 20 Mar 2026).
- If someone is marked dead or out of state, the panchayat sends a letter to SJED, followed by biometric verification at the block office. If biometrics fail, the BDO (rural) or SDM (urban) can receive the OTP on their own phone. Source: ThePrint, 8 Nov 2024.
- The NIC "Rajasthan Social Pension" app shows application and payment status ([NIC Appscape, Apr 2026](https://informatics.nic.in/files/websites/april-2026/rajasthan-social-pension.php)). That page mentions no voice or IVR.

### Existing solutions and their limits
- **Central DLC / Jeevan Pramaan.** DLC Campaign 4.0 (1–30 Nov 2025) generated about 1.54 crore digital life certificates, more than 91 lakh of them by face authentication. It covered central, EPFO, state-government and autonomous-body pensioners. The release does not mention state social-security pensioners ([PIB, 1 Dec 2025](https://pib.gov.in/PressReleasePage.aspx?PRID=2196906)). Assumption: social pensioners are mostly outside DoPPW's campaigns and depend on state systems such as RajSSP and e-Mitra.
- **UIDAI × Sarvam voice agents.** Sarvam's customer story (published 9 Mar 2026) lists four use cases: enrolment/update feedback, fraud alerts, Jeevan Pramaan guidance (Aadhaar app onboarding plus DLC application and verification), and age verification for people 70+. It claims 4–6 crore residents served, carried over phone calls, running air-gapped inside UIDAI ([Sarvam, 9 Mar 2026](https://www.sarvam.ai/stories/aadhaar)). The page does not say whether calls are inbound or outbound. Not verified: whether it covers state social pensioners, and whether it helps after a verification fails.
- **Competitive class: B.** The rails exist (apps, e-Mitra, officer OTP fallback). I found nothing that tells a pensioner "your status says X, go to Y, ask for Z" in their own language, especially when the status is dead, out of state, or a biometric failure.

### Is voice essential or decorative? (critical view)
- Voice cannot fix the core failure: faces and fingerprints that will not match. That needs a human or OTP fallback.
- Voice helps in two places: (a) an elderly or semi-literate person describing what happened ("pension band, e-Mitra pe angootha nahi laga"), and (b) explaining the fallback route aloud (BDO/SDM OTP, panchayat letter). This duplicates the guidance Haq Saathi already gives.
- Verdict on voice: useful, not transformative.

### Demo feasibility
High. It is a deterministic decision tree: status → cause → office → request sentence → Action Slip. Rajasthan-specific rules can be hard-coded. No government API is needed.

### Weekend validation from campus
Moderate. Students are not pensioners. Possible routes: campus staff (guards, mess and housekeeping workers) whose parents receive state pensions, and family phone calls. Assumption: 5–10 such conversations are achievable this weekend, but whether people will share pension problems is not verified.

### Standalone score (strict)
| Criterion | Score | Reason |
|---|---|---|
| Severity /15 | 13 | Lakhs cut off each cycle; sourced failure rates of 24–31% per attempt. |
| Unmet need & gap /15 | 9 | Apps, e-Mitra and officer OTP exist; the gap is guidance after a failure, not verification itself. |
| Importance of voice /15 | 8 | Voice cannot fix biometric mismatch; it helps only with intake and explanation. |
| Innovation & differentiation /15 | 7 | Already a node in Haq Saathi; Sarvam/UIDAI covers Jeevan Pramaan guidance. |
| Technical feasibility /10 | 8 | Rules plus ASR/TTS. |
| Hackathon MVP feasibility /10 | 8 | Narrow flow, mock data. |
| Impact & measurability /10 | 6 | Clear metric (pension restored), but hard to measure this weekend. |
| Round-3 potential /10 | 6 | Narrower than Haq Saathi. |
| **Total** | **65/100** | |

### Verdict: (b) STRONG BRANCH. Do not pivot.
Deepen Haq Saathi's "life certificate" node into a state-social-pension sub-tree:
- Annual physical verification missed or deadline coming → e-Mitra / RajSSP self-verification / authorised officer.
- Status "dead" or "out of state" → panchayat letter to SJED, then block biometric verification.
- Fingerprint or face failure → ask the BDO (rural) or SDM (urban) for OTP verification on their phone.
- Jan Aadhaar record deleted → state helpline or district collector.

This gives the clearest sourced severity of the four areas and the best match for Haq Saathi's "status → office → exact ask" shape. Use the Rajasthan figures (13.54 lakh; 69% face success) on a deck slide.

---

## Area 2: Court case status for litigants

### Who has the problem
Parties in 4.76 crore pending district and subordinate court cases (NJDG, as of 31 Dec 2025; UP 1.13 crore), 63.7 lakh High Court cases and 92,101 Supreme Court cases ([IANS, 13 Feb 2026](https://ianslive.in/over-476-crore-cases-pending-across-indian-courts-govt-tells-parliament--20260213184542)). The weakest users are low-literacy litigants, accused people on bail, and parties without a lawyer.

### Evidence of severity
- Lawyers in Telangana estimate about 50% of litigants do not know how to check case status. Many illiterate litigants "depend mainly on their lawyers". Some lawyers reportedly do not teach clients to check, so they can keep charging fees. An advocate claims that missing three hearings can lead to a non-bailable warrant (his claim, not verified) ([Deccan Chronicle, 23 Mar 2025](https://www.deccanchronicle.com/southern-states/telangana/litigants-in-dark-about-e-courts-app-1868554)). This is anecdotal, not a survey.
- Court websites suffer timeouts at the ~6 pm cause-list rush, captchas, exact-number searches, renumbering when a case is transferred, and wrong data. In a small survey (~70 people), a majority hit these problems at least half the time, and users often end up calling the clerk or lawyer to confirm ([ThePrint opinion, 6 Jul 2026](https://theprint.in/opinion/counting-on-law/indian-court-websites-access-to-justice/2978753/); the author runs a legal-tech firm, so possible bias).
- Supreme Court "tentative dates" keep rolling over, and clients suspect their lawyers of hiding dates ([LiveLaw, 22 Apr 2026](https://www.livelaw.in/articles/finding-next-date-531231)).
- Not found: a large survey measuring litigants' awareness of their next hearing date. The DAKSH access-to-justice survey pages I fetched did not include this.

### How it is solved today and existing tools
- **eCourts Services app:** 3.84 crore downloads. **SMS:** more than 4 lakh per day. **Email:** more than 6 lakh per day. **e-Sewa Kendras:** 2,584 functional as of 30 Jun 2026 (another table in the same document says 1,806). **AI:** judge- and registry-side tools (PANINI translation, ASR-SHRUTI dictation, LegRAA research). Judgments are translated into 18 languages. Source: [PIB backgrounder, 7 Aug 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc202687946901.pdf). No citizen-facing voice tool is listed. SUVAS and SUPACE are not in that document.
- **WhatsApp alerts:** the Supreme Court (Apr 2024) and Kerala HC (Oct 2025) send case updates on WhatsApp (search results only, not fetched).
- **IVRS:** some courts list IVRS numbers (e.g., MP HC 0761-2637400 on [district.mphc.gov.in](https://district.mphc.gov.in/en/ecourt), page undated). Its scope is not verified.
- **Legal advice:** Tele-Law and Nyaya Setu on WhatsApp exist (search results only).
- Not verified: the exact eCourts SMS-pull number and format.

### Competitive class: B
Status data is widely pushed by SMS, app and WhatsApp. What is missing: (1) turning stage jargon ("for evidence", "PW-1 present", "NBW issued", "for orders") into a spoken explanation of what the litigant must do, in their language; and (2) a way in for people without the CNR number.

### Is voice essential or decorative? (critical view)
- Input: the key is a 16-character CNR or a case number. Speaking it is worse than typing or photographing it, so a photo of the summons or case slip is the better input.
- Output: a spoken explanation ("next date 12 Jan; you must be present or a warrant may issue; take your bail bond copy") is useful for low-literacy users.
- Overall: half essential. Hindi and regional text plus TTS on top of existing SMS would capture most of the value.

### Risks
- Explaining a case stage can drift into legal advice, which carries liability.
- No public API: eCourts uses captchas, so the demo must use mock data.
- The "office" in "status → office → exact ask" is almost always your lawyer or the court clerk, so there is no bureaucratic routing of the kind that makes Haq Saathi valuable.

### Weekend validation
Weak from campus. A visit to a district court complex is possible (Assumption: courts may be closed on 29–30 Nov, a weekend; not verified). Lawyers' clerks could be interviewed, but they are not the target user.

### Standalone score
| Criterion | Score | Reason |
|---|---|---|
| Severity /15 | 10 | Huge pendency, but missed-hearing harm is anecdotal. |
| Unmet need & gap /15 | 8 | SMS, app and WhatsApp already push dates; the gap is explaining what a stage means. |
| Importance of voice /15 | 7 | CNR input is bad by voice; only the output explanation benefits. |
| Innovation & differentiation /15 | 9 | No citizen voice explainer found. |
| Technical feasibility /10 | 7 | Jargon lexicon is doable; no API. |
| Hackathon MVP feasibility /10 | 7 | Mock cases only. |
| Impact & measurability /10 | 4 | Cannot validate with real litigants this weekend. |
| Round-3 potential /10 | 5 | Legal-advice liability; lawyers are gatekeepers. |
| **Total** | **57/100** | |

### Verdict: (c) REJECT
It does not beat Haq Saathi and does not fit as a branch: there is no office to route to, the users are different, and there is legal liability. At most, mention it as a future vertical for the same "explain my status" engine.

---

## Area 3: Police FIR / complaint status

### Who has the problem
Victims and complainants, especially women, migrants, people who do not speak the local language, and cyber-fraud victims.

### Evidence of severity
- In *Lalita Kumari* (2013), the Supreme Court noted that unregistered ("burked") crime may run to about 60 lakh cases a year. A Maharashtra internal survey (HT, 2017) found FIRs were not filed in 50% of cases. In an Assam CAG audit, FIRs took 170 days on average to sync to CCTNS. All are as cited in the [Takshashila LEPF brief, 3 Nov 2025](https://takshashila.org.in/content/publications/20251103-LEPF-Policy-Brief-AI-Assisted-FIR-Registration.html); originals not checked.
- Maharashtra recorded 958 e-FIRs and 12,398 zero FIRs from Jul 2024 to Sep 2025. The CM directed better "real-time case updates for complainants", which implies they are weak today ([FPJ, 8 Nov 2025](https://www.freepressjournal.in/mumbai/maharashtra-records-958-e-firs-12398-zero-firs-cm-devendra-fadnavis-pushes-digital-policing-faster-justice-under-new-law)).
- Section 193(3) BNSS requires police to tell victims about investigation progress within 90 days. The P&H HC ordered the DGPs of Punjab, Haryana and Chandigarh to ensure compliance ([Tribune, 11 Nov 2024](https://tribuneindia.com/news/high-court-orders-dgps-to-ensure-probe-updates-to-victims-within-90-days)).

### Existing voice and AI tools (2026): crowded
- **Hyderabad "AI Copwriter"** (23 May 2026): officers record spoken complaints, which are transcribed and translated in 10 languages, in 80+ stations ([Siasat](https://www.siasat.com/hyderabad-police-launch-indias-first-ai-multilingual-complaint-filing-app-3475794/)). Police-side.
- **Hyderabad C-Mitra** (launched 9 Jan 2026): a human team calls cyber-fraud victims and AI drafts the complaint; 100+ FIRs in 10 days ([ThePrint, 19 Jan 2026](https://theprint.in/india/ai-powered-c-mitra-initiative-facilitates-100-firs-in-10-days-by-hyderabad-police/2831364)).
- **Anantapur "AI Prajavani"** (3 Jun 2026): a citizen speaks the complaint, it becomes a formal written complaint, and the citizen gets a printed copy. Aimed at people with limited literacy ([Deccan Chronicle](https://www.deccanchronicle.com/southern-states/andhra-pradesh/anantapur-sp-launches-ai-powered-grievance-recording-system-1961122)). Note: "speak → printed slip" is almost Haq Saathi's own pattern.
- **Mehdipatnam (Hyderabad) AI complaint kiosk** (19 Sep 2026): multilingual complaints with digital tracking; pilot ([Telangana Today](https://telanganatoday.com/vc-sajjanar-launches-ai-based-complaint-kiosk-at-mehdipatnam-police-station)).
- Search results only, not fetched: Pune Baner AI-FIR pilot (2026) and Nagpur women cops trained on AI complaint registration (Mar 2026).

### Competitive class: C
Police departments are adopting voice intake quickly. Citizen-side status tracking and "police refused my FIR, what now" guidance (BNSS remedies: complaint to SP, then magistrate) is less covered, but that is legal-rights advice for crime victims.

### Is voice essential?
Yes for intake, and the police are already doing that. For status tracking it is marginal, because the answer depends on police data with no API.

### Risks
- Users are crime victims (trauma, safety, privacy).
- Advising on police refusal carries liability.
- No data access.
- Ethically, you cannot recruit crime victims on campus over a weekend.

### Standalone score
| Criterion | Score | Reason |
|---|---|---|
| Severity /15 | 12 | Large under-registration, though the figures are old (2013, 2017). |
| Unmet need & gap /15 | 6 | Five or more police voice/AI intake tools launched in 2026. |
| Importance of voice /15 | 9 | Strong for intake, weak for status. |
| Innovation & differentiation /15 | 5 | Anantapur already does "speak → printed complaint". |
| Technical feasibility /10 | 7 | Doable with mocks. |
| Hackathon MVP feasibility /10 | 6 | Legal templates are sensitive. |
| Impact & measurability /10 | 3 | No ethical weekend validation. |
| Round-3 potential /10 | 4 | Hard to adopt without police partnership. |
| **Total** | **52/100** | |

### Verdict: (c) REJECT
The space is crowded and sensitive, and it cannot be validated this weekend. Useful only as competitor evidence: AI Prajavani shows officials already accept the "speak → printed slip" model, which supports Haq Saathi's Action Slip on a deck slide.

---

## Area 4: Aadhaar update and enrolment failures

### Who has the problem
Everyone who depends on DBT, school admission or exams. Children due for mandatory biometric updates (MBU) at ages 5 and 15. Manual workers and elderly people whose fingerprints fail. Women and rural residents whose old documents lack QR codes.

### Evidence of severity
- More than 7 crore children had not completed their MBU (as of Jul 2025). Updated biometrics are needed for school admission, scholarships, entrance exams and DBT, and missing the update before age 7 may lead to deactivation ([FPJ, 20 Jul 2025](https://www.freepressjournal.in/business/uidai-to-begin-biometric-updates-for-children-via-schools-7-crore-aadhaar-holders-yet-to-complete-mandatory-process)). A school drive then completed more than 1 crore MBUs in 83,000 schools in about 5 months, and fees for ages 7–15 were waived from 1 Oct 2025 for a year ([UIDAI/PIB, 8 Feb 2026](https://uidai.gov.in/images/UIDAI_conducts_1Cr_MBUs_for_school_children_in_5_months.pdf)). The release gives no remaining-pending number.
- **LibTech study at a Ranchi Aadhaar Seva Kendra** (100 respondents, Mar–May 2025):
  - Only 88 ASKs nationwide, 5 in Jharkhand.
  - A one-letter name mismatch can cause rejection.
  - DOB proof must carry a QR code, so older documents are rejected.
  - Repeat visits: one woman was on her 6th visit.
  - One application showed "under process" for nearly three years.
  - Helpline 1947 answers were often unhelpful.
  - A 55-year-old was denied a state pension over a wrong DOB in Aadhaar.
  - A girl's Aadhaar was deactivated after a failed biometric update.

  Source: [The Wire, 6 Aug 2025](https://m.thewire.in/article/government/queues-rejections-ambiguity-the-daily-trials-of-wanting-a-working-aadhaar). This is the strongest evidence that Aadhaar problems cascade into pension and DBT failures.
- Rajasthan pension exclusions include age discrepancies across ID cards (ThePrint, 8 Nov 2024).

### Existing solutions (heavy official investment)
- **New Aadhaar App** (launched 28 Jan 2026; mAadhaar to be retired): address update from home with proof, face authentication and a ₹75 fee; mobile-number update; a tracking request number ([Business Today, 13 Jul 2026](https://www.businesstoday.in/amp/latest/trends/photo/uidais-new-app-changes-everything-heres-how-to-update-aadhaar-from-home-in-5-steps-542574-2026-07-13)). Not verified: whether name or DOB can be changed in the app.
- **UIDAI × Sarvam voice agents**, 10 languages (Hindi, English, Telugu, Tamil, Marathi, Gujarati, Kannada, Odia, Punjabi, Malayalam), on-prem and air-gapped. Use cases: enrolment/update feedback including overcharging, fraud alerts ([AIM, 18 Mar 2025](https://analyticsindiamag.com/ai-news-updates/uidai-sarvam-ai-partner-to-bring-ai-voice-and-fraud-detection-to-aadhar-in-10-indic-languages-1)), plus Jeevan Pramaan and 70+ age verification ([Sarvam, 9 Mar 2026](https://www.sarvam.ai/stories/aadhaar)). Not verified: any agent that diagnoses rejections.
- **Aadhaar Mitra AI chatbot** (2023, search results only), **1947 helpline**, and the UIDAI FAQ telling people with a rejected DOB/name/gender update to contact the Regional Office ([UIDAI FAQ](https://uidai.gov.in/en/296-english-uk/faqs/enrolment-update/aadhaar-enrolment-process/12796-my-date-of-birth-name-gender-update-request-got-rejected-and-i-have-been-asked-to-contact-the-regional-office-can-i-do-that-update-at-aadhaar-seva-kendra.html), undated).

### Competitive class: C
UIDAI owns the channel and already uses voice AI. The remaining gap is narrow: which document fixes my rejection reason, which update limit I have hit, and when I must go to the Regional Office.

### Is voice essential?
Moderately. Rejection reasons are short codes or SMS text, and a photo of the SMS plus a spoken explanation helps. Most of the value is in the rules engine, not the voice.

### Weekend validation: the best of the four
Students, campus staff and their families all have Aadhaar. Assumption: name/DOB mismatch stories are common enough to collect 15–20 in two days, but the frequency is not verified. Caveat: students are not the low-literacy target, so staff are the better test group.

### Standalone score
| Criterion | Score | Reason |
|---|---|---|
| Severity /15 | 11 | 7 crore pending MBU (2025); cascading exclusions documented. |
| Unmet need & gap /15 | 6 | New app, Sarvam agents, chatbot and 1947 already exist. |
| Importance of voice /15 | 7 | Mostly a rules engine plus a photo of the SMS. |
| Innovation & differentiation /15 | 5 | UIDAI itself is doing voice AI. |
| Technical feasibility /10 | 8 | Rejection-reason lookup table. |
| Hackathon MVP feasibility /10 | 8 | Easy mock flow. |
| Impact & measurability /10 | 7 | Best weekend-validation pool. |
| Round-3 potential /10 | 5 | UIDAI could ship this itself. |
| **Total** | **57/100** | |

### Verdict: (b) STRONG BRANCH, as an upstream root cause
Make "Aadhaar name/DOB mismatch" and "biometric update needed" explicit causes in Haq Saathi. Today they appear only as "name mismatch". Route: which document → ASK or Regional Office → exact request sentence. This also gives the team a credible weekend test: campus staff whose family DBT or pension failed because of an Aadhaar mismatch.

---

## Cross-area conclusions
1. **None of the four beats Haq Saathi 2.0 as a standalone.** Scores: 65, 57, 52, 57, all below our 83 and the reviewer's 73.
2. **Clearest unmet gap: Area 1.** Guidance after a state-pension verification failure is a real and well-sourced gap, and it sits inside Haq Saathi already. Use it to sharpen the pension-first story with Rajasthan numbers.
3. **Best weekend-validation path: Area 4.** Aadhaar mismatch interviews with campus staff and their families are the easiest real-user test, and they feed Haq Saathi's mismatch node.
4. **Competitor watch.** The UIDAI × Sarvam Jeevan Pramaan voice agent (Mar 2026) and Anantapur AI Prajavani (speak → printed complaint, Jun 2026) are both near Haq Saathi's pattern. The deck should position Haq Saathi as cross-scheme diagnosis after failure, not just intake or guidance.
5. **Reject courts and FIR** for this hackathon: no office routing, legal liability, and no ethical or feasible weekend validation.

## Items worth remembering (from this research, not from the user)
- Rajasthan face-auth success for pensioners is 69.11% and fingerprint 76.27% (Jan–Apr 2025, The Wire, 6 Jan 2026).
- The BDO/SDM OTP fallback for pensioners whose biometrics fail (ThePrint, 8 Nov 2024) is a concrete "exact ask" for the Action Slip.


---

# Part 4 — Sweep C: migrants, elderly, women safety, Deaf access (agent file)


Scaler x Wispr Flow "India Runs on Voice": Round 2 second sweep
Prepared: 28 Nov 2026 (all sources accessed 28 Nov 2026)
Benchmark: Haq Saathi 2.0, the pension-first voice "DBT Payment Doctor" (we scored it 83; the independent reviewer scored it 73)

Rules followed: figures appear only with a source; anything unverified is marked "not verified"; assumptions are labelled "Assumption:"; source text is paraphrased.

---

## 1. Migrant workers: wage theft, unpaid wages, contract disputes, remittances

### Who has the problem
Inter-state and intra-state casual migrant workers, mainly in construction, plywood, shops, restaurants and fish processing. Many are hired informally through contractors and often don't know the employer's full name or address.

### Evidence of severity and frequency (sourced)
- **India Labourline (ILL), national.** It was launched in July 2021 by Working Peoples' Charter with Aajeevika Bureau. By June 2022 it had registered more than 3,600 cases. The disputed wages totalled about Rs 8 crore, and Rs 2.1 crore was recovered. Most cases were wage disputes, mainly in construction. It had 7 counsellors covering Hindi, Marathi, Kannada and Telugu, and cost more than Rs 2 crore a year to run. Source: IndiaSpend, republished by Scroll, 4 Aug 2022. https://scroll.in/article/1029692/rs-2-crore-in-9-months-a-helpline-is-assisting-workers-in-recovering-wages
- **ILL Kerala chapter (Kochi, run by CMID), Oct 2022 to Dec 2023.** It received 1,093 complaints of non-payment or withheld wages, which was **98% of all complaints**. It intervened in 739 cases worth about Rs 1.3 crore and settled roughly a third. At the Ernakulam DLSA adalat on 17 Dec 2023, 38 cases were heard and **none were settled**, because no respondent appeared. **The main obstacle is lack of evidence**, such as job cards or written records. Officials estimate 10-12 lakh migrants in Kerala, against 6 lakh registered. Source: South First, 13 Jan 2024. https://thesouthfirst.com/news/helpline-unveils-₹1-3-crore-wage-theft-from-migrant-labourers-in-kerala-over-14-months
- **ILL Kerala over 18 months.** It logged 1,227 wage-theft complaints worth about Rs 2.41 crore. About Rs 55 lakh was recovered. 240 complaints were fully resolved and 153 partly resolved. None of the 48 DLSA referrals had been resolved. Source: The Hindu, via inkl; publication date not shown (Assumption: around mid-2024). https://inkl.com/news/migrant-workers-lodge-complaints-of-wage-theft-amounting-to-2-41-crore-in-18-months
- **e-Shram.** More than 31 crore unorganised workers are registered, with 14 schemes integrated. Source: News On AIR, 1 Dec 2025. https://www.newsonair.gov.in/government-says-31-crore-unorganised-and-5-lakh-gig-workers-now-on-e-shram-portal
- **Remittances (dated evidence).** In a CGAP and Centre for Micro Finance study of 274 migrants, 57% last used informal channels. Hawala cost about 4.6% of a Rs 2,000 transfer, India Post about 6% and banks about 3%. A bank transfer took about 2.5 hours in total. Source: CGAP blog, 18 Feb 2011. https://www.cgap.org/blog/how-do-migrant-workers-move-money-in-india. **Caveat:** this predates UPI. Current remittance friction is not verified. Assumption: UPI has sharply reduced transfer costs for smartphone users, so remittance is a weak problem area in 2026.

### How it is handled today
- Workers call helplines such as ILL, attend police mediation and DLSA adalats, get Assistant Labour Officers to follow up, and get referred to labour court through DLSA lawyers (South First, 13 Jan 2024).
- **SAMADHAN portal (Ministry of Labour).** It launched on 17 Sep 2020 for industrial disputes. A claims module added on 3 Oct 2022 covers delayed payment, unauthorised deductions, minimum wage, overtime, bonus and gratuity. https://samadhan.labour.gov.in/Faqs/about_us. In July 2026 the ministry promoted it to trade unions as covering claims under the new Labour Codes, with case tracking. Its languages are not stated (Devdiscourse, 17 Jul 2026). https://www.devdiscourse.com/article/law-order/3952043-labour-ministry-promotes-samadhan-portal-among-trade-unions. Note: this is unrelated to the rejected "Samadhan Didi" competitor.
- **14434** is verified as the **e-Shram registration help desk**, not a wage-complaint line. DoT allotted it to the Ministry of Labour around 19 Jul 2021. https://dotws.cdot.in/sites/default/files/short%20code%2014434%20to%20Ministry%20of%20Labour.pdf?download=1

### Existing solutions
| Solution | Status | Voice? | Languages | Limits |
|---|---|---|---|---|
| India Labourline (ILL) | Live since 2021; facilitation centres in several cities | Human phone counsellors (IVR not verified) | Hindi, Marathi, Kannada, Telugu (2022) | Expensive, limited hours (8am-6pm Mumbai, 2022), recovery rate roughly 25-35% by value |
| SAMADHAN portal | Live (govt) | No (web forms) | Not verified | Form-based, needs literacy and evidence |
| Bandhu (Gram Vikas, Odisha) | Pilot: 1,196 registrations across 22 districts | **Text WhatsApp** | Not stated | Location and emergency registry; grievance feature only "planned". Source: Guardian / The Migration Story via inkl, date not shown. https://www.inkl.com/news/india-s-scattered-workforce-the-chatbot-keeping-families-in-touch-during-emergencies |
| Jan Sahas / Migrants Resilience Collaborative | Large NGO programme | Not verified | Not verified | No product-level data on wage-claim tools was found (not verified) |
| Hyderabad Police "AI Copwriter" | Launched 23 May 2026 in more than 80 stations | **Voice-to-text complaint in about 10 languages**; migrants named as a target group | Hindi, Tamil, Bengali, Marathi and others | Police-side only; for criminal complaints, not labour wage claims. Source: Siasat, 23 May 2026. https://www.siasat.com/hyderabad-police-launch-indias-first-ai-multilingual-complaint-filing-app-3475794/ |

I found no AI voice tool that builds a worker's wage evidence (days worked, rate, contractor details, advances) and turns it into a SAMADHAN, Labour Department or DLSA claim. Not verified as absent; this is from 4 searches.

### Why current solutions fail
Evidence is missing because workers keep no records and contractors are informal. Respondents don't attend hearings. Workers move on, so follow-up breaks. Human helplines are costly and short-staffed. Portals assume literacy.

### Is voice essential?
**Partly.** Voice suits multilingual, low-literacy workers for **logging their work as they go** ("today 9 hours at X site, contractor Y, Rs 600") and for telling their story. But recovering wages depends on human negotiation, employers turning up, and enforcement. Voice doesn't fix the enforcement gap; it only makes the claim stronger.

### Competitive class: **B/C**
Human helplines exist (ILL). Voice complaint tools exist for police complaints (AI Copwriter). Nothing voice-first is aimed at wage evidence and labour claims (not verified).

### Hackathon demo feasibility
Medium. A speech-to-text step feeds a slot extractor (days, rate, employer, site, advances, amount owed). A rule engine then picks the route (ILL, Labour Officer, SAMADHAN, DLSA) and prints a claim slip. This shape is close to the Haq Saathi pipeline.

### Safety and ethics
Medium. The tool could raise false hopes of recovery. Workers could face retaliation if a contractor sees their phone. Data must stay on the device.

### Can it be validated on campus this weekend?
**Limited.** Campus housekeeping, security, mess and construction contract workers exist (Assumption: present at most campuses). But asking them about wage disputes with the college's own contractors creates power-imbalance and consent problems. Usability testing of the work-diary logging would be safe. Testing the dispute itself would not.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 13/15 | Wage theft is 98% of ILL Kerala complaints; sums are large relative to daily wages; recurring |
| Unmet need & gap | 11/15 | ILL and SAMADHAN exist but recover little; no evidence-capture tool found |
| Importance of voice | 11/15 | Strong for low-literacy multilingual logging; weak for the enforcement step |
| Innovation & differentiation | 10/15 | Spoken wage diary turned into a claim is new as far as found; adjacent to AI Copwriter |
| Technical feasibility | 7/10 | Speech-to-text, slot filling and rules are feasible; mixed-dialect numbers are hard |
| Hackathon MVP feasibility | 7/10 | One narrow flow is doable; the routing rules vary by state |
| Impact & measurability | 4/10 | Real recovery can't be measured within weeks; campus testing is constrained |
| Round-3 potential | 6/10 | NGO partner (ILL) path is plausible but not secured |
| **Total** | **69/100** | |

**Verdict: (b) STRONG BRANCH. Does not beat Haq Saathi.** "Unpaid wages, then which office, then the exact claim, then the evidence list" maps directly onto Haq Saathi's "status, office, exact ask" shape. The clearest overlap is **MGNREGA wage delays**, which are DBT payments and already fit Haq Saathi's taxonomy. Assumption: MGNREGA wage-delay data was not researched in this sweep. Keep private-employer wage theft as a Round-3 branch ("Wage Saathi" mode with a spoken work diary). Don't pivot.

---

## 2. Elderly isolation and emergency help

### Who has the problem
Adults aged 60 and over, especially those living alone or only with a spouse, widowed women aged 80 and over, and those with low income.

### Evidence (sourced)
- **LASI Wave 1** (72,000+ respondents aged 45+): **5.7% of people aged 60+ live alone**. Tamil Nadu and Nagaland have the highest shares. Source: Down To Earth, 3 Feb 2021, citing the LASI report released 6 Jan 2021. https://www.downtoearth.org.in/blog/lonely-twilight-highest-rate-of-seniors-living-alone-in-tamil-nadu-nagaland-75346
- **UNFPA India Ageing Report 2023**: the elderly share will exceed 20% by 2050. More than 40% of the elderly are in the poorest wealth quintile, and about 18.7% have no income. The 80+ group is dominated by widowed, highly dependent women. Source: UNFPA India, 27 Sep 2023. https://india.unfpa.org/en/news/india-ageing-elderly-make-20-population-2050-unfpa-report
- **Elderline 14567 (MoSJE, under AVYAY)**: launched 1 Oct 2021. It has received **more than 29 lakh calls**, of which more than 8.67 lakh were "actionable" (information, guidance, emotional support, field intervention). It runs in 32 states and UTs. It coordinates referrals and gives no direct money. Source: PIB, 23 Sep 2026. https://www.pib.gov.in/PressReleasePage.aspx?PRID=2314163
- **Elderline early call mix** (to about May 2022): 5.07 lakh calls in total, of which 84% were non-serviceable (drops, nuisance calls, out of scope, out of hours). Of the 79,051 serviceable calls, **pension was the top category at 22,430 (about 28%)**. Abuse made up 4,748 and emotional support 1,856. Source: PTI via Telangana Today, 8 May 2022. https://telanganatoday.com/national-helpline-for-elderly-receives-over-79000-calls-seeking-support
  - **Important for Haq Saathi:** pension problems were the largest serviceable need on the national elder helpline. This supports a pension-first focus.
- **Falls:** LASI-based fall-prevalence papers exist, e.g. PMC9374260 and PMC9167508, but I could not open them (blocked by a captcha), so **no fall figure is given (not verified)**.

### How it is handled today
Family phone calls, neighbours, Elderline 14567, 112 ERSS, paid eldercare services, and voice assistants.

### Existing solutions
| Solution | Status | Voice? | Languages | Notes |
|---|---|---|---|---|
| Elderline 14567 | Live in 32 states and UTs (PIB, Sep 2026) | Human phone line | State languages (not verified) | High share of non-serviceable calls in early data |
| Emoha | Commercial; plans "from Rs 1,999/month"; panic button, wearable alerts, 24/7 emergency line, companion check-ins | Not described | Not stated | Urban and paid. Site title claims "100,000+ seniors" (company claim, not verified). https://emoha.com |
| Saathi AI | Launched on Product Hunt 17 Apr 2026, plus a "Silver saathi" launch 22 Jul 2026 | **Voice-first AI companion for elderly Indians** | Hindi and English | https://www.producthunt.com/products/saathi-ai |
| Amazon Alexa | Live; reminders, hands-free calling, devotional audio; promoted to seniors | Voice | English, Hindi, Hinglish | No emergency feature mentioned. Amazon India page, around 2022. https://www.aboutamazon.in/md/news/devices/transcending-age-barriers-alexa-becomes-part-of-indian-homes |
| Samarth (eldercare) | Not verified in this sweep | Not verified | Not verified | No source found |

### Why current solutions fail
Paid services are urban and cost Rs 2,000 a month or more. Helplines are reactive and hard to reach (84% non-serviceable early on). Companions don't connect to entitlements or emergencies.

### Is voice essential?
Voice is **natural** for elderly people with poor vision or low literacy, so the input mode is strong. But for emergencies, a **one-tap SOS button or fall sensor beats speech**: a person who has fallen may be unable to speak, or too far from the phone. For companionship, voice is the core feature but the space is crowded.

### Competitive class: **C/D**
Companionship is class C (Saathi AI, Alexa). Emergency response is class C/D (Emoha, 112, Elderline).

### Hackathon demo feasibility
A companion demo is easy. An emergency demo is not credible: real fall detection, dispatch and 112 integration can't be shown in 2.5 days.

### Safety and ethics
High for emergencies: a missed emergency or false reassurance can cost a life. Medium for companionship: emotional dependency and data privacy concerns.

### Can it be validated on campus this weekend?
Partly. Students' grandparents can test it by phone, and older campus staff could too. That works for companionship, not for emergency outcomes.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 11/15 | Real and growing (5.7% of 60+ live alone; 40% in the poorest quintile) but not acute for most |
| Unmet need & gap | 7/15 | Elderline, Emoha, Saathi AI and Alexa already cover large parts |
| Importance of voice | 12/15 | Voice is natural for seniors; weaker for emergencies, where SOS or sensors work better |
| Innovation & differentiation | 5/15 | A voice-first Hindi companion already exists (Saathi AI, Apr 2026) |
| Technical feasibility | 7/10 | Companion is easy; emergency is hard |
| Hackathon MVP feasibility | 6/10 | Only the companion part can be demoed credibly |
| Impact & measurability | 5/10 | Loneliness scales exist but weekend effects are meaningless |
| Round-3 potential | 5/10 | Hard to differentiate |
| **Total** | **58/100** | |

**Verdict: (c) REJECT as a standalone.** Two things to harvest. First, the Elderline data shows **pension is the top serviceable elder need** (about 28% of serviceable calls, PTI, 8 May 2022), which belongs on the Haq Saathi deck. Second, "helper mode" for elderly pensioners (grandchild or neighbour as proxy) validates Haq Saathi's design.

---

## 3. Women's safety reporting

### Who has the problem
Women facing domestic violence, sexual harassment (including at the workplace), stalking, or public-space threats.

### Evidence (sourced)
- **NFHS help-seeking:** nearly 1 in 3 women experienced spousal violence. About **77% never told anyone or sought help**. Only about 9% sought help from institutions such as the police, and less than 2% from doctors or lawyers. Source: The Swaddle, 12 May 2022, citing the NFHS; NFHS-5 implied but not labelled. https://theswaddle.com/less-than-2-of-gender-based-violence-survivors-seek-medical-help-finds-nfhs-survey
- **181 Women Helpline:** more than 81.64 lakh women assisted from 1 Apr 2015 to 31 Oct 2024. It runs in 35 states and UTs, but not West Bengal, and refers callers to police, One Stop Centres and legal services. Source: Devdiscourse, citing a Rajya Sabha reply, 11 Dec 2024. https://www.devdiscourse.com/article/headlines/3190404-women-helpline-impacts-8164-lakh-women-says-ministry
- **181 quality problems:** since the 2022 Mission Shakti SOPs, the helpline mostly forwards calls to ERSS and OSCs and has lost follow-up powers. Test calls showed poor handling. About 300 of 786 OSCs were reportedly connected. A 2021 NITI Aayog study found **awareness of about 23.5%** (3,048 women across 12 capitals). Source: The Reporters' Collective, 3 Oct 2024. https://www.reporters-collective.in/womens-safety/tuned-out-launched-after-nirbhaya-helpline-fails-women
- **SHe-Box (workplace POSH):** 254 complaints in calendar year 2025 and 296 since the Aug 2024 relaunch, with 105 disposed. Source: SightsIn Plus, 16 Feb 2026, citing a Rajya Sabha reply. https://sightsinplus.com/practices/posh/she-box-report-2025-254-workplace-harassment-complaints-filed-on-govt-portal. The tiny numbers suggest heavy under-use.

### Existing voice or AI tools
- **Hyderabad Police "AI Copwriter"** (23 May 2026): victims speak their complaint, which is transcribed and translated in about 10 languages into a timestamped PDF. Deployed in more than 80 stations. https://www.siasat.com/hyderabad-police-launch-indias-first-ai-multilingual-complaint-filing-app-3475794/
- **Nagpur Police** (16 Mar 2026): 165 women police staff were trained to use voice-to-text AI for faster complaint entry. https://www.nagpurtoday.in/ai-joins-the-beat-165-women-cops-in-nagpur-trained-to-register-complaints-in-minutes/
- Many police WhatsApp AI chatbots appeared in search results, such as Nashik "Rakshak AI" and Tambaram, but were not opened (details not verified).
- A "voice-activated SOS app" headline appeared in Hindustan Times (via Magzter), but the details are not verified.
- Himmat Plus and the 112 India app SOS features are not re-verified in this sweep.

### Why current solutions fail
The barriers are social (stigma, family pressure, economic dependence), not interface problems. Helpline awareness is low and handoffs are weak.

### Is voice essential?
**Mixed, and partly harmful.** Speaking aloud during or near abuse can alert the abuser. Silent or discreet channels such as an SOS button or a disguised app are safer. After the incident, voice helps with telling the story and with literacy. But police-side voice capture already exists (AI Copwriter), and the bottleneck is willingness to report, not typing.

### Competitive class: **C**
Government helplines plus police-side voice AI already exist.

### Hackathon demo feasibility
Technically feasible as a voice-to-route-and-script tool. But it can't be safely validated, and a wrong routing or a data leak could put someone in danger.

### Safety and ethics
**Very high.** A student-built tool risks being discovered on a shared phone, giving incorrect legal advice, storing sensitive data, and offering false assurance in emergencies. Testing with real survivors needs trained counsellors and ethical oversight.

### Can it be validated on campus this weekend?
**No, not ethically with real survivors.** Only role-play or proxy usability testing is possible, which judges will discount.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 15/15 | 77% never tell anyone; very high harm |
| Unmet need & gap | 9/15 | Helplines exist but are weak (23.5% awareness); the gap is mostly social, not tooling |
| Importance of voice | 7/15 | Speaking can be unsafe during abuse; silent SOS is better; voice helps only after the incident |
| Innovation & differentiation | 5/15 | Police voice-complaint AI is already deployed (Hyderabad, Nagpur) |
| Technical feasibility | 7/10 | The pipeline is simple |
| Hackathon MVP feasibility | 5/10 | Buildable, but a responsible demo needs safeguards that can't be built in 2.5 days |
| Impact & measurability | 2/10 | No ethical weekend validation |
| Round-3 potential | 4/10 | Liability and partnership needs are heavy |
| **Total** | **54/100** | |

**Verdict: (c) REJECT.** Severe problem, but voice is not clearly better and can even be unsafe. The safety risk for a student tool is high, real-user testing is impossible, and police-side voice AI already exists.

---

## 4. Deaf and hard-of-hearing users: captioning a hearing person's speech in Indian languages

### Who has the problem
Deaf and hard-of-hearing people at counters (bank, hospital, ration shop, railway), in classrooms, and in medical consultations. This includes many elderly people with age-related hearing loss (Assumption).

### Evidence (sourced)
- **Census 2011:** hearing disability is **19% of India's disabled population** and speech disability 7%. Source: National Health Profile 2018, CBHI/MoHFW (figure 3.2.4; the label-to-percentage pairing was inferred from page order). https://cbhidghs.mohfw.gov.in/Ebook/National%20Health%20Profile-2018%20(e-Book)/files/assets/basic-html/page-182.html. The absolute count (often quoted as about 50 lakh) is **not verified** in this sweep.
- **WHO estimate cited by NPPCD:** about 63 million Indians (6.3%) have significant hearing impairment. ISLRTC says there are **fewer than 500 certified ISL interpreters**. Source: Ludic Design blog, dated "Aug 26" with no year (secondary). https://ludicdesign.squarespace.com/lda-blog/lack-of-interpreters-in-india-the-chicken-and-egg-problem

### Existing solutions
| Solution | Status | Languages | Notes |
|---|---|---|---|
| Google Live Transcribe | Live, free on Android; sound alerts (name called, doorbell, siren) | "Over 70 languages and dialects"; Hindi tested as near-accurate in 2019 | YourStory, Sep 2019. https://yourstory.com/2019/09/app-review-google-live-transcribe-transcription ; https://www.android.com/intl/en_in/accessibility/live-transcribe |
| Soniox App | Live on iOS, Android and desktop; free tier | Hindi plus 60+ languages; dedicated Deaf/HoH pages for Marathi, Kannada, Telugu, Malayalam, Punjabi, Gujarati, Urdu | Speaker labels, summaries, code-mixing support. https://soniox.com/soniox-app/for/deaf-and-hard-of-hearing-doctor-appointment-captions-in-hindi |
| Glovatrix FifthSense | Hardware glove, 8th iteration, B2B first | Not specified | Sign-to-speech plus speech-to-text. YourStory, Aug 2025. https://yourstory.com/socialstory/2025/08/startups-transforming-lives-assistive-technology |
| Gemini Live, Google Translate live modes | Live in Indian languages | 9+ Indian languages (Google for India 2024) | General purpose, not Deaf-specific |

### Gaps
- Speech-to-text captions in major Indian languages are **already commoditised and free**.
- The real gaps are **speech to ISL** (sign avatars are immature and ISL grammar differs from spoken language), dialects and low-resource languages, noisy counters, and the hearing clerk's willingness to speak into a device.

### Does it count as "voice-first"?
**Weakly.** The person speaking is the hearing clerk or doctor, not the user who has the problem. The brief asks for a main task people currently do by typing or tapping and could do by speaking; here the Deaf user's task is reading, and their reply would be typed or signed. Judges would likely see it as accessibility speech-to-text, not voice-first for the target user.

### Competitive class: **D for captions** (Live Transcribe, Soniox); **B/C for ISL**
ISL is research-grade and out of scope in 2.5 days.

### Hackathon demo feasibility
Captioning is trivially easy, which is exactly why it doesn't differentiate. ISL generation can't be done credibly in 2.5 days.

### Safety and ethics
Medium. Mistranscription in medical settings is risky. Building "for" Deaf users without Deaf co-designers goes against disability-community norms.

### Can it be validated on campus this weekend?
Unlikely with genuine Deaf users unless the team already has contacts (Assumption: few Deaf students on a typical campus). Hard-of-hearing elderly relatives are a possible proxy.

### Score (standalone)
| Criterion | Score | Reason |
|---|---|---|
| Severity | 10/15 | Large population (19% of disabled people; WHO 6.3%); daily friction; fewer than 500 interpreters |
| Unmet need & gap | 6/15 | Captioning is solved by free tools; the ISL gap is real but out of reach |
| Importance of voice | 6/15 | Voice is the clerk's input, not the user's task, so the hackathon fit is weak |
| Innovation & differentiation | 4/15 | A commodity captioning layer |
| Technical feasibility | 8/10 | Easy with existing speech-to-text |
| Hackathon MVP feasibility | 8/10 | Easy |
| Impact & measurability | 4/10 | Hard to reach real Deaf users this weekend |
| Round-3 potential | 4/10 | Competes with Google and Soniox |
| **Total** | **50/100** | |

**Verdict: (c) REJECT.** It is weakly voice-first, competition is strong (class D) for captions, and the only differentiated path (ISL) isn't feasible.

---

## Summary table

| Area | Score | Class | Verdict |
|---|---|---|---|
| Migrant wage theft | 69 | B/C | (b) Strong branch, fits status, office, exact ask; MGNREGA wage delay is the natural bridge |
| Elderly isolation and emergency | 58 | C/D | (c) Reject; harvest the Elderline "pension is top need" stat for the Haq Saathi deck |
| Women's safety reporting | 54 | C | (c) Reject: safety risk, voice can be unsafe, no ethical validation |
| Deaf/HoH captioning | 50 | D (captions) | (c) Reject: not truly voice-first, commoditised |

None of the four beats Haq Saathi 2.0 (83 in our scoring, 73 from the reviewer).

## Items to carry into the Haq Saathi deck
1. Elderline 14567 early data: pension was the top serviceable category (22,430 of 79,051, about 28%). Source: PTI via Telangana Today, 8 May 2022. Elderline has since received more than 29 lakh calls (PIB, 23 Sep 2026).
2. UNFPA 2023: more than 40% of the elderly are in the poorest quintile and 18.7% have no income, so pension depends heavily on DBT.
3. ILL Kerala: "lack of evidence" is the main barrier to wage recovery. This supports Haq Saathi's "exact documents" step as a general design principle.
4. Hyderabad AI Copwriter (May 2026) shows police voice-to-complaint tooling exists. If judges ask about prior art, place Haq Saathi as citizen-side, pre-office preparation rather than office-side intake.
