# 04 — Cause Taxonomy (diagnosis knowledge base)

**This is the heart of the product.** The engine only chooses among these causes. Each one carries a source and a `verified` flag.

- `verified: true` means the cause and its remedy are supported by the cited source (research, 28 Nov 2026).
- `verified: false` means it is plausible or state-specific. The UI and slip must show "कृपया काउंटर पर पुष्टि करें / Please confirm at the counter".
- **Before the demo, a teammate must open each source and confirm the office and ask wording.** Procedures vary by state. Keep the wording generic where the state isn't known.

Hindi "ask" sentences are written by us in plain language. English asks use precise banking terms so the clerk understands.

---

## 0. Global source list (IDs used below)
| ID | Source |
|---|---|
| S_PFMS | CGA, PFMS Validation/Payment Rejection Remedies: https://gifmis.cga.gov.in/SitePages/doc/PFMS_Validation_Payment_Rejection_Remedies.pdf |
| S_RBI | RBI supervisory circular on inoperative accounts, 2 Dec 2024: https://website.rbi.org.in/documents/87730/39710850/SupervisorycircularonInoperativeAccounts_02Dec2024final.pdf ; Moneylife, 6 Dec 2024 |
| S_I4I | Ideas for India, 23 Aug 2019 (seeding vs NPCI mapping confusion; customers can't see which account is mapped): https://www.ideasforindia.in/topics/governance/consent-to-nothing-aadhaar-based-payment-systems-in-welfare.html |
| S_RTIWIKI | RTI Wiki NSAP guide (upd. 7 Nov 2026): reasons incl. NPCI not seeded, DBT freeze for duplicate Aadhaar/name mismatch, life certificate not recorded, dormant account, lapsed sanction (third-party; see research/04) |
| S_PRINT_RAJ | ThePrint, 8 Nov 2024 (Rajasthan: 13.54 lakh cancelled; marked dead/out of state → panchayat letter to SJED + block biometric verification; if biometrics fail, the BDO (rural)/SDM (urban) can receive the OTP): https://theprint.in/ground-reports/rajasthans-elderly-are-victims-of-digital-murder-ekyc-gaps-leave-lakhs-without-pension/2347032 |
| S_WIRE_BIO | The Wire, 6 Jan 2026 (Rajasthan pensioner auth success: face 69.11%, fingerprint 76.27%) |
| S_101_ODISHA | 101Reporters, 9 Sep 2026 (Odisha NSAP disruption, state treasury software): https://101reporters.com/article/civic/Odishas_pension_disruption_leaves_elderly_beneficiaries_in_limbo |
| S_LS_PMK | Lok Sabha AU2707, 5 Aug 2025 (PM-KISAN: land seeding, Aadhaar-based payment and eKYC mandatory): https://eparlib.sansad.in/bitstream/123456789/2994453/1/AU2707_9wqkqP.pdf |
| S_PMK_PORTAL | PM-KISAN portal "Know Your Status" flags: Land Seeding, e-KYC Status, Aadhaar Bank Account Seeding Status (research/raw/competitors.md) |
| S_LPG_PRINT | ThePrint/PTI, 19 Sep 2026 (biometric Aadhaar auth mandatory for subsidised refills from 1 Oct 2026; else market price): https://theprint.in/economy/lpg-subsidy-aadhaar-biometric-authentication-mandatory-for-subsidised-refills-from-oct-1/3047670/ |
| S_LPG_GR | GoodReturns, 17 Aug 2026 (eKYC failure modes: app crash, face scan fails, Aadhaar-linked mobile inactive, servers down) |
| S_LPG_SHRIRAM | Shriram Finance explainer, 29 May 2026 (why PAHAL credit goes missing; check MyLPG.in with the 17-digit LPG ID) |
| S_LPG_PATRIKA | Patrika, 3 Oct 2026 (Dhamtari: 18,000+ connections locked for incomplete eKYC; unlock after in-person biometric, then 24–48 h) |
| S_LPG_AIR | News On AIR, 17 Mar 2026 (PMUY: authenticate once per FY for the 8th/9th refill subsidy) |
| S_NPCI_FAQ | NPCI NACH/APB customer FAQ: customer visits the branch and submits the duly filled consent form (Annexure I); bank seeds the mapper on that basis; when moving to another bank, the form must name the bank that currently holds the mapping; the bank that updated the mapper last is the active one: https://npci.org.in/what-we-do/nach/faqs/customers |
| S_BANK_FORMS | Banks' own Aadhaar seeding consent forms (layout reference; each bank differs; some include an optional "authorise the BC / Sarpanch / BDO to submit" line), e.g. IndusInd https://www.indusind.com/content/dam/indusind-corporate/request-forms/English/consent-form-aadhaar-seeding.pdf , Indian Bank https://www.indianbank.in/wp-content/uploads/2018/04/AadhaarSeedingMandatetoSubmittedbyCustomer.pdf |
| S_SIH25059 | SIH 2025 PS (MoSJE): Aadhaar-linked vs DBT-seeded account confusion delays scholarships (secondary mirror) |

## 1. Seed `backend/app/data/causes.yaml` (copy, then refine)

```yaml
# schema per cause:
# id, schemes[], title_hi, title_en, explain_hi (spoken, ≤2 sentences), explain_en,
# office {hi,en}, ask_hi, ask_en, documents[] (ids from DOCS), helplines[] (ids),
# match: {requires: [...], supports: [...], contradicts: [...], status_strings: [...], bank_said_tags: [...]},
# expects: {slot: value} (for question selection), priority, prior, sources[], verified, last_verified
# form (optional): id of a printable form in forms.yaml, rendered next to the slip (spec §10.1). Today: npci_seeding_consent
# match keys: requires_any (≥1 must hold) · supports (add weight) · contradicts (eliminate) ·
#   status_strings (fuzzy match on decoded status text) · bank_said_tags · fallback: true
#   {status: X} refers to a tag produced by the status-text decoder.
# status_strings must be specific phrases, never a lone generic word ("inactive", "IFSC", "dormant"): the decoder
#   picks the LONGEST matching string across all causes (ties → lower priority number), so generic words cause collisions.
# schemes supports globs: "pension_*" matches pension_oldage/widow/disability/unknown; "*" matches all.
# The architecture doc's "requires" == requires_any here. Validate this file with a Pydantic model at startup.

DOCS:  # id: {hi, en, icon}
  aadhaar:   {hi: "आधार कार्ड", en: "Aadhaar card", icon: id-card}
  passbook:  {hi: "बैंक पासबुक", en: "Bank passbook", icon: book}
  pension_id: {hi: "पेंशन आईडी / PPO / स्वीकृति पत्र", en: "Pension ID / sanction letter", icon: file}
  photo:     {hi: "पासपोर्ट फोटो", en: "Passport photo", icon: camera}
  mobile:    {hi: "आधार से जुड़ा मोबाइल", en: "Aadhaar-linked mobile phone", icon: phone}
  lpg_book:  {hi: "गैस कनेक्शन कार्ड / उपभोक्ता संख्या", en: "LPG consumer card / ID", icon: flame}
  panchayat_letter: {hi: "पंचायत/वार्ड से जीवित होने का पत्र", en: "Letter from panchayat/ward confirming alive & resident", icon: stamp}
  land_doc:  {hi: "ज़मीन के कागज़ (खतौनी/RoR)", en: "Land record (RoR/khatauni)", icon: map}
  consent_form: {hi: "आधार सीडिंग सहमति फ़ॉर्म (ऐप से भरा हुआ, आधार नंबर हाथ से भरें)", en: "Aadhaar seeding consent form (prepared by the app; write the Aadhaar number by hand)", icon: form}

causes:

# ───────────── COMMON BANK / AADHAAR CAUSES (all DBT schemes) ─────────────
- id: AADHAAR_NOT_SEEDED_NPCI
  schemes: [pension_*, pm_kisan, lpg, scholarship]
  title_hi: "आधार बैंक खाते से (NPCI पर) नहीं जुड़ा"
  title_en: "Aadhaar not seeded to bank account / NPCI mapper inactive"
  explain_hi: "सरकारी पैसा आधार से जुड़े खाते में आता है। लगता है आपका आधार इस खाते से NPCI पर नहीं जुड़ा है।"
  explain_en: "DBT is routed via the Aadhaar–NPCI mapper. The beneficiary's Aadhaar appears not seeded/mapped to this account."
  office: {hi: "जिस बैंक में खाता है उसकी शाखा", en: "Home bank branch"}
  ask_hi: "मेरे खाते में आधार जोड़ दीजिए और NPCI पर DBT के लिए चालू कर दीजिए।"
  ask_en: "Please seed my Aadhaar to this account and enable it for DBT on the NPCI mapper. I have brought the filled Aadhaar seeding consent form."
  documents: [aadhaar, passbook, mobile, consent_form]
  form: npci_seeding_consent
  helplines: [npci_ussd]
  match:
    requires_any: [{symptom: never_started}, {bank_said: aadhaar}, {bank_said: npci}, {status: aadhaar_not_seeded}]
    status_strings: ["Aadhaar Number is not seeded in NPCI", "UID is Disable for DBT", "Aadhaar Bank Account Seeding Status: No", "Mapper Status: Inactive", "NPCI Inactive"]
    bank_said_tags: [aadhaar, npci]
  expects: {symptom: never_started, others_affected: "no"}
  priority: 30
  prior: 0.25
  sources: [S_PFMS, S_I4I, S_PMK_PORTAL, S_NPCI_FAQ]
  verified: true
  last_verified: "2026-11-28"

- id: AADHAAR_MAPPED_OTHER_ACCOUNT
  schemes: [pension_*, pm_kisan, lpg, scholarship]
  title_hi: "पैसा आपके दूसरे खाते में जा रहा हो सकता है"
  title_en: "DBT may be mapped to a different account"
  explain_hi: "आधार पर जो खाता सबसे आख़िर में जुड़ा, सरकारी पैसा उसी में जाता है। हो सकता है पैसा आपके किसी दूसरे खाते में जा रहा हो।"
  explain_en: "DBT goes to the account currently mapped on NPCI; it may be mapped to another account of the beneficiary."
  office: {hi: "जिस बैंक में पैसा चाहिए उसकी शाखा", en: "Branch of the account where DBT is wanted"}
  ask_hi: "देखिए मेरा आधार NPCI पर किस खाते से जुड़ा है, और इसे इसी खाते से जोड़ दीजिए।"
  ask_en: "Please check which account my Aadhaar is mapped to on NPCI and map DBT to this account. Here is the filled consent form; it names the bank I think currently holds the mapping."
  documents: [aadhaar, passbook, consent_form]
  form: npci_seeding_consent   # with the "previous bank" line (spec §10.1)
  helplines: [npci_ussd]
  match:
    requires_any: [{account_changed: "yes"}, {symptom: partial}]
    supports: [{bank_said: npci}]
    contradicts: [{account_closed: "yes"}]   # a closed/merged account is ACCOUNT_CLOSED_OR_INVALID
  expects: {account_changed: "yes", account_closed: "no"}
  priority: 40
  prior: 0.08
  sources: [S_I4I, S_NPCI_FAQ]
  verified: false        # mechanism documented (last-updated bank is active, per S_NPCI_FAQ); verify wording with a bank officer
  last_verified: "2026-11-28"

- id: BANK_KYC_FROZEN
  schemes: [pension_*, pm_kisan, lpg, scholarship]
  title_hi: "खाता KYC के कारण रुका/बंद (निष्क्रिय) है"
  title_en: "Account frozen/inoperative due to pending KYC"
  explain_hi: "पैसा खाते में आ सकता है, लेकिन KYC बाकी होने से बैंक निकालने नहीं दे रहा। बैंक में दोबारा KYC करवानी होगी।"
  explain_en: "Credits may reach the account but withdrawals are blocked as the account is inoperative/KYC-pending. RBI has asked banks to resolve such DBT accounts urgently."
  office: {hi: "जिस बैंक में खाता है उसकी शाखा", en: "Home bank branch"}
  ask_hi: "मेरा खाता KYC की वजह से बंद है, दोबारा KYC करके खाता चालू कर दीजिए।"
  ask_en: "My account is inoperative/frozen for pending KYC. Please complete re-KYC and activate it (per RBI circular of 2 Dec 2024 on DBT accounts)."
  documents: [aadhaar, passbook, photo]
  helplines: []
  match:
    requires_any: [{symptom: credited_cant_withdraw}, {bank_said: kyc}, {status: validation_pending}]
    status_strings: ["Validation Pending Since Last 6 Month from Bank", "Account inoperative", "Inoperative account", "Dormant account", "Account dormant"]
    bank_said_tags: [kyc]
  expects: {symptom: credited_cant_withdraw}
  priority: 20
  prior: 0.15
  sources: [S_RBI, S_PFMS]
  verified: true
  last_verified: "2026-11-28"

- id: ACCOUNT_CLOSED_OR_INVALID
  schemes: [pension_*, pm_kisan, lpg, scholarship]
  title_hi: "खाता बंद है या खाते/बैंक की जानकारी गलत है"
  title_en: "Account closed, or invalid account/IFSC (e.g. after bank merger)"
  explain_hi: "विभाग के पास आपके खाते की जानकारी पुरानी या गलत है, इसलिए पैसा वापस लौट रहा है।"
  explain_en: "Payment is rejected because the account is closed or the account/IFSC on record is invalid."
  office: {hi: "योजना का दफ़्तर (पेंशन: ब्लॉक/ज़िला समाज कल्याण; किसान: कृषि कार्यालय/CSC; गैस: डिस्ट्रीब्यूटर)", en: "Scheme office (pension: block/district social welfare; PM-KISAN: agriculture office/CSC; LPG: distributor)"}
  ask_hi: "मेरे सही और चालू बैंक खाते की जानकारी रिकॉर्ड में अपडेट कर दीजिए।"
  ask_en: "Please update my valid, active bank account details (account no./IFSC) in the scheme record; current record is closed/invalid."
  documents: [passbook, aadhaar, pension_id]
  helplines: []
  match:
    requires_any: [{bank_said: closed}, {account_closed: "yes"}, {status: invalid_account}]
    status_strings: ["Account status is closed", "Invalid IFSC Code", "bank merged", "account closed"]
    bank_said_tags: [closed]
  expects: {account_closed: "yes", account_changed: "no"}
  priority: 35
  prior: 0.07
  sources: [S_PFMS]
  verified: true
  last_verified: "2026-11-28"

- id: NAME_DOB_MISMATCH
  schemes: [pension_*, pm_kisan, lpg, scholarship]
  title_hi: "आधार, बैंक और योजना के रिकॉर्ड में नाम/जन्मतिथि अलग है"
  title_en: "Name/DOB mismatch across Aadhaar, bank and scheme records"
  explain_hi: "आपका नाम या जन्मतिथि अलग-अलग कागज़ों में अलग लिखी है, इसलिए भुगतान रुक रहा है।"
  explain_en: "Mismatched name/DOB across Aadhaar, bank KYC and scheme record blocks validation."
  office: {hi: "पहले बैंक शाखा; आधार में गलती हो तो आधार सेवा केंद्र", en: "Bank branch first; Aadhaar Seva Kendra if Aadhaar is wrong"}
  ask_hi: "मेरे आधार और बैंक/पेंशन रिकॉर्ड में नाम एक जैसा कर दीजिए। कौन-सा रिकॉर्ड गलत है, बता दीजिए।"
  ask_en: "Please check and align my name/DOB between Aadhaar, bank KYC and the scheme record; tell me which record needs correction."
  documents: [aadhaar, passbook, pension_id]
  helplines: []
  match:
    requires_any: [{name_mismatch: "yes"}, {bank_said: name}]
    status_strings: ["name mismatch", "Name Mismatch"]
    bank_said_tags: [name]
  expects: {name_mismatch: "yes"}
  priority: 25
  prior: 0.08
  sources: [S_RBI, S_RTIWIKI, S_PRINT_RAJ]
  verified: true
  last_verified: "2026-11-28"

# ───────────── PENSION (NSAP / state social pensions) ─────────────
- id: PEN_LIFE_CERT_NOT_RECORDED
  schemes: [pension_*]
  title_hi: "इस साल का जीवित होने का प्रमाण/सत्यापन दर्ज नहीं हुआ"
  title_en: "Annual life certificate / verification not recorded"
  explain_hi: "पेंशन चालू रखने के लिए हर साल जीवित होने का प्रमाण देना होता है। लगता है इस साल का दर्ज नहीं हुआ।"
  explain_en: "Annual life verification appears not recorded, which suspends pension until completed. Procedure varies by state (e-Mitra/CSC/block office/Jeevan Pramaan)."
  office: {hi: "CSC/ई-मित्र या ब्लॉक कार्यालय (राज्य के अनुसार)", en: "CSC/e-Mitra or Block office (state-specific)"}
  ask_hi: "मेरा इस साल का जीवित होने का सत्यापन दर्ज कर दीजिए और पेंशन फिर से चालू करवा दीजिए।"
  ask_en: "Please record my annual life verification for this year and restore my pension."
  documents: [aadhaar, pension_id, passbook, mobile]
  helplines: [elderline]
  match:
    requires_any: [{life_cert_done: "no"}]
    supports: [{symptom: stopped}]
    contradicts: [{others_affected: "yes"}]
  expects: {symptom: stopped, life_cert_done: "no", biometric_failed: "no"}
  priority: 22
  prior: 0.2
  sources: [S_RTIWIKI, S_PRINT_RAJ]
  verified: false        # common & documented; office varies by state → confirm locally
  last_verified: "2026-11-28"

- id: PEN_BIOMETRIC_FAIL_VERIFICATION
  schemes: [pension_*]
  title_hi: "अंगूठा/चेहरा स्कैन न होने से सत्यापन अटका"
  title_en: "Verification blocked because fingerprint/face authentication fails"
  explain_hi: "बुज़ुर्गों का अंगूठा या चेहरा अक्सर स्कैन नहीं होता, इसलिए सत्यापन अटक जाता है। इसका दूसरा तरीका है।"
  explain_en: "Biometric auth failure blocks verification (Rajasthan data: face 69%, fingerprint 76% success). Alternatives exist, e.g. officer-assisted OTP verification."
  office: {hi: "ब्लॉक कार्यालय (गाँव: BDO, शहर: SDM)", en: "Block office (rural: BDO; urban: SDM)"}
  ask_hi: "मेरा अंगूठा/चेहरा स्कैन नहीं हो रहा। कृपया OTP या दूसरे तरीके (आइरिस/अधिकारी सत्यापन) से मेरा सत्यापन कर दीजिए।"
  ask_en: "My biometric authentication keeps failing. Please verify me through the alternative route (officer-assisted OTP / iris / physical verification)."
  documents: [aadhaar, pension_id, passbook, mobile]
  helplines: [elderline]
  match:
    requires_any: [{biometric_failed: finger}, {biometric_failed: face}, {biometric_failed: both}, {bank_said: biometric}]
    supports: [{life_cert_done: "no"}, {life_cert_done: unknown}]
  expects: {biometric_failed: finger}
  priority: 15
  prior: 0.12
  sources: [S_PRINT_RAJ, S_WIRE_BIO]
  verified: false        # BDO/SDM OTP route documented for Rajasthan; other states: confirm
  last_verified: "2026-11-28"

- id: PEN_MARKED_DEAD_OR_MIGRATED
  schemes: [pension_*]
  title_hi: "रिकॉर्ड में गलती से 'मृत' या 'बाहर चले गए' लिखा है"
  title_en: "Wrongly marked deceased / migrated in records"
  explain_hi: "आपके रिकॉर्ड में गलती से आपको मृत या गाँव से बाहर गया दिखाया गया है, इसलिए पेंशन बंद है।"
  explain_en: "Beneficiary appears wrongly marked dead/out-of-state. Typical fix: panchayat/ward letter to the department, then biometric/physical verification at block."
  office: {hi: "पहले ग्राम पंचायत/वार्ड, फिर ब्लॉक कार्यालय", en: "Gram panchayat/ward, then Block office"}
  ask_hi: "मैं जीवित हूँ और यहीं रहता/रहती हूँ। विभाग को पत्र भेजकर मेरी पेंशन फिर से चालू करवा दीजिए।"
  ask_en: "I am alive and resident. Please issue a letter to the department to correct the 'deceased/migrated' status and restore my pension after verification."
  documents: [aadhaar, pension_id, panchayat_letter, photo]
  helplines: [elderline]
  match:
    requires_any: [{marked_dead_or_moved: "yes"}, {bank_said: dead}]
  expects: {marked_dead_or_moved: "yes"}
  priority: 5          # hard override
  prior: 0.04
  sources: [S_PRINT_RAJ]
  verified: false      # documented for Rajasthan; confirm process in other states
  last_verified: "2026-11-28"

- id: STATE_SIDE_BLOCK
  schemes: [pension_*, pm_kisan, lpg, scholarship]
  title_hi: "दिक्कत सरकार/विभाग की तरफ़ से है"
  title_en: "Systemic/state-side failure (software, budget or batch issue)"
  explain_hi: "जब गाँव में बहुत लोगों का पैसा एक साथ रुके, तो अक्सर दिक्कत विभाग के सिस्टम में होती है, आपकी नहीं। बैंक जाने की ज़रूरत नहीं।"
  explain_en: "Many beneficiaries affected simultaneously suggests a department-side failure (e.g. Odisha 2026 treasury-software integration). Escalate; individual bank visits won't fix it."
  office: {hi: "बैंक नहीं — शिकायत दर्ज करें (ज़िला समाज कल्याण अधिकारी / CPGRAMS / राज्य हेल्पलाइन)", en: "No bank visit — escalate to District Social Welfare Officer / CPGRAMS / state helpline"}
  ask_hi: "हमारे गाँव में कई लोगों की पेंशन महीनों से रुकी है। कृपया कारण बताइए और भुगतान कब होगा, लिखित में बताइए।"
  ask_en: "Payments to many beneficiaries in our village are stalled since {since}. Please state the reason and expected date of release in writing."
  documents: [pension_id]
  helplines: [cpgrams, elderline]
  match:
    requires_any: [{others_affected: "yes"}]
  expects: {others_affected: "yes"}
  priority: 1          # hard override
  prior: 0.08
  sources: [S_101_ODISHA]
  verified: true
  last_verified: "2026-11-28"

# ───────────── LPG (PAHAL / PMUY) ─────────────
- id: LPG_NOT_AUTHENTICATED
  schemes: [lpg]
  title_hi: "गैस कनेक्शन के लिए आधार पहचान (बायोमेट्रिक) नहीं हुई"
  title_en: "Aadhaar biometric authentication for LPG not completed"
  explain_hi: "1 अक्टूबर 2026 से सब्सिडी वाला सिलेंडर बुक करने के लिए आधार से अंगूठा या चेहरा पहचान ज़रूरी है। यह नहीं हुई, इसलिए पूरा दाम लग रहा है।"
  explain_en: "From 1 Oct 2026 subsidised refill booking requires biometric Aadhaar authentication; unauthenticated consumers pay market price."
  office: {hi: "गैस डिस्ट्रीब्यूटर (एजेंसी), या गैस कंपनी का ऐप (चेहरा पहचान)", en: "LPG distributor, or OMC app face authentication (IndianOil ONE / Hello BPCL / HP Pay)"}
  ask_hi: "मेरे गैस कनेक्शन का आधार बायोमेट्रिक सत्यापन कर दीजिए ताकि सब्सिडी वाला सिलेंडर मिले।"
  ask_en: "Please complete Aadhaar biometric authentication for my LPG connection so subsidised booking is enabled."
  documents: [aadhaar, lpg_book, mobile]
  helplines: [lpg_helpline]
  match:
    requires_any: [{lpg_auth_done: "no"}, {symptom: lpg_full_price}]
    contradicts: [{lpg_auth_done: "yes"}]
  expects: {lpg_auth_done: "no"}
  priority: 20
  prior: 0.5
  sources: [S_LPG_PRINT]
  verified: true
  last_verified: "2026-11-28"

- id: LPG_AUTH_FAILING
  schemes: [lpg]
  title_hi: "गैस के लिए आधार पहचान करने की कोशिश फेल हो रही है"
  title_en: "LPG Aadhaar authentication attempts failing (face/finger/mobile)"
  explain_hi: "ऐप में चेहरा स्कैन या OTP फेल होता है, अक्सर जब आधार से जुड़ा मोबाइल बंद हो। एजेंसी पर अंगूठे से, और जहाँ मशीन हो वहाँ आइरिस से, हो सकता है।"
  explain_en: "Face scan/app/OTP failures are common (e.g. inactive Aadhaar-linked mobile). Try in person at the distributor (fingerprint/iris where available)."
  office: {hi: "गैस डिस्ट्रीब्यूटर (एजेंसी)", en: "LPG distributor"}
  ask_hi: "ऐप में मेरा आधार सत्यापन नहीं हो रहा। कृपया यहीं अंगूठे से, या आइरिस मशीन हो तो उससे, कर दीजिए।"
  ask_en: "App/face authentication keeps failing. Please authenticate me at the counter using fingerprint, or an iris device if you have one."
  documents: [aadhaar, lpg_book, mobile]
  helplines: [lpg_helpline]
  match:
    requires_any: [{lpg_auth_done: tried_failed}, {mobile_linked: "no"}]
  expects: {lpg_auth_done: tried_failed}
  priority: 18
  prior: 0.2
  sources: [S_LPG_GR]
  verified: false       # iris availability at all distributors not verified
  last_verified: "2026-11-28"

- id: LPG_SUBSIDY_NOT_CREDITED
  schemes: [lpg]
  title_hi: "सिलेंडर मिला पर सब्सिडी खाते में नहीं आई"
  title_en: "Refill delivered but PAHAL subsidy not credited"
  explain_hi: "सब्सिडी आधार से जुड़े बैंक खाते में आती है। अक्सर आधार गैस कनेक्शन या बैंक से ठीक से नहीं जुड़ा होता।"
  explain_en: "PAHAL credit fails if Aadhaar isn't seeded to the LPG account or the bank account isn't Aadhaar/DBT-enabled. Check status on MyLPG.in with the 17-digit LPG ID."
  office: {hi: "पहले गैस डिस्ट्रीब्यूटर; फिर बैंक शाखा", en: "Distributor first, then bank branch"}
  ask_hi: "मेरी गैस सब्सिडी खाते में नहीं आ रही। देखिए मेरा आधार गैस कनेक्शन और बैंक खाते से सही जुड़ा है या नहीं।"
  ask_en: "PAHAL subsidy not credited. Please verify Aadhaar seeding on my LPG account and that my bank account is Aadhaar/DBT-enabled."
  documents: [aadhaar, lpg_book, passbook]
  helplines: [lpg_helpline]
  match:
    requires_any: [{symptom: lpg_subsidy_missing}]
    supports: [{lpg_auth_done: "yes"}]
  expects: {lpg_auth_done: "yes"}
  priority: 25
  prior: 0.2
  sources: [S_LPG_SHRIRAM]
  verified: true
  last_verified: "2026-11-28"

- id: LPG_CONNECTION_LOCKED
  schemes: [lpg]
  title_hi: "eKYC न होने से गैस कनेक्शन लॉक है"
  title_en: "LPG connection locked for incomplete eKYC"
  explain_hi: "कुछ जगह eKYC न होने पर कनेक्शन लॉक कर दिया गया है। एजेंसी पर अंगूठा/आइरिस से पहचान के बाद 1–2 दिन में खुलता है।"
  explain_en: "Some connections were software-locked for incomplete eKYC; unlocking needs in-person biometric, then ~24–48 h."
  office: {hi: "गैस डिस्ट्रीब्यूटर (एजेंसी)", en: "LPG distributor"}
  ask_hi: "मेरा कनेक्शन eKYC की वजह से बंद है। अभी मेरा बायोमेट्रिक eKYC कर दीजिए और बताइए कब खुलेगा।"
  ask_en: "My connection is locked for pending eKYC. Please do biometric eKYC now and confirm when it will be unlocked."
  documents: [aadhaar, lpg_book, mobile]
  helplines: [lpg_helpline]
  match:
    requires_any: [{symptom: lpg_booking_blocked}]
  expects: {lpg_auth_done: "no"}
  priority: 19
  prior: 0.1
  sources: [S_LPG_PATRIKA]
  verified: false       # reported locally (Chhattisgarh); not universal
  last_verified: "2026-11-28"

# ───────────── PM-KISAN (P1; complement Kisan e-Mitra) ─────────────
- id: PMK_EKYC_PENDING
  schemes: [pm_kisan]
  title_hi: "PM-किसान eKYC बाकी है"
  title_en: "PM-KISAN eKYC pending"
  explain_hi: "PM-किसान का पैसा पाने के लिए eKYC ज़रूरी है। यह पूरा नहीं हुआ है।"
  explain_en: "eKYC is mandatory for PM-KISAN payment; status shows e-KYC: No."
  office: {hi: "CSC केंद्र, या PM-किसान ऐप (चेहरा पहचान)", en: "CSC, or PM-KISAN app face-auth eKYC"}
  ask_hi: "मेरा PM-किसान eKYC कर दीजिए।"
  ask_en: "Please complete my PM-KISAN eKYC (biometric/face)."
  documents: [aadhaar, mobile]
  helplines: [pmkisan_helpline, kisan_emitra]
  match:
    requires_any: [{ekyc_done: "no"}, {status: ekyc_no}]
    status_strings: ["e-KYC Status: No", "eKYC No"]
  expects: {ekyc_done: "no"}
  priority: 20
  prior: 0.3
  sources: [S_LS_PMK, S_PMK_PORTAL]
  verified: true
  last_verified: "2026-11-28"

- id: PMK_LAND_SEEDING_PENDING
  schemes: [pm_kisan]
  title_hi: "PM-किसान में ज़मीन का रिकॉर्ड नहीं जुड़ा (लैंड सीडिंग बाकी)"
  title_en: "PM-KISAN land seeding pending"
  explain_hi: "आपकी ज़मीन का रिकॉर्ड PM-किसान से नहीं जुड़ा है, इसलिए किस्त रुकी है।"
  explain_en: "Land seeding is mandatory; status shows Land Seeding: No."
  office: {hi: "तहसील/पटवारी या कृषि विभाग कार्यालय", en: "Tehsil/patwari or district agriculture office"}
  ask_hi: "मेरी ज़मीन का रिकॉर्ड PM-किसान में जोड़ दीजिए (लैंड सीडिंग)।"
  ask_en: "Please complete land seeding for my PM-KISAN record."
  documents: [aadhaar, land_doc]
  helplines: [pmkisan_helpline]
  match:
    requires_any: [{land_seeded: "no"}, {status: land_no}]
    status_strings: ["Land Seeding: No"]
  expects: {land_seeded: "no"}
  priority: 21
  prior: 0.15
  sources: [S_LS_PMK, S_PMK_PORTAL]
  verified: true
  last_verified: "2026-11-28"

# ───────────── SCHOLARSHIP (P2) ─────────────
- id: SCH_LINKED_NOT_SEEDED
  schemes: [scholarship]
  title_hi: "खाता आधार से 'लिंक' है पर DBT के लिए 'सीड' नहीं"
  title_en: "Account Aadhaar-linked but not DBT-seeded"
  explain_hi: "खाते में आधार 'लिंक' होना और DBT के लिए 'सीड' होना अलग है। स्कॉलरशिप सीड किए खाते में ही आती है।"
  explain_en: "Linking Aadhaar to an account ≠ DBT seeding on NPCI. Scholarships need a DBT-enabled seeded account."
  office: {hi: "बैंक शाखा", en: "Bank branch"}
  ask_hi: "मेरे खाते को आधार से DBT के लिए सीड कर दीजिए (NPCI मैपर)।"
  ask_en: "Please seed this account for DBT on the NPCI mapper (not just Aadhaar-link it)."
  documents: [aadhaar, passbook]
  helplines: [npci_ussd]
  match:
    requires_any: [{scheme: scholarship}]
  expects: {}
  priority: 30
  prior: 0.5
  sources: [S_SIH25059, S_PFMS]
  verified: false
  last_verified: "2026-11-28"

# ───────────── FALLBACK ─────────────
- id: UNKNOWN_GENERAL_CHECK
  schemes: ["*"]
  title_hi: "पक्का कारण पता नहीं — काउंटर पर ये पूछें"
  title_en: "Cause unclear — questions to ask at the counter"
  explain_hi: "मुझे पक्का नहीं पता। यह पर्ची बैंक या CSC पर दिखाइए, वे आपका DBT स्टेटस देखकर बता देंगे।"
  explain_en: "Insufficient information. Ask the counter to check DBT status and the items below."
  office: {hi: "बैंक शाखा या CSC", en: "Bank branch or CSC"}
  ask_hi: "मेरा DBT स्टेटस देखिए: (1) आधार NPCI पर इसी खाते से जुड़ा है? (2) खाता KYC की वजह से बंद तो नहीं? (3) इस साल का सत्यापन दर्ज है?"
  ask_en: "Please check my DBT status: (1) Is Aadhaar seeded & NPCI-mapped to this account? (2) Is the account KYC-frozen? (3) Is this year's verification/eKYC recorded?"
  documents: [aadhaar, passbook, pension_id]
  helplines: []
  match: {fallback: true}
  priority: 999
  prior: 0
  sources: [S_PFMS, S_RBI]
  verified: true
  last_verified: "2026-11-28"
```

## 2. Seed `helplines.yaml`
```yaml
pmkisan_helpline: {hi: "PM-किसान हेल्पलाइन 155261", en: "PM-KISAN helpline 155261", verified: true}
kisan_emitra:     {hi: "किसान ई-मित्र (pmkisan.gov.in पर)", en: "Kisan e-Mitra chatbot on pmkisan.gov.in", verified: true}
elderline:        {hi: "बुज़ुर्ग हेल्पलाइन 14567", en: "Elderline 14567 (MoSJE)", verified: true}
lpg_helpline:     {hi: "एलपीजी शिकायत 1800-2333-555", en: "LPG grievance 1800-2333-555", verified: false}   # listed as grievance channel in research; confirm
cpgrams:          {hi: "ऑनलाइन शिकायत: pgportal.gov.in (CPGRAMS)", en: "CPGRAMS: pgportal.gov.in", verified: true}
npci_ussd:        {hi: "आधार-बैंक जुड़ाव जाँच: *99*99*1# (मोबाइल से)", en: "Check Aadhaar–bank mapping: dial *99*99*1#", verified: false}  # from a third-party guide; confirm
up_kalyan_sathi:  {hi: "उत्तर प्रदेश पेंशन हेल्पलाइन 14568", en: "UP Kalyan Sathi 14568 (UP only)", verified: true}
```
(LPG emergency/leak line 1906 is NOT a subsidy-grievance line. Don't present it as one.)

**Rendering rule for `verified: false` helplines** (currently `lpg_helpline` 1800-2333-555 and `npci_ussd` *99*99*1#): the slip and the Explanation screen show them with the suffix "(पुष्टि करें / please confirm)", and they are never spoken aloud as the primary next step. A verified helpline, if the cause has one, is listed first. Flip `verified` only after a teammate has called or dialled it (checklist §4).

## 2b. Seed `outages.yaml` (known state outages; spec §10.2)
```yaml
# One entry per known department-side payment failure. Every entry needs a source.
# status: active | resolved. Entries with last_verified older than 30 days never override (spec §10.2).
- id: OD_NSAP_TREASURY_2026
  state: odisha
  schemes: [pension_*]
  since: null                 # fill in the start month from the source (101Reporters, 9 Sep 2026) before the demo
  summary_hi: "ओडिशा में राज्य के ट्रेज़री सॉफ़्टवेयर की दिक्कत से पेंशन भुगतान रुके थे।"
  summary_en: "Odisha NSAP payments disrupted by a state treasury-software integration problem."
  source: S_101_ODISHA
  status: active              # re-check: may be resolved by now
  last_verified: "2026-11-28"
```
Before the demo, re-check every entry; flip to `resolved` if the source or a newer report says so. Add entries only from a news report or an official notice.

## 2c. Seed `forms.yaml` (printable forms; spec §10.1)
```yaml
npci_seeding_consent:
  title_hi: "आधार सीडिंग और DBT (NPCI मैपर) के लिए सहमति पत्र"
  title_en: "Consent for Aadhaar seeding and DBT (NPCI mapper)"
  template: consent_form.html.j2
  fields_blank_always: [name, account_no, aadhaar_no, signature, date]   # never pre-filled, never stored
  fields_prefill_if_said: [bank_name, branch, previous_bank]             # only if the person said them
  fields_prefill: [scheme_purpose, ref]
  optional_lines: [authorise_bc_sarpanch_bdo]
  footer_en: "Prepared from the NPCI Aadhaar seeding consent form format. If the branch prefers its own form, fill that one; this sheet has the same information. Guidance, not an official document."
  sources: [S_NPCI_FAQ, S_BANK_FORMS]
  verified: false             # flip after a bank officer has looked at a printout
  last_verified: "2026-11-29"
```

## 3. Decision guidance and tie-breaks
1. Hard overrides in this order: `STATE_SIDE_BLOCK` (others affected, **or** state + scheme match an `active` outage verified in the last 30 days, §2b) → `PEN_MARKED_DEAD_OR_MIGRATED` → decoded status strings → scored rules.
2. If `symptom == credited_cant_withdraw` → prefer `BANK_KYC_FROZEN` over seeding causes (DBT still credits inactive accounts; the problem is withdrawal).
3. Pension + stopped + no info → ask `others_affected`, then `life_cert_done`, then `biometric_failed`.
4. Pension + never_started → ask `bank_said`, then `account_closed` / `account_changed` → seeding vs invalid account vs mapped to another account. `account_changed` (new account opened) and `account_closed` (old account closed / bank merged) are separate slots, so one answer never satisfies both `AADHAAR_MAPPED_OTHER_ACCOUNT` and `ACCOUNT_CLOSED_OR_INVALID`.
5. LPG: `lpg_symptom` first; then `lpg_auth_done`; then `mobile_linked`.
6. Confidence < 0.6 after 3 questions → `UNKNOWN_GENERAL_CHECK`, with the top 2 alternatives' asks appended as "also ask".

## 4. Verification checklist (assign one teammate; ~1 hour)
- [ ] Open S_PFMS and confirm the office for each PFMS string.
- [ ] Confirm the LPG grievance number and whether iris is available at distributors (call one distributor).
- [ ] Confirm the NPCI USSD code works (*99*99*1#).
- [ ] Ask one bank/BC person to read every `ask_en`: "Would you act on this sentence?" Edit.
- [ ] Show a printed consent form (forms.yaml) to a bank officer or BC agent: "Would your branch accept this, or would you ask for your own form?" Note the answer; flip `verified` only if they'd accept it.
- [ ] Re-check every `outages.yaml` entry (still active? source still says so?).
- [ ] Update `last_verified` dates; flip `verified` where confirmed.
