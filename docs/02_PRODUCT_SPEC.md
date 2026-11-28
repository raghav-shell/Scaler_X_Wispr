# 02 — Product Spec: Haq Saathi 2.0 ("DBT Payment Doctor")

_Working name. Every user-facing name comes from `shared/brand.json`._

## 1. Problem (one paragraph)
Crores of elderly and poor Indians receive welfare money through Direct Benefit Transfer (DBT): old-age/widow/disability pensions (NSAP + state schemes), PM-KISAN, LPG subsidy, scholarships. Payments stop or never start because of plumbing failures:
- Aadhaar not seeded to the bank account or the NPCI mapper;
- money mapped to a different account;
- account frozen for pending KYC;
- annual life certificate not recorded;
- fingerprint or face authentication failing;
- name/DOB mismatch across Aadhaar, bank and scheme records;
- being wrongly marked dead or migrated;
- state-side software or budget failures.

When it happens, the citizen sees, at best, a cryptic English status ("UID is Disable for DBT"), usually behind an OTP-gated portal. The office that can fix it is usually not the office showing the status. People make repeated wasted trips; 55% of PM-KISAN beneficiaries who missed an instalment didn't know why, and 89% didn't know the grievance number (MicroSave, n=13,166).

## 2. Solution (one paragraph)
A voice-first web app (PWA). The user, or a helper, **speaks the story in Hindi/Hinglish**. The app:
1. confirms what it heard;
2. asks **at most 3 short spoken yes/no or choice questions**;
3. maps the case to a **sourced, deterministic cause taxonomy**;
4. **explains the cause aloud**;
5. produces a **bilingual Action Slip** (user's language + English): the office to visit, the exact sentence to say, the documents to carry, the helpline, a reference ID/QR and an escalation draft.

If the failure is on the state's side, it says **"don't travel, escalate"** instead. It never claims certainty it doesn't have.

**Positioning line:** "Kisan e-Mitra tells you your status. Haq Saathi tells your bank what to do. Spoken in your language, printed in theirs."

## 3. Users

### 3.1 Primary
| Persona | Situation | Constraint |
|---|---|---|
| **Kamla Devi, 68, widow, old-age pensioner (UP/Rajasthan village)** | Pension stopped 3 months ago; the bank said "Aadhaar ka kuch hai"; the e-Mitra fingerprint didn't work | Can't read English or use portals; shared phone; speaks Hindi/dialect |
| **Ramesh, 45, small farmer (Bihar)** | ₹2,000 PM-KISAN instalment missing | Low literacy; English-only SMS |
| **Sunita, 35, homemaker (PMUY household)** | Since October the gas refill shows the market price; the distributor says "KYC karao" | Phone in husband's name; face auth app failed |

### 3.2 Helpers (equally important; most real cases resolve through them)
| Persona | Use |
|---|---|
| **Grandson/daughter (college student)** | Runs the app with grandma, reads a status screen aloud, prints the slip |
| **CSC VLE / bank BC agent / ASHA / ward member** | Uses **helper mode** to triage a walk-in in 3 minutes and hand over a slip |

### 3.3 Secondary
Bank branch staff and CSC operators who **receive** the slip: they get a precise request instead of a confused story.

## 4. Jobs to be done
1. "Tell me **why** my money stopped, in words I understand."
2. "Tell me **where** to go and **what to say**, so I go once."
3. "Tell me **what to carry**."
4. "If it's not my fault and not fixable at the bank, tell me **whom to complain to**, and write it for me."
5. (Helper) "Let me **triage quickly** and give them something the clerk will act on."

## 5. Scope and priorities

**Priority labels are a suggested order, not restrictions:** P0 = core of a submittable product; P1 = next most valuable; P2 = further features; R3 = planned for the Round 3 finale. The team can build any feature whenever there is time.

| # | Feature | Priority |
|---|---|---|
| F1 | Voice conversation in **Hindi + Hinglish** (browser STT `hi-IN` keyless; Sarvam Saaras v4 `codemix` when key set) | **P0** |
| F2 | Spoken prompts (browser `speechSynthesis` keyless; pre-rendered MP3s for fixed prompts; Sarvam Bulbul when key set) | **P0** |
| F3 | Slot extraction: keyword/lexicon extractor (keyless) + LLM extractor (Sarvam-105b / Gemini Flash-Lite) when key set | **P0** (lexicon) / P1 (LLM) |
| F4 | Confirm-back step + ≤3 adaptive clarifying questions (information-gain order) with **picture-button answers** for every question | **P0** |
| F5 | **Deterministic cause engine** over `causes.yaml` covering **Pension (core), LPG, common bank/Aadhaar causes, state-side block, unknown fallback** | **P0** |
| F6 | Spoken explanation + **Explanation screen** (cause, office, documents as icons, source + last-verified) | **P0** |
| F7 | **Bilingual Action Slip**: HTML view + PDF (WeasyPrint) + PNG; reference ID + QR; print button | **P0** |
| F8 | **Demo Mode** (keyless): 4 scripted golden conversations play through the real engine/UI; "Simulate mishearing" toggle | **P0** |
| F9 | **Privacy guard**: redact Aadhaar/account/OTP-like numbers; spoken interruption; consent line | **P0** |
| F10 | Provider status panel ("SARVAM_API_KEY not set — using browser speech") | **P0** |
| F11 | PM-KISAN causes (eKYC, land seeding, Aadhaar-bank seeding) with "check Kisan e-Mitra / 155261" pointer | **P1** |
| F12 | **Helper mode** (third-person phrasing, English UI toggle, "read the status screen aloud" step) | **P1** |
| F13 | **Status-text decoder**: user/helper reads or types a portal/SMS string → mapped trigger | **P1** |
| F14 | **Escalation draft** (CPGRAMS/state helpline-ready text in Hindi + English) for state-side and unresolved cases | **P1** |
| F15 | **Saved slips** on device (IndexedDB) + Web Share (WhatsApp) | **P1** |
| F16 | Error handling suite: low confidence re-ask → picture buttons; silence timers; noise hint; off-topic guard; language switch prompt | **P1** (basic re-ask is P0) |
| F17 | Scholarship cause (Aadhaar-linked vs DBT-seeded; SIH25059) | **P2** |
| F18 | Photo of SMS/passbook/status → OCR → trigger (Sarvam/Gemini vision when key set) | **P2** |
| F19 | One regional language end-to-end: **Kannada if the testers / Round 3 venue are in Bengaluru and speak Kannada rather than Hindi**; otherwise Tamil or Bengali. Needs a fluent teammate to check quality | **P2** |
| F20 | Helper/operator case list on this device + outcome feedback ("Did it work?") | **P2** |
| F21 | Offline profile (Vosk small-hi + Piper hi in Docker; service worker caching) | **P2** |
| F24 | **Pre-filled Aadhaar seeding consent form** (bank form, A4, bilingual) for `AADHAAR_NOT_SEEDED_NPCI` and `AADHAAR_MAPPED_OTHER_ACCOUNT`. Aadhaar and account number boxes stay blank for the person to fill by hand. See §10.1 | **P1** |
| F25 | **"Practice what to say" button** (बोलने का अभ्यास): plays the counter sentence slowly, phrase by phrase, with replay. See §6 screen 5 | **P0** |
| F26 | **Known state outages list** (`outages.yaml`): when the person's state + scheme match a current, sourced outage, go straight to the "don't travel, escalate" outcome. See §10.2 | **P1** |
| F28 | **"Why this answer?" panel**: facts used → rules matched (with sources) → causes ruled out, from the decision trace (docs/03 §4.7). For helpers and judges; not spoken | **P1** |
| F29 | **Anonymous stats page** (on the Providers screen): sessions, completion rate, median time to slip, input-mode share, outcomes, by tester tag. Feeds the deck's evidence slide (docs/03 §14) | **P1** |
| F30 | **Tap-only path**: every golden flow can be finished with picture tiles alone (scheme → symptom → questions), for mic-denied, unsupported browsers and noisy places (docs/08 S2) | **P0** |
| F31 | **Global controls**: repeat / back / start over / language on every screen, also as voice commands ("dobara", "wapas", "shuru se") (docs/08 §1) | **P0** |
| F32 | **"Another problem?" loop + "Did it work?"** on saved slips, with anonymous outcome logging (docs/08 S7, S9) | **P1** |
| F22 | **Phone-call resolution**: call (or missed call → callback), speak the problem, answer by voice/keypad, hear the answer. Same engine. Spec: `docs/07_ROUND3_CALL_AND_WHATSAPP.md` | Round 3 |
| F23 | **Post-call follow-up**: with consent, slip image/PDF + replayable **voice note** + text on WhatsApp; SMS fallback; missed-call replay. Spec: `docs/07_ROUND3_CALL_AND_WHATSAPP.md` | Round 3 |
| F27 | **7-day follow-up call** (with consent): "Did the bank fix it?" Yes / No / Didn't go yet → logs the outcome against the ref ID; No → offers the escalation draft. Spec: `docs/07` §3.4 | Round 3 |
| R3 | Missed-call replay / IVR in more languages; CSC operator dashboard with outcome logging; more schemes (PMAY-G instalments, ration eKYC, migrant wage claims, Ni-kshay Poshan, JSY); more languages; operator-correction loop; NGO/state partnerships | Round 3 |

**Non-goals (never):** logging into government portals or scraping them; storing Aadhaar/account numbers; giving legal or medical advice; promising money will come; generic chatbot Q&A.

## 6. Screens (mobile-first, 360×800)

**The authoritative step-by-step behaviour, branches and failure handling are in `docs/08_USER_FLOWS.md`.** This section lists what each screen contains. A global controls bar (repeat · back · start over · language) sits on every screen after consent (F31).

1. **Home / Talk:**
   - Big mic button (≥96px).
   - App line shown as large text and spoken.
   - Live transcript.
   - Three picture tiles as a shortcut: "Pension" (elderly icon), "Gas cylinder", "Kisan ka paisa".
   - Small links: "Madad kar rahe hain? (Helper mode)", "Demo", "हिंदी/English".
   - Status chip: "Browser speech" / "Sarvam" / "Demo".
   - A small **"60-second demo"** button for judges (docs/08 §8).
   - The tap path (F30) is always visible under the mic.
2. **Consent** (first run, spoken): "Main aapki baat sunkar madad karungi. Aapka Aadhaar ya bank number nahi maangungi. Shuru karein?" Buttons Haan/Nahi.
3. **Confirm:** summary sentence + ✔ Haan / ✖ Nahi (big).
4. **Question:** one question, spoken + text, with 2–4 picture buttons (e.g. ✔ Haan, ✖ Nahi, ? Pata nahi).
5. **Explanation:**
   - Cause in plain Hindi (1–2 sentences).
   - "Kahan jaana hai" (office icon + name).
   - "Kya bolna hai" (the exact sentence) with a **big "🔊 बोलने का अभ्यास / Practice what to say" button** (F25), not a small play icon:
     - plays the Hindi sentence at ~0.85× speed, one phrase at a time, with a short pause after each so the person can repeat it aloud;
     - "Phir se suniye" (replay) and "Clerk ke liye English" (plays the English sentence) buttons;
     - no recording or scoring; it is rehearsal only. Uses the same TTS path as other prompts (pre-rendered MP3 per cause when keyless).
   - If the cause has a form (F24): a line "Bank ka form bhi taiyaar hai" with a button to the form.
   - "Kya le jaana hai" (document icons).
   - Source + last-verified line.
   - Disclaimer if unverified.
   - "Yeh jawab kyun? / Why this answer?" link → the decision-trace panel (F28).
6. **Slip:**
   - Rendered slip preview.
   - Buttons: Print / PDF / Image / Share / Save (each confirmed aloud).
   - For causes with a form (F24): an extra **"Bank form / बैंक फ़ॉर्म"** button (PDF/print), and the slip's "Carry" list includes "☐ यह भरा हुआ फ़ॉर्म / this filled form".
7. **Saved slips** (P1).
8. **Settings/Providers** (developer + judge view): which providers are active (and any degraded), language, a "simulate mishearing" toggle, and the anonymous stats (F29).
9. **Demo picker** (judges): G1, G2, G3, G5 cards; each plays through the real engine and ends on the slip with the Why panel open and a "Try it live" button.

## 7. Conversation design

### 7.1 State machine
The states, transitions and state → screen mapping are defined once, in `docs/08_USER_FLOWS.md` §2 (journey map) and `docs/03_ARCHITECTURE.md` §3.3 / §4.6 (implementation). States: CONSENT → LISTEN_STORY (→ ASK_SCHEME) → CONFIRM (→ CONFIRM_FIX) → ASK_Q ×≤3 (→ CONTRADICTION) → (STATUS_TEXT) → EXPLAIN → SLIP → ANOTHER → DONE, plus OUT_OF_SCOPE and EXIT. Sensitive numbers, off-topic and low confidence are handled inside the current state, not as separate states.

### 7.2 Core prompts (Hindi; keep short; all in `prompts.yaml` with `en` equivalents; add the new keys listed in docs/08 §10)
| Key | Hindi (spoken + shown) |
|---|---|
| greet | "Namaste! Main {productNameHi} hoon. Sarkari paisa ruk gaya hai? Apni pareshani boliye." |
| consent | "Main aapki baat sunkar madad karungi. Poora Aadhaar ya bank number mat boliye. Shuru karein?" |
| confirm | "Aapki {scheme_hi} {since_hi} se nahi aayi. Sahi hai?" |
| retry_1 | "Maaf kijiye, theek se sunai nahi diya. Thoda dheere boliye." |
| retry_tiles | "Neeche tasveer dabaiye, ya phir boliye." |
| sensitive | "Poora number mat boliye, sirf aakhri 4 ank kaafi hain." |
| off_topic | "Main sirf sarkari paise ki madad karti hoon." (then repeat the last question) |
| status_ask | "Kya koi SMS, passbook ya screen par kuch likha hai? Ho to padhkar sunaiye, warna 'nahi' boliye." |
| explain_intro | "Mujhe lagta hai wajah yeh hai:" |
| unsure | "Mujhe pakka nahi pata. Yeh parchi bank ya CSC par dikhaiye, woh check kar denge." |
| state_side | "Lagta hai yeh dikkat sarkar ki taraf se hai, aapki galti nahi. Bank jaane ki zaroorat nahi. Shikayat ki chitthi taiyaar hai." |
| slip_ready | "Aapki parchi taiyaar hai. Print karein, WhatsApp karein, ya save karein?" |

**Voice persona:** female, warm, slow, respectful ("aap", "ji"). Hindi sentences ≤12 words. No jargon in Hindi lines: say "Aadhaar bank khate se juda" rather than "seeding", but the English slip uses precise terms (seeding, NPCI mapper, re-KYC).

### 7.3 Clarifying questions bank (each maps to one slot; engine picks ≤3)
| Slot | Question (Hindi) | Answers (tiles) |
|---|---|---|
| `symptom` | "Paisa pehle aata tha aur ab band hua, ya kabhi aaya hi nahi?" | Band hua / Kabhi nahi aaya / Pata nahi |
| `credited_cant_withdraw` | "Passbook mein paisa aaya dikhta hai, par nikal nahi pa rahe?" | Haan / Nahi / Pata nahi |
| `life_cert_done` | "Is saal jeevit hone ka praman (life certificate / satyapan) karwaya?" | Haan / Nahi / Pata nahi |
| `biometric_failed` | "Angootha ya chehra scan karte waqt fail hua tha?" | Angootha fail / Chehra fail / Nahi / Pata nahi |
| `marked_dead_or_moved` | "Kisi ne kaha ki record mein aapko mrit ya bahar gaya likha hai?" | Haan / Nahi |
| `others_affected` | "Kya gaon mein baaki logon ki pension bhi ruki hai?" | Haan, sabki / Sirf meri / Pata nahi |
| `bank_said` | "Bank ya CSC wale ne kya bataya tha?" | free speech → lexicon (Aadhaar/KYC/band/mapper/naam) |
| `name_mismatch` | "Aadhaar aur passbook mein naam ya janam tithi alag hai?" | Haan / Nahi / Pata nahi |
| `account_changed` | "Kya aapne koi naya bank khata khulwaya, ya paisa doosre khate mein mangwaya?" | Haan / Nahi / Pata nahi |
| `account_closed` | "Kya purana khata band hua, ya aapka bank kisi doosre bank mein mila?" | Haan / Nahi / Pata nahi |
| `lpg_auth_done` | "Gas connection ke liye angootha ya chehra se Aadhaar pehchaan karwayi hai?" | Haan / Nahi / Koshish ki, fail hui |
| `lpg_symptom` | "Cylinder booking poore daam par ho rahi hai, ya subsidy khate mein nahi aa rahi?" | Poora daam / Subsidy nahi aayi / Booking band |
| `mobile_linked` | "Aadhaar se juda mobile number chalu hai?" | Haan / Nahi / Pata nahi |
| `ekyc_done` (PM-KISAN) | "PM-Kisan ka eKYC karwaya hai?" | Haan / Nahi / Pata nahi |

### 7.4 Golden flows (must pass in Demo Mode and live; also in `tests/scenarios.yaml`)

**G1: Pension, life certificate not recorded (core demo)**
1. App: greet → User: "Meri budhapa pension teen mahine se nahi aayi."
2. App confirm: "Aapki budhape ki pension teen mahine se nahi aayi. Sahi hai?" → "Haan"
3. Q `others_affected` → "Sirf meri"
4. Q `life_cert_done` → "Nahi pata… shayad nahi"
5. Q `biometric_failed` → "Angootha nahi laga tha e-Mitra pe"
6. → **Cause `PEN_BIOMETRIC_FAIL_VERIFICATION`**. Explain: annual verification pending, and the fingerprint failed. Ask for OTP verification by the BDO/SDM, or iris/face at the block office. Slip.

**G2: Pension, state-side block**
"Pension band hai" → Q others_affected → "Haan, poore gaon ki" → **`STATE_SIDE_BLOCK`** → "don't travel" + escalation draft.

**G3: LPG, not authenticated (weekend test case)**
"Gas cylinder ab poore paise mein mil raha hai, subsidy nahi" → Q `lpg_auth_done` → "Nahi" → **`LPG_NOT_AUTHENTICATED`** → distributor biometric/face-auth app; slip.

**G4: Pension credited but can't withdraw (frozen KYC)**
"Pension aati hai passbook mein, par bank wale nikalne nahi dete, KYC bolte hain" → **`BANK_KYC_FROZEN`** → re-KYC at the branch.

**G5: Never started, Aadhaar not seeded to bank / NPCI (common cause)**
"Pension sanction hui thi par ek baar bhi paisa nahi aaya", bank said "Aadhaar link karo" → **`AADHAAR_NOT_SEEDED_NPCI`**. Slip **plus the pre-filled seeding consent form** (F24), once built; Aadhaar box blank.

**G6 (P1): PM-KISAN eKYC pending.** Status flag "e-KYC Status: No" read out by a helper → **`PMK_EKYC_PENDING`** + pointer to Kisan e-Mitra/155261.

**G7 (P1): Known outage.** "Main Odisha se hoon, teen mahine se pension nahi aayi" with an active Odisha entry in `outages.yaml` → **`STATE_SIDE_BLOCK`** without asking `others_affected`; slip cites the outage source.

**Acceptance:** each golden flow reaches the correct cause in ≤6 user turns, with no typing, in both Demo Mode and live Chrome (`hi-IN`).

## 8. Input tiers (status-optional)
1. **Story only (default):** spoken story + ≤3 questions → cause or a short list of likely causes. If the engine can't single out one cause (confidence < threshold), the slip lists the **top 2–3 likely causes as "questions to ask at the counter"** ("Kya mera Aadhaar is khate se NPCI par juda hai?"…). This prevents wrong-office trips.
2. **Status text (P1):** the user or helper reads out (or types, in helper mode) an SMS/portal/passbook line. The decoder matches it against the known status strings in `causes.yaml` (fuzzy match, case-insensitive) and sets the trigger. Example strings: "Aadhaar Number is not seeded in NPCI", "UID is Disable for DBT", "Validation Pending Since Last 6 Month from Bank", "Account status is closed", "Invalid IFSC Code", PM-KISAN flags "e-KYC Status: No", "Land Seeding: No", "Aadhaar Bank Account Seeding Status: No".
3. **Photo (P2):** OCR → same decoder.

## 9. Helper mode (P1)
- Toggle on Home: "Main kisi aur ki madad kar raha/rahi hoon".
- Questions switch to third person ("Unki pension…").
- UI language toggle to English for the helper; spoken prompts stay Hindi if the beneficiary is present.
- An extra step offers "Status screen padh kar batayein" (tier 2) and allows typing for the helper only.
- The slip footer reads "Prepared with help of: [helper type]" (CSC/BC/relative; no names stored).
- (P2) Case list on the device + outcome follow-up.

## 10. Action Slip spec (P0; A5 portrait; also renders on screen)
```
┌───────────────────────────────────────────────────────────┐
│ {productName} — Action Slip / कार्य पर्ची     Ref: HS-7K3Q9 │
│ Date: 29 Nov 2026                                [QR]       │
├───────────────────────────────────────────────────────────┤
│ समस्या / Problem:  वृद्धावस्था पेंशन 3 महीने से नहीं आई      │
│                    Old-age pension not received for 3 months│
│ संभावित कारण / Likely cause: …(Hindi)… / …(English)…         │
│ कहाँ जाएँ / Go to: ब्लॉक कार्यालय (BDO) / Block office (BDO)  │
│ काउंटर पर कहें / Say at the counter:                         │
│   "…exact Hindi sentence…"                                  │
│   "…exact English sentence for the clerk…"                  │
│ साथ ले जाएँ / Carry: ☐ आधार कार्ड ☐ बैंक पासबुक ☐ पेंशन आईडी  │
│ हेल्पलाइन / Helpline: …                                      │
│ अगर 15 दिन में हल न हो / If unresolved in 15 days: (escalation)│
├───────────────────────────────────────────────────────────┤
│ Source: … (last verified: 28 Nov 2026). Guidance, not an    │
│ official document. No Aadhaar/account numbers stored.       │
└───────────────────────────────────────────────────────────┘
```
- Reference ID: random, short, no personal data. The QR encodes the ref ID + cause ID + date only.
- If the cause is low-confidence: the title says "संभावित कारण (पक्का नहीं)", and the "Say at the counter" section lists the top 2–3 check questions.
- The state-side cause: "Go to" becomes "बैंक जाने की ज़रूरत नहीं / No bank visit needed", and the escalation section is primary.

### 10.1 Pre-filled Aadhaar seeding consent form (F24)
**Why:** NPCI's customer FAQ says the customer must visit the branch in person and submit the duly filled consent form (Annexure I), and the bank seeds the Aadhaar on the NPCI mapper based on that form. The slip tells the clerk what to do; the form is the paper the bank actually processes. Handing over a ready form removes one more step (and one more trip) for a person who can't read English forms.

**When:** cause is `AADHAAR_NOT_SEEDED_NPCI` or `AADHAAR_MAPPED_OTHER_ACCOUNT` (`form: npci_seeding_consent` in `causes.yaml`). Also offered as an "also take" item when one of these is in the top 2 of a low-confidence slip.

**Layout (A4 portrait, Hindi + English, large type, printable in black and white):**
```
To / सेवा में: The Branch Manager, ________ Branch, ________ Bank
Subject: Request to seed my Aadhaar to my bank account and map it on the NPCI mapper for DBT
विषय: मेरे बैंक खाते में आधार जोड़ने और DBT के लिए NPCI मैपर पर चालू करने का अनुरोध

Name / नाम: ________________________   (filled by hand)
Account No. / खाता संख्या: [ ][ ][ ]…    (filled by hand)
Aadhaar No. / आधार संख्या: [ ][ ][ ][ ] [ ][ ][ ][ ] [ ][ ][ ][ ]   (filled by hand at the counter)

I voluntarily give my consent to seed my Aadhaar number to the above account and to map it on
the NPCI mapper so that government benefits (DBT) are credited to this account.  (+ Hindi)

[Only for AADHAAR_MAPPED_OTHER_ACCOUNT]
My Aadhaar may currently be mapped to another bank. Name of that bank (if known): ________
Please move the DBT mapping to this account.  (+ Hindi)

☐ I authorise the Banking Correspondent / Sarpanch / BDO to submit this form on my behalf. (optional)
Purpose: {scheme in Hindi + English}     Ref: {slip ref}     Date: ____
Signature / Thumb impression / हस्ताक्षर या अंगूठे का निशान: [        ]
──────────────────────────────────────────────────────────────
Footer: Prepared from the NPCI Aadhaar seeding consent form format. If the branch prefers its own
form, fill that one; this sheet has the same information. Guidance, not an official document.
No Aadhaar, account number or name is stored by {productName}.
```
**Rules:**
- The app **never asks for, types or stores** Aadhaar or account numbers; those boxes are always blank (CLAUDE.md privacy rules). Name is also hand-written.
- Bank name and branch: blank by default. If the person *said* their bank name in the story (e.g. "SBI"), it may be pre-filled (bank names are not sensitive). The previous bank (mapped-other-account case) is pre-filled only if the person said it.
- The "previous bank" line exists because NPCI's FAQ says that when moving the mapping to a new bank, the form must name the bank that currently holds it.
- Scheme purpose line comes from the session's scheme slot.
- Rendering: same Jinja2 + WeasyPrint pipeline as the slip (`templates/consent_form.html.j2`); endpoint `GET /api/case/{session_id}/consent_form.pdf|html` (docs/03 §2).
- Keep the wording in `backend/app/data/forms.yaml` with `sources` + `verified` + `last_verified`, like causes. `verified: false` until a bank officer has looked at a printout (docs/04 §4 checklist).
- Do **not** label it "Circular 268": that number could not be confirmed from an official source. Call it "NPCI Aadhaar seeding consent form".

### 10.2 Known state outages list (F26)
- `backend/app/data/outages.yaml`: curated entries `{id, state, schemes[], since, summary_hi, summary_en, source, status: active|resolved, last_verified}`. Seeded in docs/04 §2b.
- The state is taken from the story if the person names it (e.g. "Odisha", "Rajasthan") or from a helper-mode state picker. **No extra question by default**; it is optional context.
- If state + scheme match an `active` entry whose `last_verified` is within 30 days → treat as `STATE_SIDE_BLOCK` (hard override, docs/04 §3) and say so: "Odisha mein is samay pension ka bhugtan vibhaag ki taraf se ruka hua hai…", with the source on the slip.
- If `last_verified` is older than 30 days, don't override; just add "Is samay [state] mein bhugtan mein dikkat ki khabar thi; counter par poochhein" as an extra check on the slip.
- A teammate updates the list from news/official notices; every entry needs a source link.

## 11. Escalation draft (P1)
- Short bilingual letter text: name placeholder (user fills by hand), scheme, since when, what was tried, the likely cause, the request.
- Addressed to the district social welfare officer / CPGRAMS / the state CM helpline (from `helplines.yaml`).
- Includes "Ref: {slip ref}".
- Shown on the slip (page 2 if needed) and copyable.

## 12. Error handling (P0 basics, P1 full)
- Confidence < 0.6 or empty transcript → `retry_1` (shorter question). Second failure → picture tiles (spoken), then back to voice.
- Key fact confidence < 0.8 → confirm ("Aapne gas cylinder kaha?").
- Silence: end the turn after 2.5 s of silence (VAD or Web Speech `onend`). No speech for 8 s → repeat once → show "Mic dabaiye".
- Barge-in: if the user speaks while TTS plays, stop TTS.
- Noise (P1): live level meter; high for 3 s → "Phone munh ke paas laaiye."
- Hinglish/code-mixed: always accepted. Two consecutive answers detected in another language (P2) → offer to switch.
- Sensitive numbers: interrupt and redact (CLAUDE.md §4).
- Off-topic → `off_topic` + repeat.

## 13. Accessibility and language rules
- Every app line is spoken AND shown (≥20px). The mic opens automatically after the app finishes speaking (with a visible listening state).
- Every question can be answered by voice OR a big picture tile. **Nothing requires reading or typing for the beneficiary.**
- High contrast, ≥48px targets, works one-handed, no time pressure.
- Hindi (Devanagari) + Hinglish input. UI i18n for `hi`, `en`; architecture ready for `ta`, `bn`, `mr` (P2/R3).

## 14. Success metrics (product + Round 2 evidence)
| KPI | Target for the Round 2 test (targets, not results) |
|---|---|
| Unaided completion (beneficiary or helper) | ≥4/5 testers |
| Time from first word to slip | median < 5 min |
| Correct-next-step rate (expert: bank/BC/CSC person rates slips) | ≥80% |
| Scenario-suite cause accuracy (automated) | 100% on golden flows; ≥90% on the full suite |
| Clerk comprehension (clerk can act without further questions) | ≥4/5 slips |
| Tap-only completion (no mic) | 100% of golden flows in tests |
| Helper time per case (trained helper) | median < 2 min |
**Pilot KPI (R3):** trips to resolution; % restored within 60 days.

## 15. Honest limitations (say these in the README and deck)
- No government API access: we diagnose from what the person says or shows. We cannot see their real status.
- Causes and procedures vary by state; rules carry sources and last-verified dates and say "confirm at the counter".
- We can't release money. We shorten the path to the office that can.
- Speech recognition on elderly, dialect and noisy audio is imperfect; mitigated by confirm-back and tiles.
- The pre-filled consent form follows NPCI's format, but each bank has its own layout; a branch may ask the person to fill its own form (the sheet still has all the information they need).
- The outages list is curated by hand and can be out of date; entries older than 30 days never override the diagnosis.

## 16. Why this can win (map every build decision to what judges reward)
The organisers judge four things (docs/01, "The organisers' approach"): a real, frequent problem where voice helps; a voice-first design where people finish by speaking; a working prototype; real users finishing unaided. Our answer to each, and the proof we will show:

| Judges look for | Our answer | Proof in the submission |
|---|---|---|
| **Real problem, voice makes it better** | Crores of DBT payments stop for plumbing reasons; the people affected can't read English portals, but they can tell their story | Sourced numbers (deck slide 3); the story is the input; slip "spoken in your language, printed in theirs" |
| **Voice-first, finished by speaking** | Whole flow by voice in Hindi/Hinglish; ≤3 questions; confirm-back; tap path only as a fallback | Golden flows ≤6 turns; live demo in the video; voice-share in stats |
| **Working prototype** | `docker compose up` with no keys; Demo Mode through the real engine; real PDF slip and bank form | Fresh-clone preflight; Demo G1 in 60 s; e2e tests in CI |
| **Tested with real users** | Campus LPG/pension testers + one bank/BC/CSC expert rating slips | Stats page numbers (completion, median time), expert agreement %, quotes with consent |
| **Trustworthy (judge Q&A)** | Rules decide, not an LLM; every rule sourced and dated; "Why this answer?"; privacy by design | Why panel live; `knowledge_version` on every slip; redaction tests |
| **Different from what exists** | Diagnosis across schemes + the exact counter sentence + the bank's own form + "don't travel" for state-side failures | Competitor slide (QuickLink-DBT, Kisan e-Mitra, Jugalbandi, Samadhan Didi) |
| **Can grow (Round 3 / investors)** | Phone + WhatsApp channel on the same engine; helper networks; B2B2G model | docs/07 demo levels; launch plan slide |

**Polish that judges notice in 3 minutes:** the first spoken line within 1 s of the tap; no spinner without a voice line; Devanagari that renders perfectly in the PDF; the slip opening instantly; a mishearing recovered on camera; the Why panel answering "how do you know?".
