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

---

# Part 2 — Full landscape research (agent file)


- **Prepared for:** Scaler x Wispr Flow "India Runs on Voice" hackathon team
- **Access date for all URLs:** 28 Nov 2026
- **Method:** WebSearch + WebFetch only. Most claims come from a fetched page. Where a claim rests only on a search-result headline, it is marked **(headline only)**. Where something could not be confirmed it is marked **not verified**. Quotes are kept under 15 words. Publication dates are given where the source shows one.
- **Caveat:** Many of the pages are government press releases, vendor case studies, or NITI Frontier Tech Hub submissions (NITI says it does not endorse these). Their numbers are self-reported and unaudited.

---

## PART 1 — Haq Saathi deep competitor analysis

### 1.0 Is the problem real? (context evidence)

| Fact | Source (date) |
|---|---|
| PM-KISAN pays only when three conditions hold: land records seeded on the portal, bank account seeded with Aadhaar, and eKYC done. | PIB backgrounder, 21st instalment (Nov 2025) https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251120700401.pdf |
| 21st instalment released 19 Nov 2025: about Rs 18,000 cr to nearly 9 crore farmers. The 18th had reached 9.59 crore. | same |
| 22nd instalment 13 Mar 2026: over 9.32 crore farmers. 24,605 grievances were logged on the PM-KISAN portal in FY2024-25. | PIB doc (19 Mar 2026) https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/mar/doc2026319829701.pdf |
| 23rd instalment "transferred" (exact date not verified). Listed causes of non-credit: incomplete eKYC, land verification pending, Aadhaar/bank/Farmer ID mismatch, account not NPCI-mapped. | Angel One (25 Jun 2026, upd. 16 Jul 2026) https://www.angelone.in/news/government-schemes/pm-kisan-23rd-installment-not-credited-check-4-reasons-why-2-000-may-be-delayed |
| The Wire headline says eKYC failures cut off "millions" of farmers (7 Jan 2026). Only the metadata was retrievable, so body figures are **not verified**. | https://thewire.in/rights/ekyc-failures-leave-millions-of-farmers-cut-off-from-pm-kisan-payments |
| Odisha NSAP pensions were disrupted Apr–Jun 2026 by SNA-SPARSH/IFMS integration problems. About 3.35 lakh NSAP beneficiaries still needed Aadhaar-bank linkage. From 2026-27, NSAP is to pay only through the Aadhaar-based system. Beneficiaries made repeated visits to panchayat, block and bank offices. | Newsgram/101Reporters (12 Sep 2026) https://www.newsgram.com/odisha/2026/09/12/odishas-pension-disruption-leaves-beneficiaries |
| Rajasthan: about 13.54 lakh of 90.98 lakh pensions cancelled, linked to mandatory eKYC, fingerprint failure, and people wrongly marked "dead". | ThePrint (8 Nov 2024, upd. 4 Mar 2025) https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032 |
| 13.04 crore of 56 crore Jan Dhan accounts (about 23%) were inoperative at 31 Jul 2025. **Important nuance:** the government says DBT is still credited to inactive accounts. The problem is withdrawal and KYC, not the credit itself. | Business Standard/PTI (18 Aug 2025) https://www.business-standard.com/pti-stories/national/23-per-cent-of-total-56-04-crore-pm-jan-dhan-accounts-inoperative-125081800582_1.html |
| 26 RRBs amalgamated into 28 under "One State One RRB" (notified Apr 2025). A direct link to IFSC-driven DBT failures is **not verified** in any source. | AIR (8 Apr 2025) https://newsonair.gov.in/finance-ministry-merges-26-rrbs-under-one-state-one-rrb-plan |
| PFMS rejection strings that users actually see include "Aadhaar Number is not seeded in NPCI", "UID is Disable for DBT", "Invalid IFSC Code", "Account status is closed", and "Validation Pending Since Last 6 Month from Bank". No numeric codes are shown. | Anantam IAS explainer (5 Oct 2026) https://anantamias.com/pfms-portal/ |
| Common NSAP stop reasons listed by a third-party guide: Aadhaar not seeded in the NPCI mapper, DBT freeze for duplicate Aadhaar or name mismatch, life certificate not recorded, dormant account, lapsed state sanction. | RTI Wiki (upd. 7 Nov 2026) https://righttoinformation.wiki/check-status/nsap-payment-stuck |

Takeaway: the failure causes in the Haq Saathi brief (seeding, NPCI mapper, eKYC, life certificate, name mismatch, dormant account) are all documented. "IFSC change after merger" is plausible but **not verified** as a significant cause. "Dormant account" should be framed as "can't withdraw / re-KYC needed", because the government says credits still land.

### 1.1 Government channels

#### A. Kisan e-Mitra (PM-KISAN AI chatbot): the closest incumbent
- **Org:** MoA&FW. AI added Feb 2024 by Wadhwani AI with Google.org, Bhashini, EkStep, NIC and Samagra. https://www.wadhwaniai.org/empowering-millions-of-indian-farmers-with-instant-ai-chatbot-support/ (6 Nov 2025)
- **Launched:** 21 Sep 2023, initially in 5 languages. https://apolitical.co/en/navigator/case-studies/kisan-e-mitra-indias-voice-enabled-ai-support-for-farmers
- **What it does:** Handles 49 query categories (payment status, registration, eKYC, etc.). Answers use predefined templates filled with beneficiary-specific data. Uses NLP intent detection, then an LLM. (Wadhwani page above)
- **Voice:** Voice input, text, and clickable FAQs. **Voice output not verified.** No source says it speaks back.
- **Languages:** 11 (Hindi, Bengali, Telugu, Marathi, Tamil, Odia, Malayalam, Gujarati, Punjabi, Kannada, English), using IndicTrans2. (Wadhwani page above; TelecomTalk, 25 Mar 2026: https://telecomtalk.info/?p=1005482)
- **Access:** PM-KISAN website and mobile app only. So it needs a smartphone or web. No IVR or feature-phone channel was found.
- **Usage:** Over 95 lakh queries from 53 lakh farmers by 15 Jul 2025 (PIB Nov 2025 doc above). Over 20,000 queries per day (PIB, 22 Jul 2025: https://pib.gov.in/PressReleasePage.aspx?PRID=2146922).
- **Pricing:** Free (government service).
- **Diagnosis of the user's own failure?** **Partly.** It surfaces beneficiary-specific status, and Apolitical says it can tell a farmer their payment status. **Not verified:** whether it explains *why* a payment failed beyond the portal flags, whether it reads PFMS or NPCI rejection reasons, and whether it tells the user which office to visit or what to carry.
- **Scope limits:** PM-KISAN only. Integration with PMFBY, KCC and Soil Health Card is planned, not delivered. Nothing for NSAP or informal workers.
- **User feedback:** No independent evaluation or user-review data was found (searched). Wadhwani reports no accuracy metrics. **not verified**
- **Status:** Deployed at scale.

#### B. PM-KISAN portal "Know Your Status" and the PMKISAN GoI app
- **Portal:** The eligibility section shows three Yes/No flags: Land Seeding, e-KYC Status, and Aadhaar Bank Account Seeding Status. It also shows an instalment table. A third-party guide says PFMS/FTO rejection codes are not shown and may need an RTI. https://righttoinformation.wiki/check-status/pm-kisan-status (upd. 24 Nov 2026)
- **App (NIC):** 3.8 stars, about 85K reviews, 1 crore+ downloads, updated 25 Apr 2026. Features: status check, name correction to match Aadhaar, helpline dialling. **Visible complaints:** face-auth eKYC returning "record not found", registry mismatch, registrations unresolved for months, OTP rejection, the app failing to open. https://play.google.com/store/apps/details?id=com.nic.project.pmkisan&hl=en_IN
- **Voice:** none found in the app listing.
- **Gap:** It shows the *flag* (Yes/No) but not the *remedy* in the user's language. It is text and screen based.

#### C. PFMS "Know Your Payment" and DBT Status Tracker
- Shows payments released to an account (OTP-verified), plus validation or payment status per scheme for the last 2 years. Users see rejection strings such as "not seeded in NPCI" or "Invalid IFSC". https://anantamias.com/pfms-portal/ (5 Oct 2026)
- For NSAP: if PFMS shows released but no credit, the problem is at the bank or in linking. If nothing shows, the block is at state or district level. https://righttoinformation.wiki/check-status/nsap-payment-stuck
- **Voice:** none found. **Languages:** not verified. **Status:** deployed.
- **Gap:** It gives cryptic English status strings with no explanation or next step. This is exactly the "translate the error into action" gap.

#### D. NPCI mapper / BASE and the UIDAI bank-seeding check
- NPCI BASE "Get Aadhaar Mapped Status" shows bank name, Active/Inactive, and last updated date (OTP needed). The UIDAI myAadhaar bank-seeding page shows similar data. A USSD route also exists (*99*99*1#). https://www.buddy4study.com/article/check-aadhaar-seeding-status-npci-mapper (30 Oct 2026)
- Banks host BASE pages, e.g. SBI https://www.SBI.co.in/web/personal-banking/misc/bharat-aadhaar-seeding-enabler **(headline only)**
- **Voice:** none. **Gap:** It is a self-serve check, but it does not tie the result back to *which* scheme failed or *what* to do.

#### E. UMANG
- Third-party 2026 guides cite 1,500 to 2,000+ services: https://startupfeed.in/umang-app-indias-unified-gateway-to-1500-government-services-complete-guide-2026/ , https://www.citizennest.com/guide/umang-app-government-services **(headline only)**
- **Voice or DBT-failure diagnosis: not verified.**

#### F. Jeevan Pramaan (Digital Life Certificate)
- DLC Campaign 4.0 (Nov 2025) produced about 1.91 crore DLCs, 1.16 crore+ of them via face authentication. Over 57 lakh came from central government pensioners. The article raises the open question of how the oldest, most excluded pensioners will manage. NSAP/state coverage is **not stated**. https://www.policyedge.in/p/india-expands-digital-pension-verification-through-face-authentication-and-assisted-service-networks (19 Jun 2026)
- **Related voice deployment:** UIDAI x Sarvam voice agents include **Jeevan Pramaan onboarding** for pensioners. Runs on-prem at UIDAI, 4 to 6 crore residents across use cases. https://www.sarvam.ai/stories/aadhaar (9 Mar 2026). Languages are not listed. DBT or seeding queries are **not mentioned**.

#### G. NSAP portal
- A third-party guide lists nsap.dord.gov.in only as an information source. Payment-status features are **not verified**. Pension status runs through PFMS or state dashboards. https://righttoinformation.wiki/check-status/nsap-payment-stuck
- **Voice:** none found.

#### H. CPGRAMS + "Samadhan Didi" (new, voice)
- **Samadhan Didi:** an AI voice chatbot integrated with CPGRAMS, launched 30 May 2026 by DARPG with Bhashini. It takes a spoken grievance, asks follow-up questions, classifies it, and files it with the right department. https://www.devdiscourse.com/article/law-order/3926939-govt-launches-ai-powered-samadhan-didi-chatbot-to-revolutionize-public-grievance-redressal
- **Languages:** Outlook Money says all 22. Devdiscourse does not clearly confirm 22 for the chatbot. Channels (phone, WhatsApp, web) are **not verified**.
- **CPGRAMS scale:** over 15 lakh grievances from 1 Jan to 15 Jul 2026, average disposal 13 days. Pendency rose 24% from Dec 2025 to May 2026. https://www.outlookmoney.com/retirement/cpgrams-grievance-redressal-is-ai-being-used-for-automated-grievance-triage (5 Aug 2026)
- **What it does not do:** It files and routes complaints. It does not diagnose a DBT failure cause or tell the user how to fix it themselves (not verified otherwise).

#### I. Helpline 155261 is now Bharat-VISTAAR "Bharati" (big 2026 change)
- **Bharat-VISTAAR** launched 17 Feb 2026 in Jaipur, with a Rs 150 cr Budget allocation. It is reachable by calling 155261, plus a web chatbot and an app. Its AI assistant is "Bharati". https://superkalam.com/current-affairs/18-02-2026/ai-powered-tool-offering-farmers-help-in-their-languages-goes-live-pg11-19a3d24c-2f09-4b13-9334-10426c8b148f ; https://www.policyedge.in/p/agriculture-rollout-of-the-bharat-vistaar-platform (15 Mar 2026)
- **Languages:** Phase I is Hindi and English. Plans add 4 more within 3 months and 5 more within 6 months (as of Mar 2026). Whether these have shipped: **not verified**.
- **Schemes:** 10 central schemes including PM-KISAN. Zee Business says farmers can check PM-KISAN "eligibility, application status, and benefits". https://www.zeebiz.com/india/news-what-is-bharat-vistaar-ai-tool-that-helps-farmers-get-crop-advice-through-a-simple-phone-call-explained-390612
- **Not verified:** whether a caller can get their *own* instalment-failure reason by phone. No usage numbers; NITI cites "140M+ farmers connected" without call data. https://frontiertech.niti.gov.in/story/how-bharat-vistaar-is-connecting-140m-farmers-to-smarter-agriculture/ (upd. 29 Jun 2026)
- **Status:** Deployed (Phase I). Main focus is crop advisory, weather and markets.

#### J. Kisan Call Centre (1800-180-1551)
- A PIB factsheet (29 Jun 2026) mentions 5.35 lakh farmers registered through KCC on the Kisan Sarathi platform, with live expert interaction in 13 languages. https://pib.gov.in/FactsheetDetails.aspx?Id=150641
- A KCC satisfaction survey (over 92% satisfied) is cited in the PIB PM-KISAN doc (Mar 2026). The number 1800-180-1551 itself was **not re-verified** in fetched pages. The PIB factsheet does not mention AI on KCC.

#### K. CSC VLEs
- Over 5 lakh CSCs onboarded for PM-KISAN registration and Aadhaar-mobile linking (PIB Nov 2025 doc).
- **Fees:** Haryana now pays the Rs 15 per-farmer CSC charge for PM-KISAN eKYC and told operators not to charge farmers. https://www.cmv360.com/news/haryana-farmers-get-big-relief-farmer-registry-and-pm-kisan-e-kyc-now-free-at-csc-centres (21 May 2026)
- Gram Vaani authors described CSCs as insufficient and sometimes overcharging. https://www.theindiaforum.in/amp/article/systemic-gaps-india-s-social-protection-delivery-architecture (Aug 2021, old)
- **Relevance:** CSCs are both a *destination* for Haq Saathi's action slip and a potential *assisted channel*.

### 1.2 Non-government, civil-society, and startup players

#### Haqdarshak
- **Org:** Haqdarshak Empowerment Solutions (for-profit, founded 2015). Model is B2B2C: free to citizens, paid by corporates, governments and CSR. https://frontiertech.niti.gov.in/story/a-revolution-for-indias-welfare-how-ai-is-helping-families-access-public-schemes/ (upd. 24 Mar 2026)
- **Does:** Matches users to 5,000+ schemes, lists documents, logs and tracks grievances ("conversational grievance logging"), and offers the Yojana Card. About 52,000 trained agents (36,000 women). https://www.haqdarshak.com
- **Voice:** voice and text benefits discovery in 14+ languages. https://www.haqdarshak.com ; https://frontiertech.niti.gov.in/story/voice-powered-ai-search-engine-helps-families-access-welfare-schemes-instantly/ (upd. 20 Aug 2026)
- **Scale:** 7.6M to 9.3M families (figures differ by page). Rs 18,800 to 19,000 cr of benefits unlocked.
- **Limitation vs Haq Saathi:** Focused on *discovery and application*. Stuck-payment diagnosis is **not mentioned**. The 2026 NITI page says nothing about payment disbursement failures.
- **Status:** Deployed at scale. **Biggest potential partner or competitor.**

#### LibTech India
- Search results show its research on NREGA wage rejections and Aadhaar-based payment problems, e.g. "Length of the Last Mile" https://ruralindiaonline.org/en/library/resource/length-of-the-last-mile-delays-and-hurdles-in-nrega-wage-payments/ **(headline only)** and a NewsClick report on about Rs 5,000 cr of rejected NREGA payments https://www.newsclick.in/node/31445 **(headline only)**.
- **A citizen-facing voice or diagnostic tool by LibTech: not verified.** Treat as a research and advocacy ally (a possible data source for failure taxonomies), not a product competitor.

#### Gram Vaani / Mobile Vaani: the closest *historical* analogue
- IVR voice-mail complaints platform. Moderated grievances go to local volunteers, who resolve them with officials. Proposed querying scheme MIS by Aadhaar for "error-linked guidance" and piloted TTS of ration and cash-transfer eligibility. About 100K monthly users in 25 districts (circa 2020). https://solve.mit.edu/solutions/35346
- Documented failure patterns: wrong Aadhaar-bank links, misspelt names, age mismatches hitting pensions. https://www.theindiaforum.in/amp/article/systemic-gaps-india-s-social-protection-delivery-architecture (10 Aug 2021)
- 2026: Gram Vaani ran "Riya", a Sarvam voice agent on sexual and mental health (Listen at Scale programme, Jan–Feb 2026, 2.5K users). https://www.sarvam.ai/stories/ekstep
- **Limitation:** Human-volunteer-heavy and limited geography. Current scale of grievance work: **not verified**.

#### Jugalbandi (Microsoft + AI4Bharat + OpenNyAI)
- WhatsApp GenAI bot. Voice in and out via AI4Bharat ASR/TTS. 10 languages, 171 programmes. Piloted in Biwan, Haryana (Apr 2023). It is not connected to government systems. A farmer asked why his payments stopped; the answer was not reported. https://news.microsoft.com/source/asia/features/with-help-from-next-generation-ai-indian-villagers-gain-easier-access-to-government-services/ (23 May 2023)
- **2025–26 status: not verified.** It looks like a pilot or reference stack, not a deployed DBT tool.

#### myScheme chatbot (Bhashini-linked)
- 4,700+ schemes. Voice-enabled AI chatbot in **Hindi and English** only, with more planned. Content in 15 languages. It redirects users to department sites; application and payment tracking are not mentioned. https://www.myscheme.gov.in/faqs
- **Status:** deployed. Discovery only.

#### Bhashini VoicERA (Feb 2026)
- Open-source end-to-end voice stack (ASR, TTS, telephony) from MeitY with EkStep, IIIT-B and AI4Bharat. Departments "can now deploy" helplines; no specific live helpline is named. https://www.angelone.in/news/economy/voicera-on-bhashini-govt-services-helpline-will-now-speak-in-your-language (19 Feb 2026)
- **Relevance:** This is infrastructure Haq Saathi could build on. It also lowers barriers for government to build a similar bot.

#### Sarvam-built government voice agents
- NHA used Samvaad outbound voice agents to promote Ayushman Vay Vandana in 5 languages: 1.4M citizens reached in 6 days. https://www.sarvam.ai/stories/nha (11 Feb 2026)
- UIDAI agents (Jeevan Pramaan onboarding, fraud alerts, age verification) — see 1.1F.
- **Tamil Nadu (planned):** a "unified AI-powered citizen helpline" for welfare, plus voice apps for tribal areas on entitlements and grievances. https://www.sarvam.ai/blogs/partnerships-with-indian-states (9 Feb 2026). **This is the most direct future government competitor in one state. Live status not verified.**
- Maharashtra approved Rs 11.26 cr for Sarvam across government. https://yourstory.com/ai-story/maharashtra-approves-rs-11-26-crore-sarvam-ai-rollout **(headline only)**

#### Gnani.ai (government)
- Madhya Pradesh is "exploring" voice AI for citizen services. Early talks only; no pilot. https://analyticsindiamag.com/ai-news/madhya-pradesh-explores-ai-driven-governance-solutions-with-gnaniai (17 Jun 2026)

#### JanAI Technology, "JanAI Asha" (new, 2026)
- Voice-first assistant reachable by phone call, covering social-security benefits, schemes, jobs and finance, delivered via "JanAI Cafes". Live in 9 cafes (Mysuru, Prayagraj); targets 100K citizens by Mar 2027. https://yourstory.com/2026/09/janai-technology-ai-100-million-bharat-households (Sep 2026, per URL)
- **Stuck-payment diagnosis: not verified.** Early-stage, but an assisted voice welfare model.

#### Hackathon and prototype projects (judges may have seen these)
- **HaqSetu** (USAII Global AI Hackathon 2026, Jun 2026): a Hindi/English web app. Covers 11 schemes incl. NSAP and PM-KISAN. "Rejection check" flags name mismatch, Aadhaar not linked, bad IFSC; outputs a printable action plan. Read-aloud only, no voice input found. **Closest conceptual overlap with Haq Saathi.** https://devpost.com/software/haqsetu
- **Haqdar** (Anthropic Hackathon @ IIT Delhi, Apr 2026): Hindi voice or typed input, scheme discovery over 1,941 myScheme schemes. No payment diagnosis. https://devpost.com/software/haqdar
- **JanSahayak AI** (Google Gen AI Academy, 2026): text scheme matcher in English, Hindi and Bengali. https://dev.to/arixenx/meet-jansahayak-ai-your-personal-guide-to-indian-government-schemes-2jjj
- **IndiaAI AIKosh use-case listing** "AI-Powered Conversational Agents for Rural E-Governance": a concept for voice welfare help with pensions and MNREGA. No deployment. https://aikosh.indiaai.gov.in/home/use-cases/details/ai_powered_conversational_agents_for_rural_e_governance.html

### 1.3 Capability matrix (verified features only; "?" = not verified)

| Solution | Voice in | Voice out | Regional langs | Reads user's own record | Explains *cause* across PM-KISAN + PFMS + NPCI + DLC | Tells which office / what to carry | Printable/shareable action slip | Covers NSAP / informal | Feature phone / IVR |
|---|---|---|---|---|---|---|---|---|---|
| Kisan e-Mitra | Yes | ? | 11 | Yes (PM-KISAN) | Partial (PM-KISAN flags only) | ? | No | No | No |
| Bharat-VISTAAR / 155261 | Yes | Yes (phone) | Hindi, English (Ph I) | ? | ? | ? | No | No | Yes |
| PM-KISAN KYS / app | No | No | ? | Yes | Flags only | No | No | No | No |
| PFMS tracker | No | No | ? | Yes | Raw strings only | No | No | Yes (any DBT) | No |
| NPCI BASE / UIDAI / USSD | No | No | ? | Yes (seeding) | Seeding only | No | No | Yes | USSD only |
| Samadhan Didi (CPGRAMS) | Yes | ? | Up to 22 (claimed) | No | No | No (files complaint) | No | Yes | ? |
| Haqdarshak | Yes | ? | 14+ | Via agents | ? | Yes (agents) | ? | Yes | Via agents |
| myScheme chatbot | Yes | ? | Hindi, English | No | No | No | No | Discovery | No |
| Mobile Vaani | Yes (IVR) | Yes | Mainly Hindi | Via volunteers | Via volunteers | Via volunteers | No | Yes | Yes |
| HaqSetu (prototype) | No | Read-aloud | Hindi, English | Self-reported | Document checks | Yes | Yes | Yes | No |

### 1.4 Verdict

**Classification: C — "exists but major limitations"**, for PM-KISAN farmers.
**It is closer to B — "partial" — for NSAP pensioners and informal workers.**

Why not D: no source shows any deployed product that, by voice in a regional language:
1. reads a beneficiary's status across systems (PM-KISAN flags, PFMS rejection string, NPCI mapper, life certificate);
2. explains in plain dialect *why* the money is stuck; and
3. hands over a bilingual, office-specific action slip.

Kisan e-Mitra comes closest. But it is PM-KISAN-only and lives inside the website and app. Voice output and causal "what to do and where" guidance are not verified. Bharat-VISTAAR's phone line is Hindi and English, advisory-first, and per-user payment diagnosis is not verified.

Why not A or B for PM-KISAN: two government AI channels serve this exact user base at scale. One has 95 lakh+ queries; the other is on the official 155261 number. Judges will ask "isn't this Kisan e-Mitra?", so the team needs a sharp answer.

**Precise remaining gap:**
1. **Cross-scheme DBT failure decoder.** Nothing found turns PFMS strings ("UID is Disable for DBT", "Validation Pending…") or NPCI "Inactive" results into a cause, a fix, the office, and the documents, in the user's language. This is especially true for **NSAP pensioners**, where no voice tool was found at all.
2. **Voice out for low-literacy and feature-phone users**, beyond Hindi and English on a phone line.
3. **Action artefact.** No incumbent produces a bilingual slip the bank, CSC or BAO clerk can act on. Examples: "Please seed Aadhaar for DBT via NPCI mandate form; re-KYC; account no. ___". Samadhan Didi files a grievance; it does not prepare the citizen for the counter.
4. **Assisted mode.** Kin, BC agents, ASHAs or VLEs could run the assistant *for* an elderly pensioner. Biometric and digital exclusion of the elderly is well documented (ThePrint, Newsgram, PolicyEdge).

**What would make Haq Saathi meaningfully different (recommendations):**
- **Position as a complement:** "the layer after Kisan e-Mitra/PFMS says *No* or *Rejected*". Route PM-KISAN users to e-Mitra or 155261 where they suffice.
- **Lead with pensioners (NSAP/IGNOAPS, widow and disability)** and multi-scheme households. This is the clearest white space.
- **Accept the status as the user can get it:** the user speaks the portal message, reads an SMS, or shares a screenshot of the PFMS or PM-KISAN status. Then map it to a curated failure taxonomy (PFMS strings plus PM-KISAN flags plus NPCI states). No public API for PM-KISAN, PFMS or NPCI was verified, so **do not promise live government-data lookups** in the demo.
- **The bilingual slip** (regional language plus English), with a named form (NPCI seeding/DBT mandate, DLC, name correction), the office, a document checklist, and a CPGRAMS-ready draft as escalation.
- **Build on Bhashini/VoicERA or Sarvam/AI4Bharat models.** Say so explicitly to show feasibility.
- **Differentiate from HaqSetu-type prototypes** with voice-first input, dialect output, pension focus, and an assisted/IVR channel.
- **Risk to flag:** Tamil Nadu's planned Sarvam welfare helpline and future Kisan e-Mitra upgrades could close the gap. A durable edge would come from NGO, CSC or BC partnerships (e.g. Haqdarshak agents, Mobile Vaani volunteers).

---

## PART 2 — Voice AI landscape for Bharat (by theme)

### 2.1 Horizontal voice platforms and models

| Product | One-line | Users / customers | Voice | Languages | Status | URL (date) |
|---|---|---|---|---|---|---|
| Sarvam Samvaad | Enterprise and government voice/chat agent platform (bookings, payment follow-ups) | NHA, UIDAI (see Part 1) | Yes: phone, WhatsApp, web, app | 11 | Launched 18 Feb 2026 | https://www.latestly.com/technology/sarvam-ai-launches-samvaad-conversational-platform-at-india-ai-impact-summit-2026-aiming-to-localise-generative-ai-for-indian-businesses-7319225.html |
| Sarvam Bulbul v3 (TTS), Saaras v3 (STT) | Indic TTS and STT models | API | Yes | Not verified | Bulbul v3 Feb 2026 **(headline only)**; per Navana's comparison, Bulbul v3 is Rs 30 per 10K chars | https://yourstory.com/ai-story/sarvam-ai-bulbul-v3 ; https://business-standard.com/technology/tech-news/saaras-v3-beats-gemini-gpt-4o-on-indian-speech-benchmarks-says-sarvam-ai-126021200384_1.html |
| Sarvam "Saarika" | Named in the brief | — | — | — | **not verified** this cycle | — |
| Gnani.ai Inya VoiceOS / Vachana STT | 5B-parameter voice-to-voice model ("research preview"); Indic STT | No customers named | Yes | 15+ | Feb 2026 | https://www.digit.in/news/general/india-ai-impact-summit-2026-gnaniai-unveils-indias-first-5b-voice-to-voice-ai-model-inya-voiceos.html ; https://www.businesstoday.in/tech-today/news/story/gnaniai-launches-multilingual-speech-model-vachana-stt-as-india-pushes-sovereign-ai-516737-2026-02-18 |
| Reverie IndoCord | No-code GenAI voice and chat agent builder | "Governments & Enterprises" (none named) | ASR, TTS, NMT | Claims all 22 | Live (undated page) | https://reverieinc.com/products/indocord/ |
| CoRover BharatGPT | GenAI platform; MeitY picked CoRover for the unified government agentic AI platform, DigiLocker first | Government | Not verified in that article | Not verified | Contract awarded (10 Oct 2026) | https://www.newsbytesapp.com/news/science/meity-chooses-corover-for-government-s-unified-ai-platform/story |
| Bhashini VoicERA | Open-source voice stack for government helplines | Government departments | Yes, telephony | "700+ dialects" **(headline only)** | Launched Feb 2026 | https://www.digit.in/features/general/what-is-voicera-multilingual-voice-infrastructure-for-700-dialects-unveiled-at-india-ai-impact-summit-2026.html |
| Bhashini Kumbh SahAIyak | Multilingual chatbot for Maha Kumbh visitors | Pilgrims | Voice and text translation | Not verified | Jan 2025 **(headline only)** | https://theprint.in/economy/meity-leveraging-bhashini-and-sahaiyak-ai-powered-multilingual-chatbot-to-assist-visitors-at-maha-kumbh-2025/2448530 |
| AI4Bharat IndicConformer | Open ASR (MIT), 22 languages; newer Indic-Transcribe covers 25 | Developers | ASR | 22 to 25 | Released | https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual |
| Navana.ai Bodhi TTS/STT | Low-cost Indic TTS (Rs 12 per 10K chars) and STT | Bajaj Finserv, Ujjivan SFB, Jana SFB | Yes | 10 | Launched 25 Sep 2026 | https://india.entrepreneur.com/business-news/navana-ai-launches-bodhi-tts-in-10-indian-languages |
| ElevenLabs India ecosystem | Agents used by Cars24, Razorpay, Unacademy, Apna, Skit, Ori, Awaaz De, Nurix and others | — | Yes | Hindi, Tamil, Bengali, Marathi, Hinglish | Live (7 Nov 2025); India Rs revenue goal **(headline only)** | https://elevenlabs.io/blog/powering-indian-voice-agent-infrastructure |
| Smallest.ai, Oriserve, YuVerse | Low-latency TTS; BFSI voice agents; conversational commerce | Enterprise | Yes | Not verified | Live | https://inc42.com/features/india-talks-the-ai-walk (14 Jan 2026) |
| Haptik / Jio Haptik | Built MyGov Corona Helpdesk and Maharashtra "Aaple Sarkar" bots; WhatsApp agents for SMBs from Rs 10K | Government, SMBs | Not verified | Not verified | Live | https://www.haptik.ai/resources/case-study/govt-of-india ; https://yourstory.com/2025/09/jios-haptik-rs-10000-whatsapp-ai-agents-small-businesses **(headline only)** |
| Wispr Flow | AI dictation; India is its #2 market; launched Hinglish; more Indian languages planned within 12 months; India plan Rs 320/month | Knowledge workers | Dictation | English and Hinglish | Live (9 May 2026) | https://techcrunch.com/2026/05/09/voice-ai-in-india-is-hard-wispr-flow-is-betting-on-it-anyway/ |

### 2.2 Civic services and everyday access
Covered in Part 1: Kisan e-Mitra, Bharat-VISTAAR, Samadhan Didi, myScheme chatbot, Haqdarshak, Jugalbandi, Mobile Vaani, UIDAI-Sarvam, JanAI Asha, Tamil Nadu helpline (planned).
- **Gujarat x Meta:** WhatsApp citizen services, 26 May 2026. https://www.businesstoday.in/technology/news/story/gujarat-govt-taps-meta-for-ai-led-governance-push-digital-citizen-services-on-whatsapp-533293-2026-05-26 **(headline only)**
- **Jan Samarth:** credit-linked scheme portal, 15 schemes, about 41 lakh applications, 8 languages. No voice mentioned. https://www.constructionworld.in/amp/policy-updates-and-economic-news/jansamarth-portal-processes-over-four-million-applications/89342 (3 Apr 2026)
- **"Seva"** (as named in the brief): not identified or verified.

### 2.3 Livelihoods, small business, agriculture, payments

| Product | One-line | Users | Voice | Languages | Status | URL (date) |
|---|---|---|---|---|---|---|
| Digital Green FarmerChat (V2) | GenAI farm advisor with text, voice and photo queries | About 3M farmers in 6 countries | Yes ("voice is king" in testing) | 10+ | Live (9 Jul 2026) | https://www.digitalgreen.org/insights/v2-launch-performance |
| KissanAI Dhenu2 | Agri LLMs (8B/3B/1B) plus developer platform | 100K+ farmer conversations | Not mentioned | Dhenu 1: English, Hindi, Hinglish | Released Oct 2024 | https://analyticsindiamag.com/ai-news-updates/kissanai-launches-dhenu2-ai-to-empower-farmers-with-real-world-insights/ |
| National Pest Surveillance System | AI pest detection from photos | 10K+ extension workers | No | — | Live (PIB 22 Jul 2025) | https://pib.gov.in/PressReleasePage.aspx?PRID=2146922 |
| Wadhwani AI agriculture ("Krishi") | Specific products and voice **not verified** | — | — | — | — | https://www.wadhwaniai.org/impact/agriculture/ |
| Tamil Nadu Vivasaya Nanban (Sarvam) | 24x7 farm advisory for 79 lakh households | — | Not verified | Tamil (presumed, not verified) | Announced Feb 2026 | https://www.sarvam.ai/blogs/partnerships-with-indian-states |
| Vahan | Voice-first AI recruiter for blue-collar jobs (phone and chat) | 500K+ placed per year | Yes | "Multilingual" (unnamed) | Live (5 May 2026) | https://frontiertech.niti.gov.in/story/voice-ai-at-scale-powering-half-a-million-jobs-a-year-in-india/ |
| Apna + BlueMachines | AI mock-interview voice agents; Apna's AI calling agent for employers | 1.5M+ interviews, 7.5M+ minutes | Yes | Indian English, Hindi, code-mixed | Live (7 Nov 2025) | https://elevenlabs.io/blog/apna-interview-agents |
| Hello Ujjivan (Navana) | Voice-bot banking app (EMIs, statements, FDs) | Ujjivan SFB customers | Yes | 9 | Live (1 May 2025) | https://theprint.in/ground-reports/voice-based-banking-for-low-literate-indians/2610584/ |
| Bhashini x NPCI voice UPI | Call a number from a feature phone and pay by voice; PIN entered as text | — | Yes | Hindi, English, Telugu (target 22) | Live (May 2025) | same ThePrint |
| NPCI Hello! UPI | Conversational/voice UPI in apps, on telecom calls and IoT | Partner list not visible | Yes | "Regional languages" (unnamed) | Live (launched Sep 2023) | https://npci.org.in/what-we-do/hello-upi/product-overview |
| UPI 123PAY | Feature-phone UPI (IVR and others) | — | IVR | Not verified | Live; field study shows OTP and IVR friction and a trust gap with the 10-digit IVR number | https://www.3ieimpact.org/blogs/digital-financial-inclusion-through-upi-insights-community-driven-initiative (23 Feb 2026) |
| NPCI agentic payments | UPI inside ChatGPT (Razorpay pilot Oct 2025); Anthropic shopping pilot Feb 2026 | Pilot | Chat | — | Pilot | https://techcrunch.com/2025/10/09/india-pilots-ai-chatbot-led-e-commerce-with-chatgpt-gemini-claude-in-the-mix ; https://www.businesstoday.in/technology/news/story/npci-anthropic-test-ai-driven-shopping-pilot-using-upi-payments-516761-2026-02-18 **(headline only)** |
| Paytm AI Soundbox | Merchant soundbox with voice AI assistant and business insights | SMB merchants | Yes | 11 | Launched 7 Oct 2025 | https://paytm.com/blog/artificial-intelligence/paytm-launches-indias-first-ai-soundbox-for-payments/ |
| PhonePe SmartSpeaker | Payment-alert speaker; 4G and multilingual update May 2025 | 4M+ devices (2023) **(headline only)** | Alerts | "Multilingual" | Live | https://www.indiatvnews.com/technology/news/phonepe-speaker-now-smarter-with-4g-long-battery-and-multilingual-support-all-you-need-to-know-real-time-upi-alerts-2025-05-12-989899 |
| Khatabook / OkCredit / Vyapar | Digital ledger and billing for MSMEs | — | **Voice features not verified** (Inc42 2026 voice roundup does not mention them) | — | — | https://inc42.com/features/india-talks-the-ai-walk |
| JanAI Asha | Voice assistant for schemes, jobs, finance via cafes | Early | Yes | Unnamed | 9 cafes (Sep 2026) | https://yourstory.com/2026/09/janai-technology-ai-100-million-bharat-households |

### 2.4 Healthcare

| Product | One-line | Users | Voice | Languages | Status | URL (date) |
|---|---|---|---|---|---|---|
| ARMMAN Kilkari | Maternal and child health IVR calls plus WhatsApp (Kilkari 2.0) with MoHFW | About 78M women | IVR | 11 | Implemented 2019 to Jul 2026; **current status unclear** | https://armman.org/kilkari/ |
| ARMMAN mMitra | Maternal voice messaging | Details **not verified** | — | — | — | https://www.armman.org/mmitra/ |
| Khushi Baby | CHIP health data platform; **Sangam AI** call centre (calls in caller's language, escalates to humans); ASHABot on WhatsApp | 85K+ health workers; ASHABot used by 3K+ ASHAs | Sangam: yes; ASHABot: not mentioned | Not verified | Sangam in testing; ASHABot live in Rajasthan (Sep 2025) | https://www.khushibaby.org ; https://www.newsbytesapp.com/news/science/ai-chatbot-on-whatsapp-is-helping-rural-healthcare-workers/tldr |
| Wadhwani AI Cough Against TB | Cough-sound TB screening app (works offline) | 289,777 screened in 17 states | Audio analysis | — | Live since Mar 2023 | https://www.wadhwaniai.org/programs/cough-against-tb |
| EkaCare EkaScribe / NHA Voice Scribe | Ambient scribe producing FHIR notes; chosen by NHA for public facilities | Doctors | Yes | 15+ incl. code-mixed | NHA selection announced 11 Nov 2026; go-live **not stated** | https://analyticsindiamag.com/ai-news/nha-selects-ekacare-for-ai-voice-scribe-in-public-health-facilities |
| Augnito (Spectra, Omni AI Scribe) | Voice and ambient clinical documentation | 500+ hospitals, 15K+ clinicians (Apollo, Max, etc.) | Yes | Omni: 37+ incl. regional | Live (Dec 2024 interview) | https://indiamedtoday.com/medical-voice-ai-solutions-are-redefining-emr-usability-rustom-lawyer-co-founder-augnito/ |
| Tele-MANAS (14416) | National tele-mental-health helpline | 23.8 lakh+ calls to Mar 2025 | Human counsellors; **no AI mentioned** | Up to 20 | Live | https://www.lokmattimes.com/national/tele-manas-mental-health-helpline-handles-over-238-lakh-calls-since-2022-prataprao-jadhav/amp (25 Jul 2025) |
| eSanjeevani | National telemedicine with AI clinical decision support | 50 crore+ consultations (15 Sep 2026) | **No voice AI mentioned** | 15 | Live | https://indianmasterminds.com/news/esanjeevani-50-crore-teleconsultations-ai-specialist-care-239767/ |
| NHA x Sarvam | Outbound scheme-awareness voice agents | 1.4M reached | Yes | 5 | Campaign (Feb 2026) | https://www.sarvam.ai/stories/nha |
| Gram Vaani "Riya" (Sarvam) | Private voice agent for sexual and mental wellness | 2.5K users | Yes | Not listed | Pilot (Jan–Feb 2026) | https://www.sarvam.ai/stories/ekstep |

### 2.5 Inclusive education

| Product | One-line | Users | Voice | Languages | Status | URL (date) |
|---|---|---|---|---|---|---|
| Wadhwani AI Oral Reading Fluency ("Vaachan Samiksha") | ASR-based reading assessment via the teacher's phone | 12.5M students, 100K schools (Rajasthan, Gujarat) | Yes | Gujarati, Hindi, English | Live; 6+ more states planned | https://www.wadhwaniai.org/impact/education-solutions/oral-reading-fluency/ (upd. 3 Nov 2026) |
| Google Read Along | Free reading tutor that listens to the child; offline | Partners include UP and Telangana governments | Yes | Reading languages not listed on page | Live | https://readalong.google/intl/en_in/fln |
| Rocket Learning "Appu" | Voice-first GenAI tutor for ages 3–6 | Pilot with thousands of children; target 50M families by 2030 | Yes | Hindi (about 20 planned) | Pilot (Mar 2025) | https://blog.google/intl/en-in/transforming-early-childhood-education-with-appu-the-genai-powered-learning-companion/ |
| Apna AI interviews | Voice mock interviews (skilling) | 1.5M+ | Yes | English, Hindi | Live | https://elevenlabs.io/blog/apna-interview-agents |

---

## 2.6 White spaces (where voice-first is missing or weak), with evidence

**Civic services / welfare**
1. **DBT failure diagnosis and remedy for pensioners and multi-scheme households.** No voice tool found. PFMS shows raw English strings, the NSAP portal has no verified status feature, and Odisha and Rajasthan reports describe repeated office visits (Part 1 sources).
2. **"Counter-ready" artefacts.** Incumbents answer or file complaints; none generates a slip for the bank or CSC clerk (Part 1.3 matrix).
3. **Grievance follow-through.** CPGRAMS pendency rose 24% (Outlook Money, Aug 2026). Samadhan Didi files complaints but does not track or chase them (not verified otherwise).

**Healthcare**
4. **AI voice inside national helplines.** Tele-MANAS and eSanjeevani coverage mentions no voice AI (sources in 2.4). Patient-side voice triage or follow-up in government telehealth is weak; Khushi Baby's Sangam is only in testing.
5. **Ambient scribes for public primary care.** NHA picked EkaCare in Nov 2026, but no go-live date is given. Augnito targets private hospitals. Scribes at the PHC or ASHA level in dialects are not yet deployed.

**Inclusive education**
6. **Oral reading assessment beyond 2 states and 3 languages.** Wadhwani ORF is in Rajasthan and Gujarat only. Appu is Hindi-only and in pilot.
7. **Voice help for parents navigating scholarships and school entitlements.** Not found as a dedicated voice product (myScheme chatbot is Hindi/English discovery only).

**Livelihoods and small business**
8. **Voice bookkeeping for micro-merchants in regional languages.** Khatabook, OkCredit and Vyapar voice features are not verified. Paytm's AI Soundbox is new (Oct 2025) and merchant-analytics-focused.
9. **Voice for credit-linked schemes.** Jan Samarth has 8 languages and no voice (Apr 2026).
10. **Farmer advisory outside Hindi and English on phone.** Bharat-VISTAAR Phase I is Hindi and English only; regional rollout is not verified.

**Everyday access / payments**
11. **Feature-phone voice payments.** Bhashini voice UPI supports 3 languages, and UPI 123PAY users hit OTP and IVR trust friction (ThePrint May 2025; 3ie Feb 2026).
12. **Code-mixed, dialect and noisy-environment robustness** is still cited as an unsolved industry problem (Inc42, Jan 2026; TechCrunch on Wispr Flow, May 2026).

**Crowded areas (avoid building a generic version):** scheme discovery chatbots (Haqdarshak, myScheme, Jugalbandi, many hackathon clones), farm advisory bots (FarmerChat, Bharat-VISTAAR, Kisan e-Mitra), BFSI collections voice agents (Navana, Ori, Skit, Awaaz De), recruitment voice agents (Vahan, Apna), and enterprise voice-agent platforms (Sarvam, Gnani, Reverie, CoRover).

---
### Items explicitly not verified this pass
- Kisan e-Mitra voice output, and whether it explains failure causes or remedies
- Kisan e-Mitra independent user reviews
- Bharat-VISTAAR per-user PM-KISAN payment lookup, regional language rollout, and usage
- UMANG voice
- NSAP portal status feature
- LibTech citizen tool
- Jugalbandi 2025–26 status
- Sarvam "Saarika"
- Khatabook, OkCredit and Vyapar voice
- mMitra details
- Wadhwani "Krishi" product
- "Seva"
- IFSC-after-merger as a measured DBT failure cause
- The KCC number 1800-180-1551 (not re-checked)
- Public APIs for PM-KISAN, PFMS or NPCI status
