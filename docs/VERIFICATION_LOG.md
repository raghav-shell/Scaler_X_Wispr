# VERIFICATION_LOG.md — evidence behind every `verified` flag

Owner: knowledge-curator. One row per check. A `verified` flag changes only on evidence logged here, never from memory.
"Confirmed" lists only what the opened source says (quoted where possible). Web checks cannot replace the human checks in docs/04 §4: calling helplines, a bank officer reading `ask_en`, a bank officer looking at the printed consent form.

## Pass 1: 29 Nov 2026 (knowledge-curator, web only)

### Sources opened

| Source | URL opened | Result |
|---|---|---|
| S_PFMS | https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf | Opened (PDF, created 2024-03-11) and extracted the text. The rows are quoted below. |
| S_RBI | https://rbi.org.in/Scripts/NotificationUser.aspx?Id=12750&Mode=0 | Opened. The docs/04 PDF link now redirects to the RBI home page, so `sources.yaml` points to the notification page. Ref: RBI/2024-25/91, DoS.CO.PPG.SEC.12/11.01.005/2024-25, 2 Dec 2024. |
| S_I4I | https://www.ideasforindia.in/…/consent-to-nothing-aadhaar-based-payment-systems-in-welfare.html | Opened (first 100k characters). |
| S_PRINT_RAJ | https://theprint.in/ground-reports/…/2347032 | Opened (8 Nov 2024). |
| S_101_ODISHA | https://101reporters.com/…/Odishas_pension_disruption_leaves_elderly_beneficiaries_in_limbo | Opened (9 Sep 2026). |
| S_LPG_PRINT | https://theprint.in/economy/lpg-subsidy-aadhaar-biometric-authentication-mandatory-for-subsidised-refills-from-oct-1/3047670/ | Opened (19 Sep 2026). |
| S_LPG_GR | https://www.goodreturns.in/lw/wealth/companies/lpg-ekyc-deadline-passed-…-1528809.html | Found and opened (17 Aug 2026). URL added. |
| S_LPG_SHRIRAM | https://www.shriramfinance.in/articles/bbps/2026/how-to-check-your-bharat-gas-subsidy-status | Found and opened (29 May 2026). URL added. |
| S_LPG_PATRIKA | https://www.patrika.com/en/dhamtari-news/chhattisgarh-lpg-ekyc-not-done-gas-connection-locked-dhamtari-20954892 | Found and opened (3 Oct 2026). URL added. |
| S_RTIWIKI | https://righttoinformation.wiki/check-status/nsap-payment-stuck | Found and opened (updated 7 Nov 2026). Third-party and user-edited. URL added. |
| S_BANK_FORMS | https://www.indusind.com/…/consent-form-aadhaar-seeding.pdf | Opened (1-page PDF). The Indian Bank link returned an HTML page, not the form. |
| S_PMK_EKYC_NOTE (new) | https://pmkisan.gov.in/Documents/Note-on-Modes-and-processes-of-ekyc-13th-Nov-English.pdf | Opened (official MoA&FW note). Added as a source. |
| S_NPCI_FAQ | https://npci.org.in/what-we-do/nach/faqs/customers | **Not readable.** The page renders by JavaScript (WebFetch saw only the title); curl got HTTP 403. The APB FAQ PDF also returned 403. **Not verified today.** |
| S_LS_PMK | https://eparlib.sansad.in/bitstream/123456789/2994453/1/AU2707_9wqkqP.pdf | **Not reachable** (connection refused / timeout, tried twice). **Not verified today.** |
| S_WIRE_BIO | https://thewire.in/rights/no-match-rajasthans-push-for-facial-authentication-on-pensioners-leaves-many-behind | Found by search, but the article body did not load (WebFetch got the headline only; the Pulitzer mirror returned 403). **The 69.11% / 76.27% figures are not re-confirmed.** |
| S_SIH25059 | (none) | Search found the matching title ("Enhancing Student Awareness on difference between Aadhaar linked and … DBT Aadhaar seeded bank account") in a Scribd mirror, without the ID 25059. Not an official page. URL left null. |
| S_LPG_AIR | (none) | No cause cites it. Not checked. |

Newer outage evidence (Odisha): OrissaPOST 10 Nov 2026 (https://www.orissapost.com/?p=906164), Outlook Money 27 Sep 2026, OrissaPOST 29 May 2026 (Kalahandi), Ommcom News 3 Jun 2026. The first three were added to `sources.yaml`.

### Per cause

| Cause | Source checked (date opened) | Confirmed | Still unverified | Flag |
|---|---|---|---|---|
| AADHAAR_NOT_SEEDED_NPCI | S_PFMS (29 Nov) | PFMS: "Aadhaar Number is not seeded in NPCI" / "UID is Disable for DBT" / "UID NEVER ENABLE FOR DBT" / "Aadhaar de-seeded" → "Beneficiary must contact their bank branch for Aadhaar seeding with their bank account and ask the bank to update the same on NPCI mapper." Office (home bank branch) and ask match. Two PFMS strings were added to `status_strings`. IndusInd consent form: "I wish to seed my above indicated A/c with NPCI mapper to enable me to receive Direct Benefit Transfer (DBT)". | NPCI FAQ (Annexure I wording) could not be opened. "Aadhaar Bank Account Seeding Status: No" and "Mapper Status: Inactive" are portal/third-party strings and are not in PFMS. | true (kept) |
| AADHAAR_MAPPED_OTHER_ACCOUNT | S_I4I, S_BANK_FORMS (29 Nov) | I4I: money goes to the account "mapped most recently"; "seeding and mapping are two different processes"; customers "have no way to find out which account has been linked to their Aadhaar". IndusInd form: "I already have an account with ____ (name of Bank) … seeded with NPCI Mapper … I request you to change my NPCI mapping (DBT Benefit Account) to my account with your Bank." This supports the "previous bank" line on the form. S_BANK_FORMS added to the cause. | Whether a bank officer acts on the `ask_en` wording (human check). NPCI FAQ not opened. | false (kept) |
| BANK_KYC_FROZEN | S_RBI, S_PFMS (29 Nov) | RBI: banks must keep DBT/EBT accounts segregated "to facilitate credit of DBTs even if such accounts have become inoperative"; "instances have been observed where the accounts of such beneficiaries have been frozen due to other factors such as pending updation/ periodic updation of KYC"; "the banks may facilitate the process of activation of accounts by taking an empathetic view in such cases"; banks "are, therefore, advised to take necessary steps urgently to bring down the number of inoperative/ frozen accounts … enabling seamless updation of KYC through mobile/internet banking, non-home branches, Video Customer Identification Process". PFMS: "Invalid Account, Validation Pending Since Last 6 Month from Bank" → "Beneficiary must contact their bank branch for KYC update." `ask_en` now cites RBI/2024-25/91 and says what RBI asks banks to do (activate frozen DBT/EBT accounts; enable KYC at non-home branches); it does not claim a prohibition. | Status strings "Account inoperative", "Dormant account" etc. are not PFMS strings (they are plausible bank wording). | true (kept) |
| ACCOUNT_CLOSED_OR_INVALID | S_PFMS (29 Nov) | PFMS: "Account status is closed", "Invalid IFSC Code", "Bank currently inactive & merged with another bank", "Account No does not exist" → "Beneficiary must provide valid bank account to the scheme owner Department". Office (scheme office) matches. Added "merged with another bank". | Per-scheme office names (block social welfare / agriculture office / distributor) are not in PFMS, which only says "scheme owner Department". | true (kept) |
| NAME_DOB_MISMATCH | S_RBI, S_RTIWIKI, S_PRINT_RAJ (29 Nov) | RBI: activation of inoperative accounts is hindered by "inadvertent errors in customer details such as mismatch in name". RTI Wiki (NSAP): a DBT freeze for name mismatch is handled via the NSAP list at the panchayat/ULB, with the DSWO "the correct first stop". ThePrint (Rajasthan): data mismatch → panchayat letter → block verification. | **The sources disagree on the first office.** The cause says "Bank branch first"; for NSAP the RTI Wiki says DSWO and ThePrint says panchayat. The Aadhaar Seva Kendra step has no source in our list. The duplicate status string "Name Mismatch" was removed (case-insensitive match). | **true → false** |
| PEN_LIFE_CERT_NOT_RECORDED | S_RTIWIKI, S_PRINT_RAJ (29 Nov) | RTI Wiki: life certificate not recorded is a root cause; generate Jeevan Pramaan "at a Common Service Centre, a bank branch, or a biometric-equipped post office", then have it recorded at the gram panchayat or DSWO. ThePrint: "Every November, pensioners across India are required to prove they're alive." | The office varies by state. The RTI Wiki adds a recording step at the panchayat/DSWO that the office text doesn't mention. Proposal for a human decision: office en "CSC/e-Mitra, bank or post office (Jeevan Pramaan); then make sure the panchayat/block office records it". Not changed. | false (kept) |
| PEN_BIOMETRIC_FAIL_VERIFICATION | S_PRINT_RAJ (29 Nov); S_WIRE_BIO not readable | ThePrint: "If biometric verification is not possible, citizens can visit the sanctioned authority" (BDO rural / SDM urban), who can receive the OTP. Office matches **for Rajasthan**. | Other states. The 69% / 76% figures in `explain_en` (The Wire body didn't load). Iris as an option is not in either opened source. | false (kept) |
| PEN_MARKED_DEAD_OR_MIGRATED | S_PRINT_RAJ (29 Nov) | ThePrint: those marked dead or out of state "have to physically take their documents to the local panchayat", which "issues a letter to the state social justice department … sent to the block office, which then requires biometric verification". Office and ask match **for Rajasthan**. | Other states. | false (kept) |
| STATE_SIDE_BLOCK | S_101_ODISHA (29 Nov) | "Between April and June 2026, pension payments under NSAP were disrupted across the state"; the state blamed "technical and software-related problems … integration of the SNA-SPARSH platform". This supports the systemic mechanism. `explain_en` was corrected from "treasury-software" to "DBT payment-platform integration, SNA-SPARSH/IFMS". `ask_en` `{since}` template removed (see Wording changes). | The escalation office (DSWO / CPGRAMS) is not named by 101Reporters. The RTI Wiki names the DSWO as the NSAP grievance office, and CPGRAMS is in `helplines.yaml` (verified). | true (kept) |
| LPG_NOT_AUTHENTICATED | S_LPG_PRINT (29 Nov) | "Domestic LPG consumers will have to complete biometric Aadhaar authentication to book refills"; unauthenticated consumers "will still be able to receive LPG, but at the applicable market price without subsidy"; authenticate "during LPG delivery, at their distributor's showroom" or via "IndianOil ONE for Indane, HelloBPCL for Bharatgas and HP PAY for HP Gas". The office was updated to add "at refill delivery" and the correct app names. | The article does not say "face" authentication (the explain line says thumb or face; GoodReturns mentions the AadhaarFaceRD app). | true (kept) |
| LPG_AUTH_FAILING | S_LPG_GR (29 Nov) | Failure modes: app "crashing, freezing", "failed face scans, server errors and Aadhaar authentication issues", check that the "registered mobile number is active"; remedy: visit the distributor for "offline biometric Aadhaar authentication", or the delivery person, who "may have mobile biometric devices". | Iris is not mentioned by GoodReturns (only by Patrika, for Dhamtari). | false (kept) |
| LPG_SUBSIDY_NOT_CREDITED | S_LPG_SHRIRAM (29 Nov) | "Three links need to be intact"; "Your Aadhaar must be seeded to your Bharat Gas account"; "mapped to an active bank account"; MyLPG.in with "your 17-digit LPG ID"; fix linking "at your distributor's end"; if the portal shows a credit but the bank doesn't, "the issue sits with the bank". Office (distributor, then bank) and ask match. | The article is Bharat Gas-specific (its helpline is 1800-22-4344, not ours). | true (kept) |
| LPG_CONNECTION_LOCKED | S_LPG_PATRIKA (29 Nov) | "more than 18,000 domestic LPG connections" software-locked in Dhamtari for not completing biometric authentication; unlock by biometric (fingerprint or iris) at the gas agency; "reactivated automatically on the portal within 24 to 48 hours". | Local to Chhattisgarh; not universal. | false (kept) |
| PMK_EKYC_PENDING | S_PMK_EKYC_NOTE (29 Nov); S_LS_PMK not reachable | Official note: three modes: "(i) OTP Based e-KYC (available on PM-KISAN Portal and Mobile App) (ii) Biometric based e-KYC (available at Common Service Centres (CSCs) and State Seva Kendra (SSKs)) (iii) Face authentication-based e-KYC (available on PM KISAN Mobile app)". The office was updated to list all three. S_PMK_EKYC_NOTE added. | Lok Sabha AU2707 not re-opened. | true (kept) |
| PMK_LAND_SEEDING_PENDING | S_LS_PMK not reachable; S_PMK_PORTAL not opened | Nothing opened today. Search snippets of parliamentary answers say land seeding is mandatory. | **Office (tehsil/patwari or agriculture office) has no official source**; only third-party guides say Tehsildar/SDM/Patwari. Not re-checked; flag carried from 28 Nov; `last_verified` left at 2026-11-28. | true (carried, not re-checked) |
| SCH_LINKED_NOT_SEEDED | S_I4I, S_PFMS (29 Nov) | I4I: "seeding and mapping are two different processes". PFMS: NPCI mapper update is done at the bank branch. S_I4I added. | The SIH 2025 PS was found only on a mirror (no official page, no ID). Scholarship-specific rule not found on an official page. | false (kept) |
| UNKNOWN_GENERAL_CHECK | S_PFMS, S_RBI (29 Nov) | The three checks (NPCI mapping, KYC freeze, verification recorded) map to PFMS/RBI remedies above. | — | true (kept) |

### Helplines (no flag flipped: docs/04 §2 requires a teammate to call or dial)

| Helpline | Web evidence 29 Nov | Flag |
|---|---|---|
| lpg_helpline 1800-2333-555 | ThePrint/PTI 19 Sep 2026: "The LPG services helpline is 1800 2333 555." GoodReturns: "Indane's toll-free number, 1800-2333-555". This may be Indane-specific; Shriram gives 1800-22-4344 for Bharat Gas. | false. Needs a call. Consider listing it as "Indane". |
| npci_ussd *99*99*1# | Not checked (NPCI page unreadable). | false. Needs dialling. |
| pmkisan_helpline 155261 | Not found on an official page today (third-party only). | true (carried from 28 Nov; not re-checked) |
| elderline, cpgrams, kisan_emitra, up_kalyan_sathi | Not re-checked. | carried |

### Forms

| Form | Evidence | Flag |
|---|---|---|
| npci_seeding_consent | The IndusInd form (S_BANK_FORMS) matches our layout: Branch/Bank header, Account No, Aadhaar No, consent to "seed … with NPCI mapper", the "already have an account with ____ (name of Bank) … change my NPCI mapping" option, and "I hereby authorise the Banking Correspondent / Sarpanch / V.O. / B.D.O. to submit the above consent letter". Its title is "Application for linking/seeding Aadhaar number and receiving DBT benefits into bank account (NPCI mapping)". | false (kept). Needs a bank officer to look at a printout. |

### Outages

| Entry | Evidence | Decision |
|---|---|---|
| OD_NSAP_TREASURY_2026 | 101Reporters (9 Sep 2026): "Between April and June 2026, pension payments under NSAP were disrupted across the state"; cause "integration of the SNA-SPARSH platform"; by publication "over 17.6 lakh" paid. OrissaPOST Kalahandi (29 May 2026): April/May NSAP not credited, "Centre has reportedly revised DBT process from April". Outlook Money (27 Sep 2026): arrears for 20.33 lakh to be cleared "by October". **OrissaPOST (10 Nov 2026):** "issues relating to around 19 lakh beneficiaries have been addressed so far"; "the remaining 1.30 lakh pensioners are yet to receive their money, and this will be resolved within a month"; it attributes the remaining delay to "certain issues relating to e-KYC"; regular payments "on the 15th of every month from December". | **`status: resolved`, `since: "2026-04"`, `last_verified: 2026-11-29`.** The statewide platform failure is reported as largely fixed (about 19 of 20.36 lakh), and the remainder is attributed to individual e-KYC problems, which the normal causes handle. An `active` entry would send every Odisha pensioner to "no bank visit, escalate", which would misdirect most of them. A village where everyone is still unpaid still reaches STATE_SIDE_BLOCK through `others_affected`. **Still unverified:** whether the 15 Nov payment happened; the 1.30 lakh residual; a 28 Oct 2026 Nabarangpur pensioner protest (search snippet only). Re-check before the demo. |

### Wording changes made on 29 Nov (no new cause, office or remedy without a source)
- Hindi jargon removed: SCH_LINKED_NOT_SEEDED (title, explain, ask), PMK_LAND_SEEDING_PENDING (title, ask), DOCS.consent_form, forms.npci_seeding_consent.title_hi. The English lines keep "seeding", "NPCI mapper" and "re-KYC".
- STATE_SIDE_BLOCK.ask_en: removed the `{since}` template, now "…have been stalled for months…" to match the Hindi "महीनों से". The validator now rejects `{…}` in cause text.
- Office refinements (each sourced above): LPG_NOT_AUTHENTICATED, PMK_EKYC_PENDING.
- Status strings: added PFMS strings (AADHAAR_NOT_SEEDED_NPCI ×2, ACCOUNT_CLOSED_OR_INVALID ×1); removed the duplicate "Name Mismatch".

### Still needed (human, docs/04 §4)
- [ ] Call 1800-2333-555 and dial *99*99*1#; flip the flags only after that.
- [ ] A bank/BC person reads every `ask_en`.
- [ ] A bank officer looks at the printed consent form.
- [ ] Open S_NPCI_FAQ and S_LS_PMK from a browser (blocked for automated fetch) and log them here.
- [ ] Confirm the PMK land-seeding office from an official page.
- [ ] Re-check the Odisha status (15 Nov payments) before the demo.

## Kannada text — machine-written, NOT reviewed by a fluent speaker (30 Nov 2026, knowledge-curator, F19)

DECISIONS #65/#66. Claude wrote every `kn` value below as a translation of the existing **Hindi** line, and checked it against the English for meaning. No fact, office, document or remedy was added; the extra detail that exists only in English (RBI circular number, MyLPG.in, the Rajasthan percentages, the OMC app names) was deliberately left out. No `verified` flag or `last_verified` date was changed: the flags are about the facts, and Kannada wording has no evidence behind it yet. Until a fluent speaker signs off below, `kn` slips and forms print the "unverified translation" footer (DECISIONS #66).

**Coverage (validator: missing `kn` = WARN, `{…}` in `kn` = ERROR, ಸೀಡ…/ಮ್ಯಾಪ…/seed/mapper = ERROR, NPCI in `check_kn` = ERROR, `explain_kn` > 2 sentences = WARN):**

| File | Fields with Kannada | Count |
|---|---|---|
| `backend/app/data/causes.yaml` | `title_kn`, `explain_kn`, `office_kn`, `ask_kn`, `check_kn` for all 17 causes (the fallback cause has no check) | 84 |
| `backend/app/data/causes.yaml` DOCS | `kn` for aadhaar, passbook, pension_id, photo, mobile, lpg_book, panchayat_letter, land_doc, consent_form | 9 |
| `backend/app/data/helplines.yaml` | `kn` for all 7 helplines | 7 |
| `backend/app/data/forms.yaml` | `npci_seeding_consent.title_kn` | 1 |
| `backend/app/data/outages.yaml` | `OD_NSAP_TREASURY_2026.summary_kn` | 1 |
| `backend/app/data/prompts.yaml` | `kn:` values belong to dialogue-engineer and are not covered here | — |

**Choices the reviewer should check:**
- "Seeding/linking" is written as **ಜೋಡಣೆ / ಜೋಡಿಸಿ** ("joining"), not ಸೀಡಿಂಗ್. "Active for DBT" is written as **ಚಾಲೂ**. Is that what people and bank staff say in Karnataka, or is ಲಿಂಕ್ more natural?
- Office and document names are kept as in the source, transliterated, and **not** swapped for Karnataka equivalents, because a localised office would be an unsourced office: ಬ್ಲಾಕ್ ಕಚೇರಿ (Block office), BDO/SDM, ತಹಸೀಲ್/ಪಟವಾರಿ (tehsil/patwari), ಇ-ಮಿತ್ರ (e-Mitra), ಖತೌನಿ/RoR (land record). The reviewer should say for each whether a local equivalent exists (taluk office, village accountant/ಗ್ರಾಮ ಲೆಕ್ಕಿಗ, RTC/ಪಹಣಿ, Bapuji/Grama One centres), and **any change of office needs a source first** (log it here).
- Acronyms kept as people say them: Aadhaar → ಆಧಾರ್; PM-KISAN → PM-ಕಿಸಾನ್; NPCI, DBT, KYC, eKYC, OTP, CSC, IFSC, LPG, PPO, CPGRAMS in Latin script; numbers 14567, 155261, 14568, 1800-2333-555 and *99*99*1# unchanged.
- "Pension" → ಪಿಂಚಣಿ; "life certificate" → ಜೀವಂತ ಪ್ರಮಾಣ; "scholarship" → ವಿದ್ಯಾರ್ಥಿವೇತನ; "installment" → ಕಂತು; "slip" → ಚೀಟಿ; "helpline" → ಸಹಾಯವಾಣಿ; "fingerprint" → ಹೆಬ್ಬೆರಳು (thumb), the same choice as Hindi अंगूठा.
- First-person lines (`ask_kn`, `check_kn`, the fallback `explain_kn`) use Kannada verb forms that carry no gender, so the persona needs no gender marking.

**Reviewer checklist (fluent Kannada speaker; tick and sign):**
- [ ] Every `explain_kn` sounds natural when spoken aloud to an elderly villager: ≤ 2 short sentences, no English jargon.
- [ ] Every `ask_kn` is something a person can say at a bank, CSC or gas agency counter and be understood.
- [ ] Every `check_kn` is a clear yes/no question.
- [ ] `title_kn` and `office_kn` are short enough for a phone screen and a printed slip.
- [ ] The meaning matches the Hindi line in every row (nothing added, nothing dropped).
- [ ] DOCS labels, the 7 helpline labels, the form title and the Odisha outage summary are correct.
- [ ] Office/document names: decide whether to keep the transliteration or use a local term (needs a source if the office changes).
- [ ] Spelling and the ZWNJ in forms like ಆಧಾರ್‌ಗೆ / ಆ್ಯಪ್‌ನಲ್ಲಿ render correctly on the printed slip (Noto Sans Kannada).
- [ ] Reviewer name/initials, date, and any corrections are logged in this section; after that the "unverified translation" footer can be removed (main session, DECISIONS).
