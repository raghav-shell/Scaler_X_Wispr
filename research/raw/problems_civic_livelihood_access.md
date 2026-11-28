# Problem discovery: Civic services, Livelihoods, Everyday access (themes 1, 4, 5)

Prepared for: Scaler x Wispr Flow "India Runs on Voice / Build for Bharat", Round 2 (deadline 30 Nov 2026)
Researcher: product-discovery agent. All sources accessed 28 Nov 2026 unless noted.
Method: WebSearch + WebFetch only. Where a page's body could not be read (paywall, or only the metadata loaded), I say so. Numbers appear only when a source gives them. My own judgement is marked **Assumption:** or **Judgement:**.

Legend for competitive class: **A** no credible solution / **B** partial / **C** exists but has major usability, language or access limits / **D** strong existing solution.

---

## 0. Context facts that cut across problems (verified)

- **Digital skills gap (MoSPI CMS:Telecom 2025, NSS 80th round, Jan–Mar 2025, 142,065 individuals):** 49% of people aged 15+ can do an online banking transaction (rural 40%, rural women 30%). More than 80% of those who can use only UPI. Only **18% know how to report cyber fraud on the official portal** (rural women 8.3%). Source: Factly summary, https://factly.in/data-49-of-those-surveyed-for-nsos-cmst-survey-said-they-can-perform-online-banking-transactions-80-of-them-only-through-upi (2025, exact date not shown).
- **Low literacy:** about 18 crore low-literate Indians. Users said text apps were hard to use even in Hindi, and Ujjivan found its customers preferred voice notes, video and images to typed text. ThePrint ground report, 1 May 2025, https://theprint.in/ground-reports/voice-based-banking-for-low-literate-indians/2610584
- **The Supreme Court held that digital access is part of Article 21** (Amar Jain v. UoI with Pragya Prasun v. UoI, 30 Apr 2025). It issued 20 directions to make eKYC accessible to visually impaired people and acid-attack survivors. The Court named rural people, senior citizens and linguistic minorities as groups the digital divide excludes. https://www.livelaw.in/supreme-court/right-to-digital-access-part-of-article-21-supreme-court-directs-to-make-ekyc-process-accessible-to-persons-with-disabilities-290778 (30 Apr 2025). This is useful for a deck's "why now / policy tailwind" slide.
- **MGNREGA no longer exists under that name.** The VB-G RAM G Act replaced it from **1 Jul 2026**: 125 days guaranteed, a 60:40 Centre:State split for most states, existing job cards need renewal plus e-KYC. TNM explainer, 2 Jul 2026, https://www.thenewsminute.com/news/explainer-what-changes-as-vb-g-ram-g-replaces-mgnrega. **The team should not pitch "MGNREGA" as if it were the current scheme.** Old MGNREGA evidence still shows how DBT failures behave.

---

## PART A: Assessment of the Round-1 idea "Haq Saathi"

### A1. How big is DBT / payment failure? (verified evidence)

| Evidence | Number | Source (date) |
|---|---|---|
| PM-KISAN farmers whose Aadhaar is still not seeded to their bank account | **30,18,361** as of 6 Feb 2026. UP alone 10,44,200, then Gujarat, Rajasthan, MP, Maharashtra | Lok Sabha written reply (MoS Ramnath Thakur), reported by Global Agriculture, 12 Feb 2026, https://www.global-agriculture.com/india-region/pm-kisan-over-30-lakh-farmers-pending-aadhaar-bank-seeding-across-india/ |
| PM-KISAN beneficiaries without completed eKYC (payments withheld) | **>48 lakh of 10.64 crore** registered (about 5%) as of 11 Jul 2025, from RTI data. 1.12 crore are marked "ineligible". In a field sample of 300 Adivasi farmers in Andhra Pradesh who were marked ineligible, about 40% were actually eligible | The Wire, by LibTech India authors B.D.S. Kishore and Chakradhar Buddha, 7 Jan 2026, https://m.thewire.in/article/government/ekyc-failures-leave-millions-of-farmers-cut-off-from-pm-kisan-payments |
| Collapse in PM-KISAN beneficiaries in Assam | 11.55 lakh (1st instalment) down to 4.89 lakh (12th). The ministry says names deleted for mismatches "may be restored" | India Today NE, 9 Dec 2025, https://www.indiatodayne.in/assam/story/assam-pm-kisan-beneficiaries-plunge-from-1155-lakh-to-489-lakh-congress-mp-raises-alarm-in-parliament-1314961-2025-12-09 |
| Government's own conditions for PM-KISAN payment | Land seeding, Aadhaar-based payment and eKYC are mandatory, and benefits stop until they are completed. Payment is released only where Aadhaar demo-authentication succeeds | Lok Sabha AU2707, 5 Aug 2025, https://eparlib.sansad.in/bitstream/123456789/2994453/1/AU2707_9wqkqP.pdf |
| NSAP pensions disrupted in Odisha | About 2 million NSAP pensioners. Payments were disrupted Apr–Jun 2026 (state blamed SNA-SPARSH/IFMS integration). About 335,000 beneficiaries still need to seed Aadhaar to a bank account. A 67-year-old pensioner gave up after three months of visits and died | 101Reporters, 9 Sep 2026, https://101reporters.com/article/civic/Odishas_pension_disruption_leaves_elderly_beneficiaries_in_limbo |
| Kerala central-share pensions after the move to PFMS | 62,000 still waiting. 1.94 lakh did not receive a transfer (state blamed PFMS; allegations, not findings) | Kerala Kaumudi, 5 Apr 2024, https://keralakaumudi.com/en/kerala/general/pension-crisis-62000-people-denied-social-security-pension-due-to-central-government-failures-1281226 |
| NSAP pension last mile (MicroSave) | Data errors halted or reduced pensions for about 8% of beneficiaries on Rajasthan's portal. Dormant accounts and Aadhaar-bank linking errors also blocked pensions. Beneficiaries often don't know whether the bank or the department is responsible | MicroSave India Focus Note #154, Apr 2021, https://www.microsave.net/wp-content/uploads/2021/04/210408_NSAP_IFN_part_I_v2.pdf |
| MGNREGA rejected wage payments (historical) | About Rs 4,800 crore rejected over 5 years, Rs 1,274 crore still pending (official figures to Jul 2020). About 1 in 20 wage transactions was rejected | LibTech survey of 1,947 workers, reported by Business Standard, 18 Nov 2020, https://www.business-standard.com/article/economy-policy/45-mgnrega-workers-make-multiple-bank-visits-to-withdraw-wages-survey-120111801235_1.html and NewsClick https://www.newsclick.in/node/31445 |
| MGNREGA workers ineligible for Aadhaar-based payment (ABPS) | 27.4% of all workers. 8.2 crore deleted Oct 2023–Oct 2024, of which about 15% were wrongful in LibTech's AP study | Down To Earth on LibTech report, 25 Oct 2024, https://www.downtoearth.org.in/governance/mgnregs-millions-affected-as-aadhar-linking-woes-result-in-rural-workers-account-deletion-payment-delays |
| Information gap (the core Haq Saathi insight) | 36% had to visit the bank just to learn whether wages were credited. About a quarter were misinformed and made extra trips. Nearly 75% lacked reliable credit information | LibTech 2020 survey (BS, 18 Nov 2020, link above) |
| DBT accounts frozen for KYC | RBI found some DBT, EBT and scholarship accounts frozen over pending periodic KYC. Causes included name mismatches. It told banks to "urgently reduce" frozen accounts and take an "empathetic view" | Moneylife, 6 Dec 2024, https://www.moneylife.in/article/rbi-asks-banks-to-enable-seamless-kyc-updation-urgently-bring-down-number-of-inoperative-or-frozen-accounts/75768.html ; RBI circular 2 Dec 2024 https://website.rbi.org.in/documents/87730/39710850/SupervisorycircularonInoperativeAccounts_02Dec2024final.pdf |
| Wrong-account mapping (NPCI mapper) | Bankers often could not tell seeding from NPCI mapping (19 of 27). Customers "have no way" to see which account is mapped. Fieldwork in Ranchi, 2018–19 | Ideas for India, 23 Aug 2019, https://www.ideasforindia.in/topics/governance/consent-to-nothing-aadhaar-based-payment-systems-in-welfare.html |
| AePS first-transaction failures | 32%–49% by state (Dec 2014–Jun 2017). The top reason was "Aadhaar and mobile not seeded to bank account" | ISB, Bhardwaj and Chhatre, 2019, https://www.isb.edu/faculty-and-research/research-directory/analysis-of-failures-in-aadhaar-enabled-payment-system |

**Severity verdict:** high and recurring. PM-KISAN pays three times a year, so every instalment re-triggers "why didn't my Rs 2,000 come?". Pensions are monthly. Millions of people are affected at any time, and the people affected (elderly, Adivasi, manual workers) are the least able to use portals.

### A2. The failure reasons are a finite, mappable set (verified)
The PFMS "Validation / Payment Rejection Remedies" document (CGA, undated) maps each reason to who must act. https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf
- Invalid IFSC, IFSC/bank name mismatch, **bank merged**, account closed or blocked → give the department a valid account.
- **Aadhaar de-seeded / UID disabled for DBT / not seeded in NPCI** → bank branch re-seeds and updates the NPCI mapper.
- Validation pending more than 6 months / invalid account → bank branch KYC update.
- UID cancelled → department gets valid Aadhaar.
- Account holder expired → bank marks the mapper inactive.
- Not covered by this doc: dormant accounts and name mismatches. RBI's Dec 2024 circular covers those.

This supports Haq Saathi's core mechanic: a **reason → responsible office → exact ask** lookup table. **Judgement:** the rule engine is small (about 15–25 reasons) and can be built reliably in 2.5 days without an LLM deciding the reason.

### A3. How people resolve it today (verified, plus labelled assumptions)
- Repeated visits to the bank branch, CSC/BC point, block office and gram panchayat. Officials often say "technical problem" with no timeline (101Reporters, Sep 2026). Branches can be up to 30 km away (Ideas for India 2019).
- **CSCs:** over 5 lakh are onboarded for PM-KISAN registration and eKYC (PIB backgrounder, 19 Nov 2025, https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251119698901.pdf). For e-Shram, more than 80% of registrations were assisted, at Rs 20–30 in fees plus lost wages (The India Forum, 29 Jul 2026, see P8). **Assumption:** similar small fees apply at CSCs for PM-KISAN status/eKYC help. I found no source giving a PM-KISAN-specific fee.
- **Helplines:** PM-KISAN 155261, 1800-115-526 (toll-free), 011-24300606, email pmkisan-ict@gov.in (Housing.com, undated, about early 2025, https://housing.com/news/what-is-pm-kisan-helpline-number).
- **Grievance:** PM-KISAN portal plus CPGRAMS, to be resolved "within two weeks". District and state Grievance Redressal Committees exist (PIB backgrounder, 19 Nov 2025).
- **NGOs and activists:** Right to Food Campaign, MKSS and LibTech intervene in individual cases (DTE 28 Nov 2024, 101Reporters Sep 2026).
- **Self-serve checks:**
  - PM-KISAN "Know Your Status"
  - Seeding status on myAadhaar or NPCI BASE (https://base.npci.org.in/catalog/seedingRequestDetails). UIDAI says it is "not responsible for its correctness" because the data comes from NPCI (UIDAI FAQ, https://www.uidai.gov.in/en/308-faqs/direct-benefit-transfer-dbt/12663-how-do-i-receive-benefits-under-the-govt-schemes-in-my-bank-account.html)
  - PFMS "Know Your Payments" / DBT status tracker

### A4. Competitor scan for Haq Saathi

| Tool | What it does | Voice? Languages | Covers "why stuck + what to tell the bank"? |
|---|---|---|---|
| **Kisan e-Mitra** (MoA&FW, built with EkStep/Bhashini, Wadhwani AI) | LLM chatbot on the PM-KISAN website and app. Handles payments, registration, eligibility, application status, eKYC (49 query categories). Uses beneficiary-specific data | **Yes, voice input, auto-detects 11 languages** (Hi, En, Ta, Bn, Or, Ml, Gu, Pa, Te, Mr, Kn), replies in text and audio | **Partly.** It answers "why hasn't my instalment come" with per-beneficiary data. **None of the sources I read say it explains the specific bank-side fix** (NPCI re-mapping, dormant account, IFSC after a merger) or produces anything you can hand to a bank. Scale: 95 lakh+ queries from 53 lakh farmers by 15 Jul 2025 (PIB 19 Nov 2025); about 20,000 queries/day (PIB 22 Jul 2025, https://pib.gov.in/PressReleasePage.aspx?PRID=2146922); 2.69M queries in 186 days in 2024 (Wadhwani AI, 6 Nov 2025, https://www.wadhwaniai.org/empowering-millions-of-indian-farmers-with-instant-ai-chatbot-support/). **PM-KISAN only**, and no pensions. Available on the PM-KISAN web/app; none of the sources mention WhatsApp or phone-call access |
| PM-KISAN portal "Know Your Status" and app | Shows instalment and FTO status plus Aadhaar/land/eKYC flags | No voice. App: 3.8★, 1Cr+ downloads. Recent reviews (Jun–Nov 2026) report face-eKYC failing with "No record found" and wrong-OTP errors (Google Play, accessed 28 Nov 2026) | Shows flags, not remedies |
| myAadhaar / NPCI BASE seeding check | Shows which bank (if any) is mapped for DBT | No voice; English-first web | Diagnoses one cause only |
| PFMS Know Your Payments / DBT tracker | Payment status by account or Aadhaar | No voice | Shows status; remedy document is internal-facing |
| UMANG | Aggregator for 1,000+ services; app, web, SMS, IVR | Play page lists no in-app voice feature; 4.5★, 10Cr+ downloads. Reviews (Jul–Aug 2026) cite login, "permission" and maintenance errors | No |
| **Haqdarshak** | Assisted model with 52,000 agents. AI scheme search by voice or text in "Indian languages". 7.6M families, 21 states, $2.2B in benefits (NITI Frontier Tech page, modified 20 Aug 2026, https://frontiertech.niti.gov.in/story/voice-powered-ai-search-engine-helps-families-access-welfare-schemes-instantly/) | Yes (languages not named) | Focuses on **discovery and application**. The page does not say it handles stuck payments |
| **Jugalbandi** (Microsoft/AI4Bharat/OpenNyAI) | WhatsApp bot for scheme information. Voice in, voice out. 10 languages, 171 schemes (Microsoft, 23 May 2023, https://news.microsoft.com/source/asia/?p=733) | Yes | Scheme information, not individual payment diagnosis |
| **Gram Vaani Mobile Vaani** | Missed-call IVR. Volunteers resolve entitlement grievances with local administrations. 12 languages; Hindi-only automatic transcription at about 70% accuracy (GSMA case study, 2024). More than 800 relief issues resolved during the 2020 lockdown (self-reported, MIT Solve 2020) | Yes, IVR on feature phones | **Closest analogue** (voice plus human resolution), but uses human volunteers, not automated diagnosis |
| CSC / Bank Mitra / BC agents | Human intermediaries | n/a | Can fix things, but they are the bottleneck (fees, travel, inconsistent knowledge) |
| "Jan Sahayak" | I found only hobby and hackathon projects (e.g., a dev.to "JanSahayak AI" post) and an AIKosh *proposed* use case for rural voice agents (no deployment stated). **No deployed product by that name could be verified** | — | — |

### A5. Candid verdict on Haq Saathi
1. **For PM-KISAN alone, Kisan e-Mitra is a real, government-run, voice-enabled, 11-language competitor with per-farmer data.** Judges who know it will ask "how is this different?". **Classification for PM-KISAN status queries: C/D.** Haq Saathi cannot beat the government's own data access.
2. **The gaps that remain open** (B or A, based on what I could find):
   - (a) **NSAP / state social pensions.** I found no voice assistant that explains stuck pensions.
   - (b) **Bank-side remediation.** Turning a status flag into the exact ask for the bank counter (re-seed/NPCI mapper consent form, re-KYC of a dormant or frozen account, new IFSC after a merger, name correction), plus a **printed or shareable bilingual Action Slip** the elderly person can hand over. None of the tools above produce a counter-ready artefact.
   - (c) **Assisted mode.** A grandchild, ward member or BC agent speaks on behalf of an elderly person.
   - (d) **Feature-phone or phone-call access.** Kisan e-Mitra is web/app.
3. **Data-access risk.** Haq Saathi has no API into PFMS, PM-KISAN or NSAP-PPS. The prototype must run on **what the user reads out or shows from the portal or passbook** (e.g., "eKYC: No", "Aadhaar bank seeding: Inactive"), or on a screenshot or SMS. **Say this honestly in the deck.** List "official API or MoU with state DBT cell" as a dependency.
4. **Recommendation (Judgement):** keep the idea, but **re-position**: "Haq Saathi: turns a stuck pension/PM-KISAN payment into a one-page bank/CSC Action Slip, by voice, for elderly and low-literate users and the helpers who assist them." Lead the demo with an **old-age pension** case (no e-Mitra equivalent). Add PM-KISAN as a second case and show that you *complement* e-Mitra (e-Mitra tells you the status; Haq Saathi tells the bank what to do). **Test Kisan e-Mitra yourselves before Sunday.** Ask it by voice in Hindi why an instalment didn't arrive and screenshot what it says, so your competitor slide is first-hand evidence rather than an assumption.
5. **Voice essentialness: high.** The users are elderly, have weak fingerprints, may be low-literate, and are often accompanied by someone. They can describe their situation ("pension stopped since March, bank says Aadhaar") far more easily than they can navigate four portals. The output (slip) is deliberately *not* voice, because the bank clerk needs paper. That honest split will read well to judges.

---

## PART B: Problem catalogue (18 problems)

### Theme 1: Public infrastructure & civic services

#### P1. Stuck or rejected DBT payments (PM-KISAN, old-age/widow/disability pensions)
- **Who:** small farmers (about 10 crore PM-KISAN beneficiaries) and NSAP pensioners, especially elderly people and Adivasi and manual workers.
- **Evidence:** see Part A1. Strong, multi-source, recent (2025–26).
- **Current workaround:** bank/CSC/block visits, helplines, NGOs (A3).
- **Existing solutions:** Kisan e-Mitra, portals, Haqdarshak, Mobile Vaani (A4).
- **Why they fail:** status without remedy. The fixes are split across bank, UIDAI/NPCI and department, and "beneficiaries often don't know" which one is responsible (MicroSave 2021). The portals are text- and English-heavy, and the users have low digital skills (CMS:T 2025).
- **Voice essential?** Yes for intake and explanation (elderly, low literacy). A printed slip is the right output.
- **Class:** PM-KISAN status **C**. Pension diagnosis plus bank action slip **B/A**.
- **Demo feasibility:** high. Voice intake (Sarvam/Bhashini/Whisper STT) → LLM extracts scheme, symptom and portal flags → deterministic rule table (PFMS remedies) → bilingual PDF slip plus TTS explanation. One flow in 2.5 days is realistic.
- **Validation this weekend:**
  - (1) Interview 5–8 pension/PM-KISAN households via campus staff (security, housekeeping, canteen), whose parents are often in villages.
  - (2) Ask a nearby bank branch or BC agent whether the slip's wording matches what they need.
  - (3) Test Kisan e-Mitra side by side.
  - Metric: time to a correct "what to do next" answer, with and without the tool.

#### P2. eKYC and biometric failures lock out elderly and manual workers (PM-KISAN eKYC, ration e-KYC, face-auth)
- **Who:** elderly people with worn fingerprints, manual labourers, people without an Aadhaar-linked mobile.
- **Evidence:**
  - PM-KISAN: more than 48 lakh without eKYC. Causes include no Aadhaar-linked mobile, costly CSC trips, worn fingerprints, and a face app that crashes or reverts to "eKYC not done" (The Wire, 7 Jan 2026).
  - Ration e-KYC: elderly people lost rations because fingerprints were not read. Most fair-price shops lack iris scanners. Bypass needs a dealer form plus SDM approval and is capped at **two bypasses per day** (Down To Earth, 28 Nov 2024, https://www.downtoearth.org.in/food/weathered-hands-worn-rights-biometric-failures-block-access-to-rations-for-seniors-labourers-under-e-kyc).
  - AadhaarFaceRD app: 4.0★. A review (27 Oct 2026) reports frequent first-attempt failures (Google Play).
- **Current workaround:** repeated CSC trips; activist escalation (MKSS); home delivery in rare cases.
- **Existing solutions:** OTP / biometric / face options (PIB 19 Nov 2025). Up to 100 neighbours can be helped per farmer, and officials can do eKYC for up to 500 farmers. No navigator tells a person *which fallback applies to them and what to demand*.
- **Why existing solutions fail:** the fallbacks exist on paper, but dealers and operators are unaware of them (DTE 2024).
- **Voice essential?** Moderate-high for explaining options and drafting a request. **Critical caveat:** voice cannot fix a fingerprint. The real fix is physical (iris device, bypass approval). The value is in knowing your rights plus a written request.
- **Class:** **B** (fallbacks exist but nobody navigates them).
- **Demo feasibility:** medium-high (rule-based "your options" plus a letter to the DSO/SDM).
- **Validation:** visit a ration shop or CSC and ask the operator what share of elderly customers fail biometrics. Interview 3 elderly people.

#### P3. Rural job-guarantee workers can't tell whether wages were credited (MGNREGA → VB-G RAM G)
- **Who:** rural casual workers (MGNREGA had crores of workers; VB-G RAM G from 1 Jul 2026).
- **Evidence:** LibTech 2020: 36% visited the bank just to learn about credit, about 25% were misinformed, about 75% lacked reliable information. Rs 4,800 cr was rejected over five years. Charity Troyer Moore (Ideas for India, about Jan 2022) found admin data showed 99% on-time while sarpanch surveys disagreed (https://www.ideasforindia.in/topics/governance/improving-public-service-delivery-by-fixing-payment-systems.html). NMMS app attendance problems (multiple Wire/DTE reports 2023–25; I could not read the article bodies).
- **Current workaround:** bank visits, mates/rozgar sevaks, NGOs (LibTech, MKSS).
- **Existing solutions:** NREGA MIS public reports (text, English), Mobile Vaani IVR.
- **Why existing solutions fail:** MIS is navigable only by experts. The new Act's systems are being rebuilt (**Assumption:** MIS links and field names will change in 2026–27).
- **Voice essential?** Yes (low-literacy workers). But data access is the blocker.
- **Class:** **B/C**.
- **Demo feasibility:** medium. A scripted demo is possible, but a live data pull is risky during the scheme transition.
- **Validation:** hard to do from campus this weekend. Could phone 2–3 rural contacts.

#### P4. Ration (PDS) entitlement and portability for migrants (ONORC)
- **Who:** inter-state migrants and their families. 806 million people are covered under NFSA (DTE 28 Nov 2024).
- **Evidence:** e-KYC drive deletions and biometric failures (DTE 2024). The ONORC "eight hurdles" article (The Wire, 2 May 2022) is relevant, but only its metadata loaded. Mera Ration app exists. Not deeply verified.
- **Current workaround:** dealer discretion, home-state visits.
- **Existing solutions:** Mera Ration app, state PDS portals, 1967/state helplines. **Assumption:** none offers a voice "what am I entitled to here and why was I refused" flow. Not verified.
- **Voice essential?** Moderate (migrants face language mismatch with the host state; low literacy).
- **Class:** **C** (evidence thin).
- **Demo feasibility:** medium.
- **Validation:** construction-site or delivery workers near campus.

#### P5. Filing a public grievance (CPGRAMS / state portals) is form-heavy; voice-to-petition
- **Who:** any citizen, but especially low-literacy and rural people, who currently pay a typist, CSC or "application writer". **Assumption:** the paid application-writer practice is common; I have no source for it.
- **Evidence:** CPGRAMS disposes about 1.44 lakh grievances a month (Oct 2025), averages 15 days, has 66,279 pending in the Central Secretariat, and reports 70% satisfaction from its feedback call centre (Policy Edge, 10 Nov 2025, https://www.policyedge.in/p/cpgrams-report-october-2025-central). So about 30% of feedback respondents were not satisfied. Note: the system is high-volume and works for people who can file.
- **Existing solutions:** CPGRAMS web/app, state portals (e.g., state CM helplines), UMANG. **Assumption:** some state helplines accept phone complaints through humans.
- **Why existing solutions fail:** they need the right department, category and a well-written description. The failure here is mostly a writing and categorisation problem, which voice plus an LLM handles well.
- **Voice essential?** Yes for drafting. Speaking a story in dialect is much easier than writing a formal petition. A human helpline already does this where one exists.
- **Class:** **C**.
- **Demo feasibility:** high (voice → structured complaint with department, category, facts and prayer → copy-paste text for CPGRAMS plus a PDF). **Risk:** judges may see it as generic. Best as a *module* inside P1 (escalation when the bank doesn't fix it).
- **Validation:** ask 5 people to describe a real past grievance by voice, then measure whether the output is fileable.

#### P6. Pension life-certificate (Jeevan Pramaan / DLC) rejection and annual renewal
- **Who:** pensioners. DLC Campaign 4.0 (Nov 2025) issued about 55 lakh DLCs in its first four days, 52.73 lakh of them via face authentication (Indian Masterminds, 5 Nov 2025, https://indianmasterminds.com/news/india-dlc-campaign-4-0-over-52-lakh-life-certificates-face-auth-157412/).
- **Evidence of pain:** DLCs get rejected because of PPO/bank/treasury mismatch, name or DOB mismatch with Aadhaar, faint fingerprints, or network failure. A rejection "can stall your pension" (Business Standard, 17 Nov 2025, https://www.business-standard.com/amp/finance/personal-finance/digital-life-certificate-rejected-here-s-why-it-happens-and-how-to-fix-it-125111700423_1.html). One Rajasthan elderly woman's pension stopped after she missed yearly biometric verification (DTE, Nov 2024).
- **Existing solutions:** Jeevan Pramaan portal/app, face-auth app, doorstep banking, IPPB, DoPPW campaigns. Quite strong for central/EPS pensioners (**D-** for them). Weaker for state social pensions, which use **different** state verification. **Assumption:** this is from general knowledge; I did not verify each state.
- **Voice essential?** Moderate. It fits as a reason inside P1 ("life certificate missing").
- **Class:** **C/D**. Fold into P1.
- **Demo feasibility:** high as a P1 branch.

#### P7. Legal aid / police-complaint drafting for low-literacy people
- **Evidence (weak):** NALSA's then chair Justice U.U. Lalit said legal aid is sought in only about 1 of 100 criminal cases (Deccan Herald, date not shown, https://www.deccanherald.com/state/free-legal-aid-availed-in-only-1-out-of-100-cases-sc-judge-1043881.html).
- **Existing solutions:** Tele-Law (CSC-based video legal advice), NALSA 15100. **Assumption:** these already use human voice and video, so I did not verify their volumes.
- **Voice essential?** Human lawyers by phone already exist. An AI adds risk (legal liability).
- **Class:** **C**.
- **Demo feasibility:** medium, but high reputational risk.
- **Judgement:** deprioritise.

### Theme 4: Livelihoods & small business

#### P8. "Registered but not reached": informal workers on e-Shram can't navigate the linked schemes
- **Who:** more than 31 crore e-Shram registrants. Over 94% earn under Rs 10,000/month.
- **Evidence:**
  - e-Shram links 20 schemes across 11 ministries, each with its own eligibility, process and portal, with no shared case file.
  - Over 80% of registrations were assisted, mostly at CSCs (Rs 20–30 fee plus lost wages); only 19% self-registered.
  - PM-SYM had only 51 lakh subscribers in 2024.
  - Source: The India Forum (A. Chakravorty, IIHS), 29 Jul 2026, https://www.theindiaforum.in/amp/forum/registered-not-reached-why-indias-welfare-schemes-informal-workers-fall-short
- **Existing solutions:** e-Shram portal/app, myScheme, Haqdarshak (voice/text scheme search with agents), Jugalbandi (WhatsApp, voice).
- **Why existing solutions fail:** fragmentation and assisted dependence. **Discovery is well served** (Haqdarshak, Jugalbandi, myScheme). The gap is *application and status follow-through*.
- **Voice essential?** Yes (low literacy, data costs, language barriers cited by the author).
- **Class:** discovery **D**, follow-through **B/C**.
- **Demo feasibility:** high for a discovery/eligibility bot, but that is crowded. Medium for follow-through.
- **Validation:** construction workers, domestic workers, delivery riders near campus.

#### P9. Kirana / micro-shop owners recording udhaar (credit) and sales with their hands busy
- **Who:** about 1+ crore kirana stores. **Assumption:** this count is commonly cited but I did not source it here. A Lokmat headline (not opened) mentions 15 mn kiranas adopting eB2B.
- **Evidence:** Flourish/60 Decibels (200 owners, 15 states, Oct 2022): owners want digital tools but say they lack time to learn them and want help (https://flourishventures.com/research/digitizing-the-corner-shop/india-spotlight/). **No sourced number on paper-ledger share found.**
- **Existing solutions:**
  - Khatabook (search result says it launched bot-call udhaar reminders, about Nov 2021; not verified in detail)
  - OkCredit (headline claims 5.5M+ MSME users)
  - Vyapar
  - **Pilloo AI**: voice-based billing/accounting in 5 Indian languages, launched in Andhra Pradesh, 5 Feb 2026 (NewsBytes, https://www.newsbytesapp.com/news/science/andhra-pradesh-launches-pilloo-ai-indias-1st-voice-based-billing-app/tldr)
  - Dukaan AI (dev.to review, unverified)
- **Why existing solutions fail:** the main apps are tap/type-first. **Assumption:** they may have added voice since; I could not confirm.
- **Voice essential?** **Genuinely yes.** Hands are busy weighing and packing, and "Ramesh ke 240 likh do" is faster than typing. This is the clearest "voice beats typing" case in my scope, and it fits Wispr's dictation DNA.
- **Class:** **C** (tools exist; voice-first ones are just emerging).
- **Demo feasibility:** very high (voice → ledger entry → WhatsApp reminder).
- **Validation:** easiest of all. Walk into 5 kiranas near campus Saturday morning and time voice vs. notebook vs. Khatabook.
- **Weakness:** severity is lower than benefit denial (convenience, not exclusion), and the space has funded incumbents.

#### P10. Street vendors (PM SVANidhi): loans, repayment tracking, digital records
- **Evidence:** over 75.5 lakh beneficiaries, over 1.12 crore loans, over Rs 17,800 cr, 841 crore digital transactions (PIB, 30 May 2026, https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/may/doc2026530879401.pdf). These are government success metrics. I found **no independent evidence of failure rates** in this session.
- **Class:** **B/C**, but evidence of unmet need is thin.
- **Voice essential?** Moderate (same logic as kirana bookkeeping).
- **Judgement:** merge with P9 if pursued.

#### P11. Small sellers and artisans struggling to list on ONDC / e-commerce (catalogue creation)
- **Evidence:** ONDC launched "Sahayak", a WhatsApp bot in 5 languages for seller onboarding and queries; the article doesn't mention voice (eGov, 23 Jul 2025, https://egov.eletsonline.com/2025/07/ondc-launches-sahayak-whatsapp-bot-to-support-sellers-in-indian-languages/). ONDC's Saarthi is a "voice-first" Bhashini-powered reference *buyer* app (CXOToday headline, not opened). DigiHaat for artisans and farmers launched about Mar 2026 (IANS headline, not opened).
- **Voice essential?** Moderate-high (an artisan describing a product by voice → catalogue entry). But photos and pricing matter more.
- **Class:** **C**.
- **Demo feasibility:** high (voice + photo → ONDC-style catalogue JSON).
- **Judgement:** nice demo, but the "real and frequent problem" evidence is weak.

#### P12. Farmers' market prices and advisory
- **Existing solutions:**
  - Kisan Call Centre (1800-180-1551, since 2004, 17 locations; calls fell from 58.4 lakh in 2020-21 to 35.2 lakh in 2022-23, Outlook, 1 Aug 2023, https://www.outlookindia.com/national/govt-to-revamp-kisan-call-centers-with-advanced-communication-technologies-amid-decline-in-calls-news-307342)
  - Kisan e-Mitra (being extended to MSP, weather, fertiliser per Apolitical)
  - Digital Green Farmer.Chat (voice/text/photo; 125,000 users and 1.5M messages by Feb 2025, CGAP blog, 17 Mar 2025, https://www.cgap.org/blog/beyond-chat-ai-powered-advice-for-women-farmers)
  - Agmarknet / e-NAM
- **Class:** **D** (crowded, voice already present).
- **Judgement:** avoid.

#### P13. Construction workers' welfare-board (BOCW) registration and renewal
- **Evidence:** CAG Karnataka audit (2018–23): 42.5 lakh registered on Seva Sindhu with weak validation; ineligible people registered while eligible migrants were missed. The CAG recommends a survey to register all eligible workers, including inter-state migrants (CAG, 2025, https://cag.gov.in/uploads/download_audit_report/2025/Preface-and-Executive-summary-068a5aa5cc0eb63.76959782.pdf).
- **Voice essential?** Moderate (workers have low literacy). The bottleneck is employer certificates and validation.
- **Class:** **C**.
- **Demo feasibility:** medium.
- **Judgement:** state-specific, and a weaker hook than P1.

#### P14. Gig workers' ID deactivation with no grievance path
- **Evidence (weak):** a student study (60 workers, Hyderabad) found 45% had been blocked. Of those, 48% got no reason, and 66% said no grievance system exists (NewsMeter, 8 Dec 2025, https://newsmeter.in/data-stories/half-of-gig-workers-in-hyderabad-face-sudden-id-blocking-majority-have-no-access-to-grievance-redressal-mechanisms-study-759405). Fairwork India rates platforms annually (not opened).
- **Voice essential?** Low-moderate. The problem is power, not interface.
- **Class:** **A/B**, but voice is decorative here.
- **Judgement:** avoid.

### Theme 5: Everyday access for all

#### P15. Cyber/UPI fraud victims don't report within the "golden hour"
- **Who:** everyone, especially seniors, rural users and women.
- **Evidence (strong, recent):**
  - 2025: 28.15 lakh complaints, at least Rs 22,495 crore lost. Investment fraud is 76% of money lost; digital arrest is 9% (ThePrint, MHA data, 21 Feb 2026, https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930).
  - **Seniors filed 1,03,488 complaints and lost Rs 4,005 cr in 2025** (Rajya Sabha reply via ANI/Asianet, 5 Aug 2026, https://newsable.asianetnews.com/india/senior-citizens-women-lost-rs-7-769-crore-to-cyber-fraud-in-2025-articleshow-u9oad8w).
  - **Only 18% know how to report cyber fraud on the portal (rural women 8.3%)** (CMS:T 2025).
  - 51% of UPI-fraud-hit families filed no official complaint (LocalCircles, Mar–Jun 2025, n≈15,862 for that question, NewsMeter 29 Jun 2025, https://newsmeter.in/data-stories/51-percent-of-upi-fraud-victims-never-filed-a-complaint-localcircles-survey-750856).
  - Amit Shah (10 Feb 2026) asked states to staff 1930 so calls are answered immediately, warning that victims lose money while "phones are not picked up" (ThePrint, https://theprint.in/india/keep-enough-staff-on-cybercrime-helpline-amit-shah-tells-states-to-improve-response-time-to-1930-calls/2851357).
  - Karnataka 2024: 1,48,865 calls to 1930 but only 20,875 FIRs. Some victims wrongly assume the call is enough (Deccan Herald, https://www.deccanherald.com/india/karnataka/cybercrime-in-karnataka-over-1-lakh-calls-but-only-around-20k-firs-3397688).
  - The Citizen Financial Cyber Fraud Reporting system has saved more than Rs 7,130 cr since 2021 (ThePrint, Feb 2026). **This shows fast reporting works.**
- **Current workaround:** call 1930 (human), cybercrime.gov.in form, bank customer care, police station.
- **Existing solutions:** 1930 helpline, NCRP portal, Sanchar Saathi/Chakshu (report suspicious calls). **Assumption:** bank apps have "block UPI" options; not checked per bank.
- **Why existing solutions fail:** panic plus low awareness (18%). The portal is form-heavy and needs transaction IDs, UTRs and the fraudster's VPA. The helpline is under-staffed (Feb 2026). Victims don't know they must *also* file an FIR or written complaint.
- **Voice essential?** **Yes.** A panicked victim can say what happened in one breath. The assistant extracts the UTR, amount, time, fraudster's UPI ID/number and bank from speech or SMS, produces a ready NCRP entry plus a bank dispute/freeze request, and tells them to dial 1930 *now* with a script. It complements 1930; it does not replace it.
- **Class:** **C** (official channels exist but have major access limits).
- **Demo feasibility:** high (voice + paste SMS → structured complaint → PDF/WhatsApp share + 1930 script). No government API needed.
- **Validation:** ask 10–15 students and their parents/grandparents by phone whether anyone in the family was defrauded, and walk them through the flow. Ask a local police cyber cell or bank branch whether the output contains what they need.

#### P16. Seniors can't tell whether a call or message is a scam (pre-fraud check)
- **Evidence:** same as P15 (digital arrest 9% of losses; seniors Rs 4,005 cr).
- **Existing solutions:** Sanchar Saathi "Chakshu", Truecaller, bank SMS warnings. **Assumption:** none is voice-first in Indian languages for "describe the call and ask if it's a scam". Unverified.
- **Voice essential?** Yes (seniors, mid-call stress). But real-time call interception isn't feasible in a hackathon.
- **Class:** **B/C**.
- **Demo feasibility:** medium (post-hoc "I got this call…" checker).
- **Judgement:** strongest as a second tab of P15.

#### P17. Voice banking / UPI for low-literate and visually impaired users
- **Existing solutions:**
  - NPCI **Hello! UPI**: voice payments in regional languages via apps, phone calls and IoT, explicitly aimed at seniors, digitally illiterate and visually impaired people (NPCI page, https://npci.org.in/what-we-do/hello-upi/product-overview)
  - **UPI 123PAY** for feature phones
  - Bhashini voice UPI (Hindi, English, Telugu as of May 2025, ThePrint)
  - Hello Ujjivan (9 languages)
  - ToneTag VoiceSe
  - Bankers flagged risks in voice payments (Deccan Herald, Sep 2023, headline only)
- **Class:** **D/C**. The infrastructure exists; adoption is unclear. **I found no adoption numbers.**
- **Judgement:** avoid building payments (regulated, PIN flows). The SC's April 2025 accessibility ruling is useful context only.

#### P18. Dormant or frozen bank accounts (re-KYC) blocking DBT and pensions
- **Evidence:** RBI circular 2 Dec 2024 and Moneylife 6 Dec 2024 (above). Name mismatches and pending periodic KYC froze even DBT accounts. RBI extended KYC updation for low-risk customers to 30 Jun 2026 (Business Standard headline).
- **Existing solutions:** bank re-KYC camps, V-CIP, non-home-branch KYC.
- **Voice essential?** As part of P1 (diagnosis + slip).
- **Class:** **B**.
- **Judgement:** **fold into Haq Saathi** as a reason code.

---

## PART C: Top 6 problems from my scope, ranked by (severity × unmet need × voice-essentialness × demo-ability)

Scores are 1–5 and reflect my judgement from the evidence above. Product = rank key.

| Rank | Problem | Sev | Unmet | Voice | Demo | Product |
|---|---|---|---|---|---|---|
| 1 | **Haq Saathi, repositioned**: stuck pension / PM-KISAN payment → voice diagnosis → bilingual bank/CSC Action Slip (absorbs P1, P6, P18) | 5 | 4 (pensions / bank-side) | 5 | 4 | **400** |
| 2 | **Fraud "golden hour" responder** (P15 + P16): speak or paste what happened → NCRP-ready complaint + bank freeze letter + 1930 script | 5 | 3 | 5 | 5 | **375** |
| 3 | **eKYC/biometric fallback navigator** (P2, P4): "fingerprint fails, what are my rights?" → options + request letter to DSO/SDM/CSC | 4 | 4 | 4 | 4 | **256** |
| 4 | **Voice-to-grievance petition** (P5): dialect story → structured CPGRAMS/state complaint | 3 | 3 | 5 | 5 | **225** |
| 5 | **Kirana voice udhaar ledger** (P9 + P10) | 2 | 3 | 5 | 5 | **150** |
| 6 | **Rural wage/benefit credit checker** (P3) | 4 | 4 | 4 | 2 | **128** |

**Justification**
1. **Haq Saathi (repositioned).**
   - Strongest evidence base in my scope: 30 lakh unseeded, 48 lakh without eKYC, the Odisha pension crisis in 2026, the RBI frozen-account circular, LibTech's information-gap data.
   - Users for whom voice is essential (elderly, low literacy).
   - A finite rule table (PFMS remedies) makes it reliable.
   - The Action Slip is a concrete, testable, measurable artefact (e.g., "visits to resolution", "bank clerk understood the ask: yes/no").
   - Main risks: overlap with Kisan e-Mitra on PM-KISAN, and no live data API. Mitigate by leading with pensions and positioning as a complement.
2. **Fraud responder.**
   - Recent, national-scale numbers (Rs 22,495 cr in 2025; seniors Rs 4,005 cr; only 18% know how to report).
   - The official channel is under-staffed by the Home Minister's own admission (Feb 2026).
   - Voice fits panic perfectly, and no government API is needed, so it is the **easiest to demo convincingly** and to test with students' families this weekend.
   - Unmet need is scored 3 because 1930 and NCRP do exist. Pitch it as a 1930 companion.
   - **If the team wants to pivot away from Haq Saathi, this is the best pivot.** It also reuses the same architecture (voice intake → structured extraction → official-format document).
3. **eKYC fallback navigator.**
   - Severe (people lose food and pensions) and under-served (fallbacks are unknown even to dealers).
   - Voice explains rights well, but the final fix is physical, which lowers impact measurability.
   - Can be a Haq Saathi branch ("eKYC pending" reason).
4. **Grievance petition.**
   - Voice is clearly better than writing a petition, and the demo is easy.
   - But it is generic and severity is diffuse. Best as Haq Saathi's escalation step when the bank doesn't act.
5. **Kirana udhaar.**
   - The purest "voice beats typing" case, and trivial to validate in person.
   - But it is a convenience problem with funded incumbents and a new voice-first entrant (Pilloo AI), so it scores low on severity.
6. **Wage credit checker.**
   - Real, documented pain (LibTech).
   - But the scheme is mid-transition (MGNREGA → VB-G RAM G, Jul 2026) and data access is uncertain. It is hard to demo or test from campus this weekend.

**Recommended Round-2 scope (Judgement):** build **one flow**. "Old-age pension stopped → user (or helper) speaks in Hindi/regional language → system asks 2–3 clarifying questions (bank, since when, what the bank/portal said) → maps to reason (e.g., Aadhaar de-seeded from NPCI mapper / account frozen for KYC / life certificate not submitted) → speaks the explanation back → generates a bilingual Action Slip (Hindi + English) addressed to the bank branch, with the exact request and documents to carry."

Show the PM-KISAN variant as a 30-second second case, and mention P15 as the Round-3 extension that uses the same engine.

**Weekend validation plan (minimum viable):**
- (a) 5–8 interviews with campus support staff about family members on pensions/PM-KISAN.
- (b) A first-hand Kisan e-Mitra test (screenshots).
- (c) 1 bank branch or BC agent reviews the slip.
- (d) A timed task test: 5 users, with and without the tool, measuring correct-next-step rate and time.

Report actual numbers, however small, in the deck.

---

### Open gaps / not verified in this session
- Whether Kisan e-Mitra explains *bank-side* remedies or gives individual rejection reasons: sources say it handles payment status and "ineligibility status" but don't describe remedies. **Test it directly.**
- No adoption data found for Hello! UPI / UPI 123PAY.
- No sourced paper-ledger share for kiranas.
- No sourced CSC fee for PM-KISAN status/eKYC help.
- Article bodies not readable: The Wire's "Navigating PM-KISAN" (30 Nov 2023), ONORC hurdles (2 May 2022), and NMMS pieces. Only metadata loaded.
