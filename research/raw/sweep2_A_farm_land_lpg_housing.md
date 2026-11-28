# Sweep 2A: PMFBY crop insurance, land records, LPG subsidy, PMAY housing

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
