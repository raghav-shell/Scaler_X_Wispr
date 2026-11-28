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

---

# Part 2 — Detailed catalogue: civic services, livelihoods, everyday access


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
| NSAP pensions disrupted in Odisha | About 20 lakh NSAP beneficiaries state-wide (the article does **not** say all went unpaid). Payments were disrupted Apr–Jun 2026 (state blamed SNA-SPARSH/IFMS integration). About 335,000 beneficiaries still need to seed Aadhaar to a bank account. A 67-year-old pensioner gave up after three months of visits and died | 101Reporters, 9 Sep 2026, https://101reporters.com/article/civic/Odishas_pension_disruption_leaves_elderly_beneficiaries_in_limbo |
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
| **Kisan e-Mitra** (MoA&FW, built with EkStep/Bhashini, Wadhwani AI) | LLM chatbot on the PM-KISAN website and app. Handles payments, registration, eligibility, application status, eKYC (49 query categories). Uses beneficiary-specific data | **Yes, voice input, auto-detects 11 languages** (Hi, En, Ta, Bn, Or, Ml, Gu, Pa, Te, Mr, Kn), replies in text; **spoken replies are claimed in some coverage but NOT verified** (see file 04; test hands-on) | **Partly.** It answers "why hasn't my instalment come" with per-beneficiary data. **None of the sources I read say it explains the specific bank-side fix** (NPCI re-mapping, dormant account, IFSC after a merger) or produces anything you can hand to a bank. Scale: 95 lakh+ queries from 53 lakh farmers by 15 Jul 2025 (PIB 19 Nov 2025); about 20,000 queries/day (PIB 22 Jul 2025, https://pib.gov.in/PressReleasePage.aspx?PRID=2146922); 2.69M queries in 186 days in 2024 (Wadhwani AI, 6 Nov 2025, https://www.wadhwaniai.org/empowering-millions-of-indian-farmers-with-instant-ai-chatbot-support/). **PM-KISAN only**, and no pensions. Available on the PM-KISAN web/app; none of the sources mention WhatsApp or phone-call access |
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


---

# Part 3 — Detailed catalogue: healthcare and inclusive education


Scope: (2) Healthcare access, (3) Inclusive education. Prepared for the Scaler x Wispr Flow "India Runs on Voice / Build for Bharat" Round 2 (deadline 30 Nov 2026).
Access date for all sources: 28 Nov 2026. Publication dates are given where the source states them.
Method: WebSearch + WebFetch only. Numbers appear only where a source was actually read. Anything not read in full is flagged. Assumptions are labelled "Assumption:".

Caveats on sources:
- Several PubMed Central (pmc.ncbi.nlm.nih.gov) pages returned a captcha and could not be read (dyslexia prevalence, obstetric danger-sign awareness). Those topics have no numbers below.
- Startup and NGO figures (EkaCare, SpeakX, Wadhwani AI, ARMMAN) are self-reported unless stated otherwise.
- Classification key: **A** no credible solution / **B** partial / **C** exists but with major usability, language or access limits / **D** strong existing solution.

---

## Key cross-cutting sources (cited repeatedly)

| Tag | Source | Pub. date |
|---|---|---|
| [NL] | New Lines Magazine, "India's digital health push is overworking its front line women" (R. Chakraborty). https://newlinesmag.com/reportage/indias-digital-health-push-is-overworking-its-front-line-women/ | 31 Mar 2026 |
| [DC] | Deccan Chronicle, "Health staff face uphill task in handling several apps to collect data" (Andhra Pradesh). https://deccanchronicle.com/nation/in-other-news/031222/health-staff-face-uphill-task-in-handling-several-apps-to-collect-data.html | 3 Dec 2022 |
| [I4I] | Ideas for India note on ISST report (Sreerupa, Makkad, Rajeev 2024), "Is digitalisation a double-edged sword for workers in India's public healthcare system". https://www.ideasforindia.in/topics/productivity-innovation/is-digitalisation-a-double-edged-sword-for-workers-in-indias-public-healthcare-system | note undated; report 2024 |
| [ASHABot] | Ramjee et al., "ASHABot: An LLM-Powered Chatbot to Support the Informational Needs of Community Health Workers" (Microsoft Research, Khushi Baby, Cornell). https://arxiv.org/html/2409.10913v3 | v3 6 May 2025 |
| [ACS] | Jaiswal et al., "Evaluating Ambient Clinical Scribes in India: The Need for Multilingual Real-World Clinical Conversation Data" (Ashoka, IIT-M, MSR India). https://arxiv.org/pdf/2609.17355 | undated, likely Sep 2026 |
| [NHSRC] | NHSRC/MoHFW, "Utilization of Telemedicine/e-Sanjeevani in the Public Health Facilities of India". https://www.nhsrcindia.org/sites/default/files/2025-09/Telemedicine%20Final%20Report%202025.pdf | 2025 (uploaded Sep 2025) |
| [ASER] | ASER 2024 National findings (Pratham/ASER Centre). https://asercentre.org/wp-content/uploads/2022/12/ASER-2024-National-findings.pdf | released Jan 2025 (date not on the page read) |
| [DPDP] | India Briefing, "DPDP Rules 2025 Notified". https://www.india-briefing.com/news/dpdp-rules-2025-india-data-protection-law-compliance-40769.html | Rules notified 14 Nov 2025 |

**DPDP Act 2023 / Rules 2025 (applies to every problem below).** The Rules were notified 14 Nov 2025. Core obligations (consent notices, purpose limitation, children's data, retention and erasure, security) apply after 18 months, so roughly mid-May 2027. For anyone under 18, processing needs verifiable parental consent, checked against reliable ID or DigiLocker credentials. Penalties go up to INR 250 crore per breach. The article says exemptions exist for healthcare, safety and education processing but gives no scope [DPDP]. Health and child voice recordings are sensitive in practice even though the Act has no separate "sensitive" category. Hackathon practice: get explicit consent on a recording before every test, do not store raw audio (or delete it after the session), anonymise transcripts, and say this on a deck slide.

**Voice-stack dependency (all problems).** Indian-language STT/TTS is available from Sarvam AI. Sarvam's "Sarvam Audio" ASR covers 22 Indian languages (Analytics India Mag, https://analyticsindiamag.com/ai-news/sarvam-ai-launches-sarvam-audio-asr-model-for-22-indian-languages; Business Today, 3 Feb 2026, https://www.businesstoday.in/technology/news/story/sarvam-launches-sarvam-audio-claims-to-offer-better-accuracy-than-gpt-4o-gemini-3-flash-514361-2026-02-03). Bhashini is the government option (All India Radio, 12 Mar 2026, https://www.newsonair.gov.in/bhasha-interface-for-india-bhashini-enables-availability-of-advanced-ai-models/). I saw these only as search titles and did not read them in full. A solo-built Hindi ASHA project found Whisper's Hindi error rates too high for clinical use [Sakhi, below]. ASR accuracy on rural, dialectal, noisy speech is the main technical risk for every idea here.

---

# PART A: HEALTHCARE

## H1. ASHAs and ANMs record every home visit twice, on paper and then across many apps
**Who:** India has over 1 million ASHAs [NL], plus ANMs at sub-centres. Many have limited literacy and use low-end personal phones.

**Evidence (severity and frequency)**
- One Maharashtra ASHA uses seven apps plus WhatsApp groups, Google Sheets and Excel. One worker needed nearly two days to enter 200 patients into Ni-kshay (TB). Workers keep paper registers and diaries and then re-enter the same data online [NL, 31 Mar 2026].
- In Haryana, the source says only about 3,000 of more than 20,000 ASHAs have the schooling needed to complete all digital tasks [NL].
- The health-ID app logs users out every 15 minutes and has no save function, so work is lost. One person's details can take 20–30 minutes on a poor network. Apps use English terms, layered menus and complex forms, and husbands or sons sometimes fill forms for workers [NL].
- In Andhra Pradesh, ANMs handled "nearly 40" apps for door-to-door data, covering about 500 households per ANM and 4–5 pages per beneficiary [DC, 3 Dec 2022].
- In Haryana, running paper and digital records side by side roughly doubled workload without extra pay [I4I/ISST 2024].
- Pressure to meet upload targets has led to false entries, such as vaccinations recorded that never happened [NL], and fudged figures [DC].
- In Madhya Pradesh, ANMOL-2 data was not uploading, so pregnant women went untracked and Janani Suraksha Yojana payments stalled. The NHM director disputed that the app was at fault (Free Press Journal, 8 Jul 2025, https://www.freepressjournal.in/bhopal/anmol-2-app-glitch-hits-maternal-care-leaves-pregnant-women-untracked).
- Rural smartphone skill gap: a 2025 government survey found 64% of rural women cannot do basic smartphone tasks (quoted in [NL]; I did not read the original survey).

**How it is handled today:** paper diaries and registers, then evening or night re-entry into ANMOL/RCH, Ni-kshay, NCD, U-WIN and state apps. Family members or supervisors help, and some data is never uploaded or is faked [NL][DC].

**Existing solutions**
- Government: ANMOL/RCH portal, Ni-kshay, NCD app, U-WIN, state apps such as PCTS in Rajasthan. Deployed at scale, form and tap based. I found no evidence of voice data entry in these apps.
- Khushi Baby CHIP (Rajasthan) is a digital ASHA platform at state scale (https://www.khushibaby.org/homepages/chip-platform). I did not verify whether it supports voice entry.
- "Sakhi" is a hackathon project (Kaggle Gemma 4 Good) that turns Hindi voice notes into structured ASHA visit records with danger-sign flags. It is not piloted, was tested only by family role-play, and uses synthetic training data. On-device voice was dropped because of Whisper Hindi error rates (dev.to, posted 19 May, year likely 2026, https://dev.to/tushar9802/building-sakhi-hindi-voice-to-form-for-indias-asha-workers-solo-in-six-weeks-2685).
- Research found via search but not read: George Institute report on large AI models for community health workers (May 2025, https://cdn.georgeinstitute.org/sites/default/files/2025-05/Large-AI-model-community-health-workers.pdf).

**Why current solutions fail:** too many non-interoperable apps, English-heavy layered forms, timeouts with no save, poor connectivity, personal phones and data paid by the worker, and training delivered over WhatsApp videos [NL][I4I][DC].

**Why voice is essential vs decorative:** *Partly essential.* Speaking one natural account of a visit ("BP 140/90, swelling in feet, 7th month") and having structured fields filled is a real gain for low-literacy users facing English forms and small keyboards. It also lets one spoken visit feed several forms. But the deepest causes, duplicate apps, no interoperability and connectivity, are not fixed by voice. Without a write-back into ANMOL/RCH, voice only removes the paper step. Be honest in the deck: the measurable claim is "time and errors per visit record", not "fixes the system".

**Classification: B.** Voice data capture for ASHAs exists only as hackathon or research prototypes. Government apps are deployed but form-only.

**Safety/regulatory:** pregnant women's and children's health data. Under DPDP, the government is the data fiduciary, so an outside app sending health data to cloud LLMs is a serious concern. Mis-transcribed vitals (140 heard as 114) could hide a danger sign. Mitigation: read back critical numbers and have the ASHA confirm each one; danger-sign flags only advise referral.

**Demo feasibility (3 people, 2.5 days):** High for one flow. Build an ANC home-visit voice note in Hindi that fills a JSON form modelled on RCH ANC fields, flags danger signs against MoHFW thresholds, reads back for confirmation, and exports as CSV. Real government integration is not feasible and should be listed as a dependency.

**Validation this weekend:** the hard part. Options: (a) any ASHA or ANM the team can reach by phone through family in a village or a campus health centre; (b) 5–8 role-play users, such as Hindi-speaking campus staff reading scripted visit scenarios, measuring field accuracy and time against typing the same form; (c) a 10-minute phone interview with one ASHA to confirm the pain, even without a product test. Assumption: the team can reach at least one ASHA through family networks. This is not verified.

---

## H2. ASHAs have no one to ask in the moment for clinical or scheme questions
**Who:** ASHAs in the field, especially new ones and those whose ANM supervisors are overloaded.

**Evidence:** In the ASHABot deployment (20 ASHAs and 15 ANMs, Salumbar, Rajasthan, May–Aug 2024), ASHAs sent 1,761 messages and 26.7% of ASHA questions were audio. The bot answered 83.6% of clinical questions automatically. ASHAs valued a private, non-judgemental channel for sensitive questions. ANMs were reluctant to answer escalations, and only 19 consensus answers came out of 788 ANM responses [ASHABot, May 2025]. ARMMAN's LLM chatbot for ANMs resolved 256 of 311 queries (82%) in a Telangana pilot with 46 ANMs (ARMMAN Q2 FY25-26 Impact Report, https://armman.org/wp-content/uploads/2025/11/Q2-FY-2025-2026-Impact-Report.pdf, about Nov 2025).

**Today:** phone the ANM or supervisor, WhatsApp groups, training-module memory.

**Existing solutions:** ASHABot (Khushi Baby + MSR, WhatsApp, Hindi text and voice, research pilot), ARMMAN ANM chatbot (pilot, multilingual, voice queries), ARMMAN Mobile Academy (IVR training, 546,718 ASHAs started, 481,925 completed, 17 states, at scale) [ARMMAN Q2].

**Why they fail:** speech transcription errors and ambiguous questions caused misunderstandings, the human-escalation loop rarely closed in time, and some ASHAs were unsure who was answering [ASHABot]. The pilots are small, one district each.

**Voice:** *Useful, not strictly essential.* About three-quarters of ASHABot questions were still typed or tapped (59.1% were taps on suggested questions). Voice helps less-literate ASHAs, but tapping suggested questions was the dominant behaviour.

**Classification: B**, with strong research teams already active (Khushi Baby, MSR, ARMMAN). A student team would be entering occupied ground.

**Safety:** medical advice liability. The bot must answer only from a curated MoHFW/NHM knowledge base, say "I don't know" when unsure, and escalate. Hallucination risk is high.

**Demo:** moderate. RAG over a few MoHFW ASHA module PDFs with Hindi voice in and out is buildable in 2.5 days, but it is hard to show advantage over ASHABot.

**Validation:** the same ASHA access problem as H1. Medical students could rate answer accuracy as a proxy.

---

## H3. Pregnant women and families miss danger signs at home and do not know when to go to hospital
**Who:** low-income pregnant women and their families (mother-in-law, husband) in rural and urban-poor settings.

**Evidence:**
- In the mMitra pseudo-RCT (Mumbai, n=2,016), stage-based voice messages raised odds of consulting a doctor for spotting or bleeding (OR 1.72) and of hospital delivery (OR 2.5). Only 1 of 15 knowledge indicators improved significantly (BMC Public Health, 1 Jun 2020, https://link.springer.com/10.1186/s12889-020-08965-2). This is evidence that voice works for this population.
- Kilkari (MoHFW + ARMMAN) has reached about 68 million pregnant women and mothers with weekly voice messages [ARMMAN Q2, about Nov 2025].
- I could not read the prevalence studies on danger-sign awareness (PMC captcha), so there is no awareness percentage here.

**Today:** ASHA visits, Kilkari one-way calls, family advice, 108/102 ambulance numbers.

**Existing solutions:** Kilkari (D for one-way information, at scale), mMitra/MaMitra (ARMMAN, Mumbai; the MaMitra chatbot had 20 users onboarded in Q2 FY25-26) [ARMMAN Q2], Kilkari 2.0 on WhatsApp (more than 220,000 subscribers in 4 states) [ARMMAN Q2].

**Why they fail:** Kilkari is push-only and generic by week of pregnancy. It cannot answer "I have a headache and blurred vision, is that serious?" in the moment. I saw no data on listening rates or drop-off [ARMMAN Q2].

**Voice:** *Essential.* The audience has low literacy and phone calls are the proven channel [mMitra].

**Classification: B** for two-way symptom checking. D for one-way education.

**Safety:** **high**. A triage error such as reassuring a woman with preeclampsia symptoms could be fatal. Any build must be red-flag-only ("these signs mean go to the hospital now, call 108") with no reassurance path, a clinician-reviewed rule list rather than free LLM output, and must never diagnose.

**Demo:** feasible as a rule-based voice danger-sign checker, but judges will probe liability.

**Validation:** mock calls by women relatives reading scenarios. Real pregnant users are not appropriate for an untested medical tool this weekend.

---

## H4. Doctors in high-volume OPDs have about 2 minutes per patient and still write notes by hand, in code-mixed languages
**Who:** government and private OPD doctors and residents.

**Evidence:** Indian OPD consultations average about 2 minutes, and some clinicians see more than 200 patients a day. No public real-world Indian benchmark exists for ambient scribes. Code-mixing within a single utterance and relatives speaking for the patient make speaker attribution harder [ACS, ~Sep 2026]. In a FAIMA survey of more than 2,000 medical students and doctors, 73.9% reported excessive clerical workload (Medical Dialogues, 6 Nov 2025, https://medicaldialogues.in/amp/news/education/nearly-74-percent-medicos-in-india-under-excessive-clerical-workload-survey-158185).

**Today:** handwritten OPD slips. In a Kolkata study, handwritten prescriptions were linked to poor patient understanding (see H6).

**Existing solutions:** EkaCare EkaScribe is used by more than 1,000 private doctors (self-reported). On 11 Nov 2026 the NHA selected EkaCare as technology partner for an ambient AI Voice Scribe in public facilities, supporting more than 15 Indian languages and code-mixing, with doctor approval before saving to ABHA. The article does not say whether this is a pilot or a rollout (Analytics India Mag, 11 Nov 2026, https://analyticsindiamag.com/ai-news/nha-selects-ekacare-for-ai-voice-scribe-in-public-health-facilities). Augnito and other scribes appeared in search results but I did not verify them.

**Why they fail / gaps:** no comparable public evaluation, with vendors using proprietary metrics [ACS]. Errors in medication names and dosages can propagate, and omissions are the most common error [ACS].

**Voice:** *Essential.* Dictation or ambient capture is the whole product.

**Classification: D, trending.** There is now an NHA-selected national partner. A student team cannot out-build this in 2.5 days.

**Safety:** clinical record accuracy and liability, health data under DPDP and ABDM.

**Demo:** technically feasible, strategically weak.

**Validation:** medical-student friends could role-play. Not recommended as the main idea.

---

## H5. Patients in OPD queues cannot give their history in their own language before a 2-minute consult, and are excluded by digital registration
**Who:** low-literacy, elderly and migrant patients at district hospitals, PHCs and Ayushman Arogya Mandirs, especially speakers of a language other than the staff's.

**Evidence:**
- Gandhi Hospital, Hyderabad (about 2,500 patients a day): QR/ABHA-based registration created long manual queues for people without smartphones or data. ABHA creation needs an OTP to a registered mobile. One patient reported a wait of nearly an hour. Hospitals sometimes demand ABHA although it is officially voluntary (OC Academy blog, 28 Sep 2025, https://www.ocacademy.in/blogs/digital-opd-system-gandhi-hospital-challenges; secondary blog, treat as anecdotal).
- e-Sanjeevani facility study: token numbers not generated in local languages caused confusion and missed consultations [NHSRC 2025, qualitative].
- About 2-minute consults [ACS] leave little time for history-taking.

**Today:** the patient waits, then tells the doctor in a rushed few sentences. A relative or attendant interprets.

**Existing solutions:** ABDM Scan & Share (QR registration, at scale, smartphone needed); EkaScribe/NHA scribe (doctor-side, H4). I found no deployed patient-side voice pre-consultation intake in Indian public OPDs. Assumption: some private-hospital chatbots do intake by text, not verified.

**Why they fail:** smartphone, data and OTP prerequisites, plus English and Hindi-centric interfaces.

**Voice:** *Essential* for the patient side. The user cannot type and may not read. A kiosk or a phone call in the waiting area that asks 5–6 structured questions in the patient's language and gives the doctor a one-screen English summary is a natural voice task.

**Classification: B.**

**Safety:** must not triage or advise. It is a summary only and the doctor decides. Health data, so consent at the kiosk is needed.

**Demo:** high feasibility. Scripted symptom interview in Hindi or Telugu, generate a structured summary (chief complaint, duration, medicines, allergies), and show a doctor view.

**Validation:** 6–10 family elders or campus staff each "visit" with a scripted complaint. Measure completion rate, time, and whether a medical student finds the summary accurate. A real clinic test needs permission and is unlikely this weekend.

---

## H6. Elderly and low-literacy patients do not understand their prescriptions (dose, frequency, duration) and take medicines wrongly
**Who:** elderly, low-literacy and lower-income patients and caregivers, women especially.

**Evidence:** In a Kolkata public tertiary hospital (n=380 OPD patients or caregivers, Feb–Apr 2023), 36.8% had poor overall understanding of their prescriptions. Only 40% understood frequency instructions well. 39.8% of women had poor understanding against 20.1% of men. Excellent understanding was 18.7% among those with lower education against 44% among those with more than secondary education (Indian Journal of Pharmacology, Mar–Apr 2025, via Medical Dialogues, 1 May 2025, https://medicaldialogues.in/amp/medicine/news/handwritten-prescriptions-pose-barrier-to-patient-understanding-indian-study-finds-150068). e-Sanjeevani has 50 crore consultations, with people aged 60+ making up 16.25% (DD News, 6 Oct 2026, https://ddnews.gov.in/en/esanjeevani-crosses-50-crore-milestone-women-account-for-57-of-utilisation/), so many elderly receive e-prescriptions too.

**Today:** asking the pharmacist, a family member or an ASHA, memory, and marks on strips.

**Existing solutions:** I found no deployed government or at-scale solution. There are **many hackathon prototypes**, for example DawAI (Gemini 3 Hackathon, Feb 2026, https://devpost.com/software/dawai-medicine-voice-first-multimodal-health-companion-sh93x6), and several Devpost, Commudle and FOSS Hack medication-companion projects in 2025–26 found by search. Generic reminder apps exist (Assumption: Medisafe-style apps, English-first).

**Why they fail:** illegible handwriting makes OCR unreliable. Reminder apps assume literacy and smartphone fluency. Prototypes are not deployed or validated.

**Voice:** *Essential* for the target user, who cannot read the prescription. Note though that a pharmacist's verbal explanation plus pictogram labels is a strong low-tech baseline.

**Classification: A at scale / crowded at hackathon level.** Judges may have seen this idea many times, so differentiation is needed (for example caregiver-confirmed schedule, a daily voice call to a feature phone, a teach-back check).

**Safety:** **high**. A misread dose is direct harm. Mitigations: a pharmacist, doctor or family member confirms the parsed schedule before any reminders, there is no drug substitution advice, and printed or e-prescriptions are preferred over handwritten ones.

**Demo:** high. Photograph a printed prescription, have a caregiver confirm the parsed schedule, explain it by voice in Hindi, and run a teach-back quiz.

**Validation:** easiest of all the health ideas. Team members' grandparents and parents with real (printed) prescriptions; measure teach-back correctness before and after (n=8–10).

---

## H7. Poor families do not know whether they are covered by PM-JAY, which nearby hospital is empanelled for their procedure, or what to do when asked to pay
**Who:** PM-JAY-eligible households and all seniors aged 70+ (covered regardless of income, per Business Standard below).

**Evidence:**
- In Gautam Buddha Nagar, UP (2021 sample, published IJCM Jan 2025), only 9% of urban and 19% of rural potential beneficiaries knew the scheme's benefits [via The News Minute/IndiaSpend, 29 Aug 2025, https://www.thenewsminute.com/news/how-patientsand-private-hospitalsare-struggling-with-ayushman-bharat].
- In more than 110,000 grievances (Oct 2018–Mar 2022), three in four involved demands for payment. In August 2025, 650 of 1,300 empanelled private hospitals in Haryana suspended services over unpaid dues. A Mumbai patient called 8 "empanelled" hospitals and several were no longer empanelled [same source].
- Official tools: hospital finder (hospitals.pmjay.gov.in), HFR portal, helpline 14555 (Business Standard, 23 Apr 2025, https://www.business-standard.com/health/ayushman-bharat-hospitals-how-to-find-free-treatment-in-your-area-125042300210_1.html).

**Today:** Arogya Mitra desks at hospitals, the 14555 helpline, middlemen, and word of mouth.

**Why existing tools fail:** web finders need district and specialty knowledge and literacy. Empanelment lists go stale. The helpline is not proactive. Grievance redress is slow [TNM].

**Voice:** *Strong.* The user's question is complex and natural ("my father needs a knee operation, he is 72, which hospital in Rewa will do it free?"). But the data layer (live empanelment and package lists) matters more than voice. Without good data, voice gives confident wrong answers.

**Classification: C.**

**Safety:** wrong eligibility or hospital info can cost a family money or delay care. Show "last verified" dates and always give 14555 as fallback. Do not collect Aadhaar or ration numbers in the demo.

**Demo:** moderate. Scrape or download one district's empanelled-hospital list and package names, then build a voice Q&A plus a "what to do if asked to pay" script. **Overlaps with the team's existing welfare-payments idea** (see the cross-cutting note at the end).

**Validation:** family elders, domestic workers and campus staff. Measure whether they can get a correct answer (verified against the portal) faster than with the portal alone.

---

## H8. TB patients drop off treatment and do not receive Ni-kshay nutrition money on time
**Who:** about 2+ million TB patients a year (Assumption: India's notified TB burden is of this order; not sourced here), many poor or migrant.

**Evidence:**
- 99DOTS (missed-call adherence) in Himachal Pradesh: no significant difference in favourable outcomes before and after launch (93.1% vs 92.9%). Only 33% of post-launch patients ever called. Uptake ranged from 0% to 97.5% across TB units (BMC Infect Dis, 31 Jul 2023, https://pmc.ncbi.nlm.nih.gov/articles/PMC10391893).
- Ni-kshay Poshan Yojana DBT in Raigarh, Chhattisgarh: 88.8% of 2,161 patients received at least one benefit, but only 59.6% of those got the first payment within 56 days. Causes were bank account opening, dormant accounts, IFSC changes and connectivity (Clin Epidemiol Glob Health, Nov 2024, https://doaj.org/article/44388b3a01924b68b3622e94577d3fc7).
- ASHA data entry into Ni-kshay is itself a burden: about two days for 200 patients [NL].

**Today:** DOTS providers, 99DOTS, treatment supporters, the Ni-kshay Sampark helpline (Assumption: 1800-11-6666, not verified here).

**Voice:** *Mixed.* The adherence channel is already phone-based (missed call / IVR). A voice-AI check-in on side effects adds little proven value. The payment-status explainer is voice-useful and maps onto the team's welfare-payment idea.

**Classification: C** (99DOTS and Ni-kshay deployed at scale, effectiveness limited).

**Safety:** health data, and TB stigma, so privacy matters.

**Demo:** the payment-status voice explainer is feasible. Without Ni-kshay API access it can only be a mock.

**Validation:** hard this weekend, since TB patients are not easily reachable and are sensitive.

---

## H9 (brief). e-Sanjeevani teleconsultation is already large and mostly works
**Evidence:** more than 50 crore consultations by 15 Sep 2026, about 2.5–3 lakh a day, 15 languages, an AI clinical decision-support system [DD News, 6 Oct 2026]. Of users with app experience, about 92% found it easy. The main problems are internet (86% of providers) and token numbers not in local languages [NHSRC 2025].
**Voice:** the consult is already a voice or video call. **Classification: D.** Not a good target. A small useful slice is local-language queue and token announcements (fold into H5).

## H10 (brief). Mental-health helpline access (Tele-MANAS)
**Evidence:** more than 23.8 lakh calls since Oct 2022 (to mid-Mar 2025), 53 cells in 36 states/UTs, up to 20 languages, 24/7, toll-free 14416 (Punjab Kesari/IANS citing a Rajya Sabha reply, 27 Jul 2025, https://english.punjabkesari.com/india/2025/07/27/tele-manas-mental-health-helpline-handles-over-238-lakh-calls-since-2022-prataprao-jadhav).
**Voice:** already a human voice service. An AI voice agent in crisis care is **high risk** (suicide or self-harm calls). **Classification: D.** A human is better. Not recommended.

## H11 (brief). ABHA creation friction
OTP to a registered mobile and smartphone requirements exclude people (H5 evidence). **Voice is decorative here.** The blocker is the identity/OTP architecture, not the interface. **Classification: C.** Not recommended.

---

# PART B: INCLUSIVE EDUCATION

## E1. Teachers must test every child's oral reading fluency one by one, by ear
**Who:** primary teachers (Std 1–5), especially in states under NIPUN Bharat foundational-literacy targets.

**Evidence:**
- Only 23.4% of Std III children could read a Std II-level text in 2024. In government schools, 44.8% of Std V children could, against 59.3% in private schools [ASER 2024].
- Wadhwani AI's ORF tool (child reads aloud into the teacher's phone, ASR scores correct words per minute) cut assessment from about 10 to about 5 minutes per child. It has assessed 12.5 million students in about 100,000 schools in Gujarat and Rajasthan (as of Sep 2026), in Gujarati, Hindi and English, integrated into ShalaDarpan and SwiftChat, with 6 more states planned (Wadhwani AI, https://www.wadhwaniai.org/impact/education-solutions/oral-reading-fluency/, figures as of Sep 2026; self-reported).

**Voice:** *Essential.* Reading aloud is the task.

**Classification: D** in Gujarat and Rajasthan, **C** elsewhere (languages and states not yet covered). Wadhwani AI is a strong, government-integrated incumbent.

**Safety:** child voice data, which needs verifiable parental consent under DPDP for a private actor [DPDP]. Government school use may fall under the education exemption (scope unclear).

**Demo:** feasible (Hindi passage, ASR, alignment, CWPM), but it re-creates an existing deployed product.

**Validation:** easy with children (see E2), but the user here is the teacher.

---

## E2. Children of non-literate or low-literate parents have no one at home to listen to them read and correct them
**Who:** first-generation learners. About 14% of 5–25-year-olds have parents without formal literacy, and about 88% of those attend school. These children are mostly rural, about three-quarters are from the bottom two expenditure quintiles, and over 40% are SC/ST (NCAER, 12 May 2024, https://ncaer.org/?p=25456). Many more have parents with only primary schooling. Assumption: those parents also cannot judge reading practice.

**Evidence:**
- The foundational-reading gap [ASER 2024 above].
- Almost 90% of 14–16-year-olds report a smartphone at home [ASER 2024], so a family phone is usually available, though for younger children it is likely shared or a parent's.

**Today:** tuition centres (paid), older siblings, nothing.

**Existing solutions:**
- **Google Read Along** (Android, works offline, on-device speech recognition with limited server use; Hindi and other Indian languages; state partners listed include UP and Telangana; https://readalong.google/intl/en_in/fln, page undated). At scale. This is the main competitor.
- **Rocket Learning** (WhatsApp groups of a teacher plus 10–15 parents with daily activities as images and videos; parents send back videos; about 10,000 government schools in 3 states as of a 2021 citation; voice notes not mentioned) (Brookings case study, ~2023, https://www.brookings.edu/articles/case-study-rocket-learning).

**Why they fail / gaps:** Read Along is child-facing. I found no evidence that it reports progress to a non-literate parent in the parent's own language by voice. Rocket Learning relies on parents being able to run the activity and read the content. Assumption: the gap is a parent-facing spoken progress report plus coaching ("Today Riya read 32 words a minute; she struggles with matras; ask her to read this line again"). This needs validation with real parents.

**Voice:** *Essential.* The child reads aloud. The parent cannot read the text report, so it must be spoken.

**Classification: C.**

**Safety:** children's audio. Get verifiable parental consent (DPDP, under 18) and do not store raw audio. Keep feedback encouraging (Assumption: harsh feedback discourages young readers).

**Demo:** high. Hindi Std 2 passage, child reads, ASR alignment flags missed words and computes WPM, then a spoken Hindi summary for the parent and a WhatsApp voice note. One flow.

**Validation this weekend:** easy if done ethically. 5–10 children (domestic workers' children, neighbourhood kids, a local tuition centre), each with parent consent and the parent present. Measure (a) ASR agreement with a human listener on missed words, and (b) whether the parent can repeat back the main feedback point after hearing the voice summary.

---

## E3. Teachers lose teaching time to daily data entry across many portals
**Who:** government school teachers.

**Evidence:** platforms named include UDISE+, SATS, DIKSHA, MDM portals, NISHTHA, ULLAS, Shiksha Saathi and Aadhaar attendance. Teachers report one extra hour after school, 20–25 minutes a day on uploads, classes paused for half an hour, server hangs forcing re-entry, and identical figures entered into apps that do not share data. One teacher said: "We didn't sign up to be data clerks." (Careers360, 4 Dec 2025, https://news.careers360.com/school-teacher-data-entry-burden-udiseplus-midday-meal-diksha-attendance-nishtha-ullas-portal-apps-login-monitoring-education/amp). These are anecdotes, with no national time-use figure in the source.

**Existing solutions:** Shiksha Copilot (Microsoft Research + Sikshana, Karnataka) for lesson plans in English and Kannada. Teachers said preparation fell from an hour or more to 5–15 minutes. It was a 30-teacher pilot, planned to grow to 100 schools; voice not mentioned (Microsoft, 8 Feb 2024, https://news.microsoft.com/source/asia/features/indias-schoolteachers-are-drafting-better-lesson-plans-faster-thanks-to-a-copilot). This addresses lesson planning, not data entry.

**Voice:** *Mostly decorative for the data entry itself.* Attendance and meal counts are numbers and tick-boxes that a tap form does fast. Voice could help with narrative reports (for example, "remarks" fields), but the core fix is interoperability (enter once). Be critical here.

**Classification: B** for data entry, **C** for lesson planning.

**Safety:** student PII.

**Demo:** feasible but weak voice story.

**Validation:** teacher relatives by phone.

---

## E4. Low-income and Hindi- or regional-medium students have no safe, affordable way to practise speaking English
**Who:** government-school and low-fee private-school students in grades 6–12, ITI and college students from vernacular backgrounds, and job seekers.

**Evidence:**
- A multi-stakeholder study of a voice chatbot for English speaking practice in 4 low-resource Delhi schools found high demand from students, teachers and principals and notable gains in speaking confidence. Students wanted open conversation while administrators wanted curriculum-aligned assessment (Shashidhara et al., arXiv, 27 Jan 2026, https://arxiv.org/abs/2601.19304v1; abstract only read, sample size not stated).
- Market signal: SpeakX claims more than 10 million learners, about 50% from Tier-2/3 cities (self-reported; NITI Frontier Tech Hub showcase, which says NITI does not endorse it, last modified 15 May 2026, https://frontiertech.niti.gov.in/story/ai-native-platform-enables-10-million-indians-to-learn-spoken-english-anytime-anywhere). SpeakX raised USD 16M (YourStory, Oct 2025, https://yourstory.com/2025/10/gen-ai-english-speaking-speakx-funding-westbridge-elevation, title only). Stimuler, a voice-first AI English tutor, raised USD 3.75M (Entrepreneur India, https://india.entrepreneur.com/news-and-trends/stimuler-raises-usd-375-mn-funding-to-scale-voice-first/490839, title only).

**Existing solutions:** SpeakX, Stimuler (commercial, deployed), the Delhi research chatbot (pilot). Assumption: Duolingo and Google Search speaking practice also exist; not verified in this session.

**Why they fail / gaps:** commercial apps are aimed at adults and paid users. School needs (shared devices, curriculum alignment, teacher analytics, intelligible non-native TTS, one-tap UI) are the gaps named in the Delhi study.

**Voice:** *Essential.* Speaking is the skill itself.

**Classification: C** (strong consumer apps, weak for school and low-income contexts).

**Safety:** minors' audio (DPDP parental consent). Low physical risk.

**Demo:** very high. A 3-minute role-play ("talk to a shopkeeper", "introduce yourself at an interview"), with code-mixed Hindi to English hints, pronunciation and fluency feedback, and a teacher summary.

**Validation:** easiest of all the ideas. Juniors from vernacular backgrounds, campus staff, ITI students, or school kids with consent. Measure words spoken per minute and self-rated confidence before and after three sessions (very short horizon, so present it as an engagement signal).

---

## E5. Students from poor families miss scholarships because NSP applications, document verification and status tracking are confusing
**Who:** SC/ST/OBC/minority and first-generation college students, especially in rural areas.

**Evidence:** for 2025-26, NSPGS (UGC PG scholarship) disbursed 0 of 10,000 slots and Ishan Uday (North-East) disbursed 0 of 10,000. PM-USP disbursed 75,125 of 82,000. NSFSS for ST students disbursed 0 against 3,358 applications. An activist calls document verification daunting for students and says an offline route is needed (Careers360, 17 Oct 2026, https://news.careers360.com/thousands-higher-ed-scholarship-slots-vacant-sc-st-obc-pm-yasasvi-usp-ishan-uday-dst-inspire-aicte-ugc-pg-nsp-portal-govt-data). Caveat: part of the shortfall is funding delay, not only applicant difficulty [same source]. NSP OTR face-authentication failures are also reported (CareerIndia, 2026, https://www.careerindia.com/news/nsp-otr-face-authentication-errors-2026-fix-registration-failures-scholarship-forms-011-63893.html, title only).

**Today:** cyber cafés, college scholarship cells, seniors, YouTube.

**Existing solutions:** the NSP portal and FAQ, institute nodal officers, Buddy4Study (aggregator), help guides. I found no voice-based government assistant.

**Voice:** *Helpful for explanation*: eligibility, which documents, what "rejected at institute level" means, next steps, in Hindi or a regional language. *Not able* to do the core steps (uploads, face authentication, OTPs). A human college helpdesk may be better for complex cases.

**Classification: C.**

**Safety:** do not collect Aadhaar or bank details in the demo. Wrong eligibility advice could make a student miss a deadline.

**Demo:** moderate. Voice eligibility Q&A plus a document checklist plus a status-meaning explainer for 2–3 schemes.

**Validation:** easy. Fellow students from scholarship-eligible backgrounds and juniors. Fits the team's existing "stuck welfare payments" idea (see the note at the end).

---

## E6. Adult learners in the government literacy programme (ULLAS) have no one to listen to them read
**Who:** adult non-literates, often women, domestic workers and labourers.

**Evidence:** ULLAS has about 4.03 crore registered learners, more than 52.2 lakh volunteers, more than 3.3 crore learners who have taken the FLNAT test, and material in 27 languages. The factsheet mentions no voice features in the ULLAS app. Literacy was 81.1% in PLFS 2025, so roughly 19% are not literate (my subtraction, not the source's) (PIB factsheet, 29 Sep 2026, updated 27 Nov 2026, https://pib.gov.in/FactsheetDetails.aspx?Id=151049).

**Today:** volunteer teachers ("each one teach one"), printed primers, the ULLAS app.

**Existing solutions:** the ULLAS app (deployed, content-centred). Google Read Along is child-oriented (Assumption: adults may find it childish; not verified).

**Voice:** *Essential.* An adult who cannot read cannot use a text tutor. Read-aloud feedback and spoken instructions are the only usable interface.

**Classification: B.**

**Safety:** adults' voice data, so consent is needed. Low physical risk. Dignity matters (adult-appropriate content).

**Demo:** high, using the same engine as E2 (passage, read aloud, feedback) with adult content (bus signs, medicine labels, ration slips).

**Validation:** feasible with campus housekeeping, security or mess staff, and family domestic workers who are learning to read, with consent.

---

## E7. Visually impaired students cannot use most digital textbooks and learning activities
**Who:** blind and low-vision school and college students.

**Evidence:** Vidhi Centre's study of DIKSHA found that only 31.8% of tested learning-material links could be navigated independently with a screen reader. Only 36.4% of sampled NCERT e-textbook chapters were fully accessible. 52.6% of 907 learning activities were inaccessible (80% in Maths). 90.5% of sampled Tamil Nadu chapters were totally inaccessible (ThePrint, 25 Mar 2021, https://theprint.in/opinion/visually-impaired-students-cant-access-more-than-half-of-ncert-material-on-diksha-study/628100). The data is from 2021 and may have improved. Search also surfaced reports of a lack of exam scribes (Tribune, Ludhiana, https://www.tribuneindia.com/news/ludhiana/ludhiana-visually-impaired-students-flag-infra-gaps-lack-of-scribes/, not read).

**Existing solutions:** screen readers (TalkBack, NVDA), Braille and DAISY books, NGOs. Assumption: Sugamya Pustakalaya exists as an accessible online library; not verified this session.

**Voice:** *Essential.* It is the primary modality, but these users are expert screen-reader users. The gap is content (diagrams, equations, tables), not a voice interface.

**Classification: C.**

**Safety:** wrong descriptions of diagrams or equations mislead learning.

**Demo:** moderate. Voice Q&A over one NCERT maths chapter, with spoken descriptions of figures.

**Validation:** hard this weekend unless the college has a disability cell or contacts at NAB or a blind school. Do not claim validation without real VI users.

---

## E8 (brief). ITI and vocational trainees
**Evidence:** NITI Aayog (Feb 2023) reported 48.2% seat utilisation across 14,789 ITIs, only 36% of instructor posts filled, and placement of 405 out of 4,14,247 trained candidates (reported as 0.09%) (Careers360, 10 Feb 2023, https://news.careers360.com/niti-aayog-iti-study-placement-admission-students-teachers-vocational-education). Caveat: the placement figure is widely quoted, but it likely counts only placements recorded through a formal channel. Verify against the NITI PDF (https://niti.gov.in/sites/default/files/2023-02/ITI_Report_02022023_0.pdf) before using it on a slide.
**Voice:** weak direct link. One possible angle is vernacular voice interview practice (same engine as E4). **Classification: B/C.** Low priority.

## E9 (brief). Dyslexia and learning disabilities
I could not read prevalence studies (PMC captcha), so no numbers here. Screening in Indian languages is a known gap (Assumption). Voice reading assessment (E1/E2 engine) could flag struggling readers, but diagnosis needs clinicians. **Not recommended** without evidence.

## E10 (brief). Parent-teacher communication for low-literacy parents
Rocket Learning works via WhatsApp images and videos, with no voice notes mentioned [Brookings]. I found no direct evidence quantifying the communication gap. **Fold into E2** (voice progress report to parents).

---

# Summary table

| # | Problem | Class | Voice essential? | Safety risk | Demo (2.5 d) | Weekend validation |
|---|---|---|---|---|---|---|
| H1 | ASHA double documentation | B | Partly (high for low-literacy users) | Med-High | High | Hard (needs ASHA) |
| H2 | ASHA in-the-moment info | B (occupied by researchers) | Useful | High | Med | Hard |
| H3 | Maternal danger signs at home | B | Yes | **Very high** | Med | Role-play only |
| H4 | Doctor OPD scribe | D (NHA + EkaCare) | Yes | High | Med | Med-students |
| H5 | Patient voice intake in OPD queue | B | Yes | Medium | High | Elders / staff (mock) |
| H6 | Understanding prescriptions | A at scale / crowded at hackathons | Yes | High | High | **Easy** (family elders) |
| H7 | PM-JAY coverage & hospital navigation | C | Strong, but data-bound | Medium | Med | Easy |
| H8 | TB adherence & Ni-kshay DBT | C | Mixed | Medium | Med (mock) | Hard |
| H9 | e-Sanjeevani | D | Already voice | - | - | - |
| H10 | Tele-MANAS | D (human) | Already voice | Very high | - | - |
| H11 | ABHA friction | C | Decorative | - | - | - |
| E1 | Teacher ORF assessment | D (2 states) / C | Yes | Medium (child data) | High | Easy |
| E2 | Home reading coach + voice report to non-literate parent | C | **Yes** | Medium (child data) | **High** | **Easy** |
| E3 | Teacher data entry | B | Mostly decorative | Low | Med | Phone |
| E4 | Spoken English practice (low-income) | C | **Yes** | Low-Med | **Very high** | **Very easy** |
| E5 | NSP scholarship navigation | C | Helpful, not core | Medium | Med | Easy |
| E6 | Adult literacy reading practice (ULLAS) | B | **Yes** | Low-Med | High | Feasible |
| E7 | VI students' inaccessible content | C | Yes (but users are expert SR users) | Medium | Med | Hard |

---

# Top 6 problems from my scope ranked by (severity × unmet need × voice-essentialness × demo-ability)

Scoring is qualitative, 1–5 on each factor. Assumption: the factors are equally weighted. Validation feasibility is used as a tie-breaker because judges reward real-user testing and there are only 2 days left.

**1. Oral reading coach with a spoken progress report, for first-generation learners (child) and adult learners (ULLAS). Combines E2 and E6.**
Severity 5 (only 23.4% of Std III children read Std II text [ASER 2024]; about 4 crore adults enrolled in ULLAS [PIB 2026]). Unmet need 3 (Read Along exists for children, but I found no spoken parent report and no adult-appropriate reading tutor in ULLAS). Voice 5 (reading aloud is the task, and the parent or adult learner cannot read a text report). Demo 5 (one passage, ASR alignment, WPM and missed words, Hindi voice summary). Validation is easy with consent. The honest risk is the Read Along overlap, so pitch it as the "listener and reporter" for the non-literate adult, not another kids' reading app. It ties to themes "inclusive education" and "everyday access". Measurable: ASR-vs-human agreement on errors, parent recall of feedback, WPM change.

**2. Spoken English practice for low-income and vernacular-medium students (E4).**
Severity 4 (English speaking is tied to jobs and confidence; there is evidence of demand from a Delhi multi-school study, Jan 2026). Unmet need 3 (SpeakX and Stimuler are funded and deployed, but aimed at paid adults; the school context is underserved). Voice 5. Demo 5. Validation is the easiest of all (juniors, staff, ITI students). The weakness is competition. Differentiate with Hindi-to-English code-mixed scaffolding, shared-phone and feature-phone call mode, and job-interview scenarios. Ranked below #1 because judges may see "AI English tutor" as a well-funded commercial space.

**3. ASHA "speak the visit, fill the form" for one home-visit type, with read-back confirmation and danger-sign flags (H1).**
Severity 5 (seven apps, nearly two days for 200 entries, false entries under target pressure, low smartphone literacy [NL 2026]; about 40 apps in AP [DC 2022]). Unmet need 4 (no deployed voice entry; Sakhi is an untested hackathon prototype). Voice 4 (essential for low-literacy users with English forms, but integration and interoperability are the real system fix). Demo 4. It ranks 3rd, not 1st, because weekend validation needs real ASHAs. If the team can phone even 2–3 ASHAs through family, this becomes the strongest "real and frequent problem" story in my scope.

**4. Prescription understanding and adherence for elderly and low-literacy patients (H6).**
Severity 4 (36.8% poor understanding, 40% good grasp of frequency, women worse [IJP 2025]). Unmet need 4 at scale (no deployed solution). Voice 5. Demo 5. Validation easy (grandparents). Ranked 4th because of high safety risk from misread doses (it needs a mandatory human confirmation step) and because it is one of the most common hackathon ideas (DawAI and many others in 2026), so judges may see it as unoriginal unless the team shows a teach-back measurement.

**5. Patient voice intake in the OPD queue, in the patient's language, producing a one-screen summary for the doctor (H5).**
Severity 4 (about 2-minute consults [ACS]; digital registration excludes non-smartphone patients [Gandhi Hospital blog]; token numbers not in local languages [NHSRC]). Unmet need 4 (the national scribe effort is doctor-side; I found nothing patient-side). Voice 5. Demo 4. Safety is moderate if strictly summary-only. Validation is mock-only this weekend, which is why it is not higher. It complements rather than competes with the NHA–EkaCare scribe and could be pitched as its "front door".

**6. "Where is my money / am I covered" voice explainer for health and education entitlements: PM-JAY coverage and hospitals (H7), Ni-kshay Poshan and JSY payment delays (H8, H1), NSP scholarship status (E5).**
Severity 5 (scheme awareness of 9–19% in one UP district; three in four grievances involve payment demands [TNM/IndiaSpend 2025]; only 59.6% of TB DBT recipients paid within 56 days [Raigarh 2024]; NSPGS and Ishan Uday had zero 2025-26 disbursals [Careers360 Oct 2026]). Unmet need 3 (helplines and portals exist but are hard to use). Voice 4 (natural-language questions in the user's language, but the answer quality depends on data access the team does not have). Demo 3 (must mock status APIs). It ranks 6th on my scope alone, but **it is the most strategically relevant** because it extends the team's existing idea (below).

**Not recommended:** H4 doctor scribe (NHA has selected EkaCare, so D), H9 e-Sanjeevani (D), H10 Tele-MANAS (a human helpline is better and AI is unsafe in crisis), H11 ABHA (voice is decorative), E3 teacher data entry (voice is mostly decorative; the fix is interoperability), E1 as a teacher tool (Wadhwani AI is deployed for 12.5M students).

## Cross-cutting note for the team
Assumption, based on the team's stated direction of a regional-language voice assistant for stuck welfare payments: the strongest evidence in my scope that directly supports that idea is
- (a) Ni-kshay Poshan DBT delays and their causes (bank accounts, dormant accounts, IFSC changes) [Raigarh, Nov 2024];
- (b) JSY payments stalled because of ANMOL-2 / Samagra–Aadhaar bank-sync issues in MP [FPJ, Jul 2025];
- (c) NSP scholarship zero-disbursal and document-verification pain [Careers360, Oct 2026].

These could serve as "health and education instances" of the same voice flow, adding market breadth to the deck without changing the build.
