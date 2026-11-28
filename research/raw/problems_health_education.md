# Problem discovery: Healthcare access and Inclusive education (voice-first, India)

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
