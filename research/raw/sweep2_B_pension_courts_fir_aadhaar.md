# Sweep 2-B: State pension life certificates, court case status, FIR status, Aadhaar update failures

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
