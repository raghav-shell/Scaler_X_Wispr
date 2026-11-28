# 08 — User Flows (authoritative)

This file is the **source of truth for how a person moves through the product**: every screen, every branch, every failure. `docs/02` says *what* we build; this file says *how it behaves*. `docs/03` §3–4 implement it. If the two disagree, fix one of them and log it in `DECISIONS.md`.

---

## 1. Flow principles (test every screen against these)
1. **One thing per screen.** One question, one decision, one big action.
2. **Everything is spoken and shown.** Text ≥20px; every app line has audio.
3. **Voice first, never voice only.** Every step can be finished by voice **or** by tapping a picture tile. Typing is allowed only for helpers.
4. **No dead ends.** Every failure has a next step. The worst case still ends with a useful slip ("questions to ask at the counter").
5. **Always a way back.** A global bar on every screen after consent: 🔁 *Dobara suniye* (repeat), ⬅ *Peeche* (undo last answer), ⟲ *Naya shuru* (start over), अ/A (language). These also work as spoken commands ("dobara", "wapas", "shuru se").
6. **Never ask for numbers.** No Aadhaar, account number, OTP or PIN, ever. If spoken, interrupt and redact (CLAUDE.md §4).
7. **Fast.** Median first word → slip **under 3 minutes**, ≤6 user turns in the golden flows.
8. **Honest.** Low confidence is said out loud; unverified rules are marked; state-side problems say "don't travel".

## 2. Journey map

```mermaid
flowchart TD
  L[S0 Load + capability check] --> C[S1 Consent + audio unlock tap]
  C -->|Haan| T[S2 Tell your problem: mic or tiles]
  C -->|Nahi| X[Exit: thank you]
  T -->|speech| E{Extract slots}
  T -->|tiles: scheme -> symptom| E
  E -->|scheme unknown| T2[Ask scheme by tiles] --> E
  E -->|out of scope| OOS[Out-of-scope help + CPGRAMS] --> D
  E --> CF[S3 Confirm summary]
  CF -->|Nahi| W[What is wrong? scheme / time / all] --> E
  CF -->|Haan| OV{Hard overrides?}
  OV -->|others affected / active outage| SS[State-side: don't travel]
  OV -->|marked dead| MD[Marked dead route]
  OV -->|no| Q[S4 Question n of 3]
  Q --> DEC{Confident?}
  DEC -->|no, n<3| Q
  DEC -->|no, n=3| ST{Offer status text?}
  ST -->|reads SMS/screen| DEC2[Decoder] --> EX
  ST -->|no| LOW[Low-confidence: top 2-3 checks]
  DEC -->|yes| EX[S6 Explanation + Practice]
  SS --> EX
  MD --> EX
  LOW --> EX
  EX --> SL[S7 Slip + form if any + escalation]
  SL --> AP{Another problem?}
  AP -->|Haan| T
  AP -->|Nahi| D[S8 Done]
  D -.later.-> R[S9 Returning: Did it work?]
  R -->|Nahi| ESC[Escalation draft]
```

Side paths reachable from any state: **sensitive number** (interrupt → redact → continue), **off-topic** (one line → repeat last question), **silence/noise** (re-prompt → tiles), **network or provider failure** (§6), **global controls** (§1.5).

## 3. Entry points
| Entry | Who | What happens |
|---|---|---|
| Home (default) | Beneficiary or relative | S0 → S1 |
| "Madad kar rahe hain?" link | CSC VLE / BC agent / volunteer | Helper mode on (§7), then S1 |
| **"60-second demo"** button | Judges | Demo Mode picker (§8) |
| Saved slips | Returning user | S9 |
| `?tester=T3` URL | Our user tests | Normal flow; sessions tagged for the stats page (docs/03 §14). No names |

## 4. The main flow, step by step

Times are targets for a first-time elderly user, measured from the first tap.

### S0 — Load and capability check (0 s, invisible)
- Detect: speech recognition available (`webkitSpeechRecognition` / `SpeechRecognition`), `MediaRecorder`, `speechSynthesis` Hindi voice actually installed, providers (`GET /api/providers`), online/offline.
- Choose an **input mode**: `webspeech` → `recorder` (Sarvam key set) → `tiles-only`. Choose an **output mode**: pre-rendered audio → Sarvam TTS → `speechSynthesis` → text only. Show nothing about this to the beneficiary; the status chip shows it to helpers and judges.
- Resume: if `sessionStorage` has a live `session_id`, call `GET /api/session/{id}` and restore the screen (page refresh never loses progress).

### S1 — Consent (≈10 s)
- Screen: app name, one-line promise, two big buttons **✔ Haan, shuru karein** / **✖ Nahi**. Language toggle हिंदी / English.
- **The "Haan" tap is also the audio unlock.** Browsers block audio until a user gesture, so the app speaks nothing before this tap. The first spoken line plays right after it.
- Spoken after the tap: *"Main aapki baat sunkar madad karungi. Poora Aadhaar ya bank number mat boliye."*
- The microphone permission prompt appears now (first mic use), with a pre-explanation line: *"Ab phone aapse mic ki ijazat maangega. 'Allow' dabaiye."*
- **Mic denied →** *"Koi baat nahi, tasveer dabakar bhi jawab de sakte hain."* → tiles-only mode for the rest of the session. A small "🎤 mic chalu karein" link explains how to re-enable.

### S2 — Tell your problem (≈20–40 s)
- Spoken: *"Sarkari paisa ruk gaya hai? Apni pareshani boliye."* Shown: an example sentence in large grey text ("Jaise: 'Meri pension teen mahine se nahi aayi'").
- Mic opens automatically when the prompt finishes (visible **Sun rahi hoon…** state with a level meter). Stop on 2.5 s of silence.
- **Tap path (same screen, always visible):** scheme tiles **Pension · Gas cylinder · Kisan ka paisa · Scholarship · Kuch aur** → then symptom tiles for that scheme (Pension: *Band ho gayi · Kabhi nahi aayi · Passbook mein hai, nikal nahi rahi*; Gas: *Poora daam lag raha · Subsidy nahi aayi · Booking band*). The tap path produces the same slots as speech, so every golden flow can be finished by tapping alone.
- Live transcript shown under the mic (redacted).
- Outcomes:
  - scheme + symptom extracted → S3;
  - only symptom ("paisa nahi aaya") → one tile question for the scheme → S3;
  - nothing usable after 2 tries → tiles, spoken *"Neeche tasveer dabaiye, ya phir boliye."*;
  - **out of scope** (ration card, a job, a land dispute…) → *"Abhi main pension, gas aur kisan ke paise mein madad karti hoon."* + CPGRAMS/helpline card → S8;
  - **two problems** ("pension bhi aur gas bhi") → *"Pehle pension ki baat karte hain, phir gas ki."* The second scheme is queued and offered at the "Another problem?" step.
  - A spoken state name ("Odisha se hoon") or bank name ("SBI") is captured silently (outages list, form pre-fill).

### S3 — Confirm (≈10 s)
- Spoken + shown: *"Aapki budhape ki pension teen mahine se nahi aayi. Sahi hai?"* Built from slots; any slot with confidence <0.8 is read back explicitly. Numbers are read as words.
- Buttons **✔ Haan** / **✖ Nahi**.
- **Nahi →** *"Kya galat hai?"* tiles: *Yojana galat · Samay galat · Sab galat*. Fix only what is wrong (one targeted re-ask), instead of making the person retell the whole story. *Sab galat* → back to S2. Max 2 confirm loops; then continue with tiles.

### S4 — Questions (≤3; ≈15 s each)
- Header shows progress **Sawal 1 / 3** (the total is the maximum; finishing early is fine).
- One question, spoken and shown, with 2–4 picture tiles. **"Pata nahi" is always a valid answer** and never counts as a failure.
- The engine picks the most informative question (docs/03 §4.5). Never asks something already known with ≥0.8 confidence.
- Low ASR confidence (<0.6) → shorter re-ask → tiles.
- ⬅ *Peeche* undoes the last answer and re-asks it.

### S4b — Status text (optional, only when it helps)
Offered when the engine is still unsure after the questions, or immediately in helper mode: *"Kya koi SMS, passbook ya screen par kuch likha hai? Ho to padhkar sunaiye, warna 'nahi' boliye."* Helpers may type. The decoder maps the text to a cause trigger (docs/03 §4.4). "Nahi" → continue without it.

### S5 — Deciding (≤1 s)
If anything takes longer than 0.8 s (LLM, network), play the filler *"Ek second, dekh rahi hoon…"* so silence never feels like a crash.

### S6 — Explanation (≈40 s)
Spoken in this order, each part also a tappable card that replays it:
1. **Kya hua** — the cause in one plain sentence (+ "pakka nahi" if low confidence).
2. **Kahan jaana hai** — office icon + name. State-side: *"Bank jaane ki zaroorat nahi."*
3. **Kya bolna hai** — the exact sentence, with the big **🔊 Practice what to say** button (slow, phrase by phrase; "Clerk ke liye English" button).
4. **Kya le jaana hai** — document icons; for form causes, "Bank ka form bhi taiyaar hai".
5. Source + last-verified line (small text, not spoken); "Kripya counter par pushti karein" if unverified.
- **"Yeh jawab kyun?" / "Why this answer?"** link (helpers, judges): shows the facts used and the rules that matched (decision trace, docs/03 §4.7). Not spoken.
- Then: *"Samajh aaya? Parchi bana dun?"* → **✔ Haan** → S7; **🔁 Phir se** → replay.

### S7 — Slip, form and sharing (≈20 s)
- Slip preview (A5). Buttons: **Print · PDF · Photo · WhatsApp · Save**. Each action is confirmed aloud ("Parchi save ho gayi").
- Form causes: an extra **Bank form** button (A4 PDF). State-side and low-confidence-unresolved cases: an **escalation letter** section/page.
- Spoken: *"Aapki parchi taiyaar hai. Ise bank mein dikhaiye."*
- Then **"Kya aur koi dikkat hai?"** → Haan → S2 (helper mode and language kept; a queued second problem is pre-selected) / Nahi → S8.

### S8 — Done (≈5 s)
*"Agar 15 din mein kaam na ho, to wapas aaiye. Main shikayat ki chitthi bana dungi."* Big **⟲ Naya shuru** button. Session data expires after the TTL; the slip stays on the device only if saved.

### S9 — Returning: "Did it work?"
- Saved slips list (IndexedDB) shows each slip with its date and cause.
- Opening one asks: *"Kya kaam hua?"* **Haan · Nahi · Abhi gaye nahi**.
  - Haan → *"Bahut achha!"* (anonymous outcome counted, docs/03 §14).
  - Nahi → the escalation letter for that cause (and the next alternative cause's checks, if any).
  - Abhi gaye nahi → replay office + sentence + documents.

## 5. Branch flows
| Branch | Trigger | Behaviour |
|---|---|---|
| **State-side** | `others_affected = yes` | Skip remaining questions. "Lagta hai dikkat sarkar ki taraf se hai, aapki galti nahi. Bank jaane ki zaroorat nahi." Slip with escalation as the primary action |
| **Known outage** | state + scheme match an active outage verified ≤30 days | Same as state-side, without asking; cite the outage source |
| **Marked dead / migrated** | `marked_dead_or_moved = yes` | Immediate route: panchayat letter + block verification (docs/04) |
| **Low confidence** | <0.6 after 3 questions and no status text | Say "Mujhe pakka nahi pata". Slip lists the top 2–3 likely causes as check questions; form included if a form cause is in the top 2 |
| **Unknown** | nothing matches | `UNKNOWN_GENERAL_CHECK` slip; never a blank screen |
| **Sensitive number** | 12-digit / 9–18-digit / OTP pattern | Stop TTS, speak the warning, redact, continue the same step |
| **Off-topic** | lexicon/LLM says off-topic | One line, then repeat the last question |
| **Contradiction** | a new answer contradicts an earlier one | Ask once: "Pehle aapne … kaha tha. Kaunsa sahi hai?" (two tiles) |
| **Scheme change mid-flow** | user names another scheme during questions | Treat as a second problem (queue it) unless they say the first was wrong |

## 6. Failure flows (the app must never freeze)
| Failure | Detection | What the person sees/hears |
|---|---|---|
| No speech recognition (Firefox, some iOS) | S0 | Tiles-only mode; helpers see "Chrome mein awaaz se bhi chalega" |
| Mic denied | permission error | Tiles-only + how to re-enable |
| Silence 8 s | timer | Repeat the prompt once → "Mic dabaiye" + tiles |
| Noise | level high for 3 s | "Phone munh ke paas laaiye" |
| No Hindi TTS voice | S0 voice check | Pre-rendered audio covers fixed lines; dynamic lines use fragments (docs/03 §11); else text only, larger |
| STT/TTS/LLM provider error or slow | timeout (docs/03 §12) | Silent fallback to the keyless path for that turn |
| Network lost mid-flow | `fetch` fails / `offline` event | "Internet ruk gaya hai. Dobara koshish kar rahi hoon…" Auto-retry the same `turn_id` (idempotent); after 3 tries a **Retry** button. No answers are lost |
| Server restarted (session gone) | 404 on session | Start a new session and replay the client-held answers (the frontend keeps the last request list) |
| Page refresh / back button | browser | Resume from `session_id`; the browser back button = ⬅ Peeche |
| PDF render fails | 5xx on slip.pdf | Fall back to `window.print()` of the slip HTML |

## 7. Helper mode (differences only)
- Third-person prompts ("Unki pension…"). UI can switch to English while spoken prompts stay Hindi.
- Typing allowed for helpers (story, answers, status text). The beneficiary path never requires it.
- Status-text step (S4b) offered right after confirm.
- "Why this answer?" visible by default. Slip footer: "Prepared with help of: CSC / BC / relative".
- Target: a trained helper finishes a case in **under 2 minutes**.

## 8. Judge flow (design for a 3-minute evaluation)
1. Home shows a small **"60-second demo"** button for judges (no extra clicks for real users).
2. Demo picker: 4 cards (G1 pension biometric, G2 state-side, G3 LPG, G5 Aadhaar seeding + form). Each plays through the **real engine and UI** at 1.5× speed with captions; "Simulate mishearing" toggle shows the recovery.
3. Every demo ends on the slip, with **"Why this answer?"** open, and a **"Try it live"** button that starts a real voice session.
4. The Providers screen shows what is running ("Browser speech · Lexicon extractor · no keys") and the anonymous stats (sessions, median time to slip, scenario accuracy).

## 9. Turn and time budget (golden flows)
| Step | User turns | Target time |
|---|---|---|
| Consent | 1 tap | 10 s |
| Story | 1 | 30 s |
| Confirm | 1 | 10 s |
| Questions | 0–3 | 45 s |
| Explanation | 0–1 | 40 s |
| Slip | 1 tap | 20 s |
| **Total** | **≤6 spoken/tapped turns after consent** | **≤ 2:35 typical, < 3:00 median** |

## 10. New prompt keys (add to `prompts.yaml`, hi + en, pre-render audio)
`mic_explain`, `mic_denied`, `no_speech_support`, `example_story`, `ask_scheme`, `confirm_what_wrong`, `out_of_scope`, `multi_problem`, `contradiction`, `thinking`, `network_lost`, `network_retry`, `explain_ready`, `practice_intro`, `form_ready`, `slip_saved`, `another_problem`, `done_followup`, `did_it_work`, `did_it_work_yes`, `repeat_hint`, `back_hint`, `restart_confirm`.

## 11. Flow acceptance checklist (qa-evaluator turns each into a test)
- [ ] G1–G7 pass by **voice** and by **tiles only** (no mic) in ≤6 turns.
- [ ] Mic denied → the session completes with tiles.
- [ ] "Nahi" at confirm → only the wrong slot is re-asked.
- [ ] ⬅ Peeche at every question restores the previous state exactly; ⟲ restarts cleanly; 🔁 replays the current prompt.
- [ ] Spoken "dobara", "wapas", "shuru se" work in every listening state.
- [ ] A 12-digit number spoken at any step is interrupted and never appears in a response, log or slip.
- [ ] Killing the network mid-question and restoring it loses no answers.
- [ ] Refreshing the page on any screen resumes the same screen.
- [ ] Out-of-scope and two-problem stories behave as in §4 S2.
- [ ] No screen ever shows a spinner longer than 1 s without speaking the `thinking` line.
- [ ] Median time to slip < 3:00 in user tests (recorded in the stats page).
