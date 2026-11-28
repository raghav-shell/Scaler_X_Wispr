# 07 — Round 3 Features: Phone-Call Channel + Post-Call WhatsApp/SMS Follow-up + 7-Day Follow-up Call

> **Status: planned for the Round 3 finale (13 Dec 2026) live demo.** The team can build any part of it whenever there is time, including during Round 2. §9 lists small design choices that make it easy to add at any point.

## 1. Why these two features
- **No smartphone, no app, no reading.** Many target users (elderly pensioners, rural women, feature-phone owners) can't use a web app. They *can* make a phone call. A call is the most natural voice-first channel in India.
- **Memory aid.** After a call, people forget the office, the sentence and the documents. A WhatsApp **voice note** they can replay (plus the slip image) or an SMS keeps the guidance with them, including at the bank counter.
- **Finale story:** "A judge's phone rings. They describe a problem in Hindi, hang up, and get the slip plus voice note on WhatsApp."

## 2. Features
| ID | Feature | Description |
|---|---|---|
| **F22** | **Phone-call resolution** | The user calls a number (or gives a missed call and gets a call back). They describe the problem in Hindi/Hinglish, answer ≤3 questions by voice or keypad, and hear the cause, office, exact sentence and documents. Same engine as the app |
| **F27** | **7-day follow-up call** | With a separate yes, the system calls back about 7 days later: "Kya bank ne theek kar diya?" 1 = Haan, 2 = Nahi, 3 = Abhi gaye nahi. Logs the outcome against the ref ID (this is the "trips to resolution" KPI). Nahi → reads the escalation route and sends the escalation draft on WhatsApp; Abhi gaye nahi → repeats office + sentence + documents |
| **F23** | **Post-call follow-up** | With spoken consent, after the call the user receives: (a) the **Action Slip as an image/PDF**, (b) a **voice note** of the explanation, (c) a short text summary on **WhatsApp**; **SMS** fallback for non-WhatsApp phones; (d) optional "missed call on this number to hear it again" replay |

## 3. User flows

### 3.1 Inbound call (F22)
```
User dials number → greeting + consent ("Yeh call samajhne ke liye record nahi hogi…") 
→ "Apni pareshani boliye" → user speaks → confirm ("…Sahi hai? Haan ke liye 1, Nahi ke liye 2, ya boliye")
→ ≤3 questions (voice OR keypad: 1=Haan, 2=Nahi, 3=Pata nahi)
→ explanation: cause → office → exact sentence (spoken slowly, repeated once) → documents
→ "Kya parchi WhatsApp par bhej dein? Haan ke liye 1" → goodbye ("Dobara sunne ke liye 9 dabaiye")
```

### 3.2 Missed call → callback (preferred for rural users: free for the caller)
User gives a missed call → system calls back within ~30 s → same flow as 3.1. For the demo: a "Call me" button in the web app triggers the outbound call to a verified number.

### 3.3 Follow-up (F23)
On consent at the end of the call:
1. **WhatsApp:** slip image (PNG) + PDF, then a voice note (spoken explanation, ~30–45 s), then a 3-line text (office · sentence · documents) with the ref ID.
2. **If WhatsApp delivery fails or the user says "WhatsApp nahi hai":** an SMS with office + documents + ref ID (Round 3: needs DLT registration; see §7).
3. **Replay:** "Is number par missed call dijiye, aapki parchi phir se sunayenge" (looks up the last case by caller number, if the user consented to keep it).

### 3.4 7-day follow-up call (F27)
At the end of the call or web session: "Kya hum 7 din baad ek baar phone karke poochh sakte hain ki kaam hua ya nahi? Haan ke liye 1." Only with this yes:
1. Store `{ref, cause_id, callback_at, phone (encrypted)}` for at most 8 days.
2. Day 7: outbound call → "Namaste, main {productName} se. Aapki parchi {ref} ke baare mein…" → 1/2/3 by voice or keypad.
3. Record `outcome: resolved | not_resolved | not_visited` with the ref ID; then delete the phone number.
4. Never more than one follow-up call (one retry if unanswered), and the person can say "Phone mat kijiye" at any time.
Demo: a "Simulate day 7" button triggers the follow-up call immediately (Twilio trial to a verified number, or Level 1 simulated).

## 4. Phone-specific conversation design (differences from the app)
- **Picture tiles → keypad (DTMF):** 1 = Haan, 2 = Nahi, 3 = Pata nahi, 9 = repeat, 0 = start over. Every question says the keypad option once.
- **Shorter prompts** (≤10 words), slower TTS, and a **pause after key facts**.
- **Read the counter sentence twice**, and offer "9 dabaiye dobara sunne ke liye".
- **Phone audio is 8 kHz narrowband**, which means more ASR errors. Lower the confirm-back threshold (confirm any fact below 0.85), prefer keypad for yes/no, and **never accept numbers by voice** (privacy, and accuracy).
- **Silence:** 3 s end-of-turn; after 8 s, repeat once; then switch to keypad-only.
- **Barge-in:** stop TTS when caller speech is detected (VAD on the inbound stream).
- **Call length target:** < 4 minutes median.

## 5. Architecture

### 5.1 Channel adapter pattern (the engine is unchanged)
```
                 ┌──────────────── Channel adapters ─────────────────┐
 Web PWA  ───────┤ web: /api/turn (exists)                            │
 Phone call ─────┤ telephony: webhook + media WebSocket → TurnEvents  ├──► engine/state_machine (same)
 (future IVR) ───┤ (provider-specific: Twilio for demo; Exotel/Plivo  │        │
                 │  for production)                                    │        ▼
                 └────────────────────────────────────────────────────┘   Decision + Slip
                                                                              │
                 ┌──────────────── Notifier adapters ──────────────────┐     │
                 │ whatsapp_cloud.py (Meta Cloud API) · sms_*.py (DLT) ├◄────┘ (on consent)
                 └─────────────────────────────────────────────────────┘
```
- **New module `backend/app/channels/telephony/`**:
  - `base.py`: `TelephonyAdapter` interface: `on_call_start`, `on_audio_chunk`, `on_dtmf`, `play_audio`, `play_tts`, `hangup`, `start_outbound_call(to)`.
  - `twilio_adapter.py`: demo/trial. Voice webhook returns TwiML that opens a **bidirectional Media Stream** to `wss://<host>/ws/telephony/twilio`. Audio is 8 kHz μ-law, base64 in JSON frames. **Verify current Twilio Media Streams docs and trial limits before building.**
  - `exotel_adapter.py` / `plivo_adapter.py`: production (Indian numbers), behind the same interface (needs an Indian business number).
- **Audio pipeline on calls:**
  - inbound μ-law 8 kHz → PCM16 → VAD (Silero, server-side) → utterance buffer → STT (Sarvam Saaras v4 streaming or REST; send 8/16 kHz as Sarvam requires, resampling if needed) → `engine.step()`;
  - response text → TTS (Sarvam Bulbul, requesting telephony-friendly output, or resampling to 8 kHz μ-law) → streamed back. Fixed prompts come from **pre-rendered 8 kHz μ-law clips** (cache these: lower latency, no TTS cost).
- **New module `backend/app/notify/`**:
  - `whatsapp_cloud.py`: Meta WhatsApp Cloud API: upload media, send `image`, `document`, `audio` (voice note), `text`. **Verify the current API version, voice-note audio format (likely OGG/Opus) and template rules in Meta's docs.**
  - `sms_base.py` + `sms_dlt_provider.py`: production SMS via a DLT-registered provider (later).
  - `voice_note.py`: renders the explanation script → TTS → OGG/Opus via ffmpeg.
- The slip PNG/PDF reuse `slip/render.py` (Round 2), unchanged.

### 5.2 API additions
```
POST /api/telephony/twilio/voice        # Twilio voice webhook → TwiML <Connect><Stream>
WS   /ws/telephony/twilio               # bidirectional media stream
POST /api/telephony/twilio/status       # call status callbacks (completed, failed)
POST /api/telephony/callback            # {to: "+91…"} demo "Call me" → outbound call (verified numbers only)
POST /api/notify/whatsapp               # {session_id, to, parts:[image,pdf,voice_note,text]} (internal)
POST /api/whatsapp/webhook              # inbound messages (opens the 24h window; "Hi" handling; delivery status)
GET  /api/whatsapp/webhook              # Meta verification handshake
```

### 5.3 Data model additions
```python
class Channel(str, Enum): web="web"; phone="phone"
class Session(...):                         # extend the existing session
    channel: Channel = Channel.web
    caller_hash: str | None                 # SHA-256(salt + E.164 number); raw number only in memory during the call
    followup_consent: bool = False
    followup_channel: Literal["whatsapp","sms","none"] = "none"
class DeliveryRecord(BaseModel):
    session_id: str; channel: str; parts: list[str]
    status: Literal["queued","sent","delivered","failed"]; error: str | None
    created_at: datetime                    # purge raw number after final status (≤24h)
```

### 5.4 Environment variables (all optional; the app must still start without them)
```
# Round 3 — telephony (demo: Twilio trial)
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
PUBLIC_BASE_URL=            # https URL reachable by Twilio/Meta (ngrok/cloudflared for demo)
# Round 3 — WhatsApp Cloud API (demo: Meta test number)
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_VERIFY_TOKEN=
# Round 3 — SMS (production only, DLT)
SMS_PROVIDER= ; SMS_API_KEY= ; SMS_DLT_ENTITY_ID= ; SMS_DLT_TEMPLATE_ID= ; SMS_SENDER_ID=
```
Without them, the Providers screen shows "Phone channel: not configured" / "WhatsApp: not configured".

## 6. Privacy and consent (DPDP-aligned)
- **Spoken consent at call start** (no recording kept) and **separate consent for follow-up** ("Haan ke liye 1"). No consent → no message.
- The caller's phone number is personal data: hold it in memory for the call, store only a salted hash for replay (only if the user agreed), and delete the raw number after delivery (≤24h).
- **No call recordings stored.** Audio is processed in streaming buffers and discarded. Transcripts are redacted (same `redact.py`) before logging.
- **F27 exception:** if (and only if) the person said yes to the 7-day call, the phone number is kept encrypted for up to 8 days, then deleted with only the anonymous outcome kept.
- Messages contain **no Aadhaar/account numbers**: only cause, office, sentence, documents and ref ID.
- Follow-up messages say they are guidance, not an official notice, and give an opt-out line.

## 7. External dependencies, blockers and how to demo anyway

| Need | Production path | Blocker | Demo path (finale) |
|---|---|---|---|
| Indian phone number | Exotel / Plivo (~₹0.38/min) / similar Indian CPaaS | **Business KYC** (e.g. GST certificate / registered entity); Twilio sells **no Indian numbers** | **Twilio trial**: outbound "call-me" to verified Indian numbers (a trial announcement plays first; verify current limits); or a browser-simulated call (§8 Level 1) |
| WhatsApp messages | WhatsApp Business Platform via Meta Cloud API or a BSP (Gupshup, Interakt, AiSensy…) | Business verification, display-name approval, **approved templates** for business-initiated messages | **Meta Cloud API test number**: up to **5 verified recipient numbers**. The user first sends "Hi" to open the 24-hour service window, so free-form image/document/audio/text are allowed. The test access token is short-lived; refresh before demo |
| SMS | DLT-registered provider | **TRAI DLT registration** of entity, sender ID and every template (days to weeks) | Skip SMS in the demo; show WhatsApp. Mention SMS + DLT in the deck roadmap |
| Day-7 follow-up (F27) | Outbound call from the Indian CPaaS number; or a WhatsApp **approved utility template** (business-initiated, outside the 24-hour window) | Same KYC; template approval | "Simulate day 7" button; Twilio trial call to a verified number |
| Public HTTPS for webhooks | Cloud host | — | `cloudflared`/`ngrok` tunnel, or the Round 2 live deployment |

**Cost (rough estimate, verify before quoting):** a 4-minute call is about ₹5–7 (telephony ~₹0.38/min + Sarvam STT ₹0.49/min + TTS ~₹2/1K chars, minus cached fixed prompts). A WhatsApp utility message costs a few paise to ~₹1 depending on category and BSP (verify current Meta India rates).

## 8. Demo plan (choose by time available)
| Level | What judges see | Effort | Needs |
|---|---|---|---|
| **1. Simulated call** | "Call mode" in the web app: phone-call UI, 8 kHz-filtered audio, on-screen keypad, same engine | ~3–4 h | Nothing |
| **2. Real WhatsApp delivery** | Finish a conversation → a phone buzzes → slip image + voice note + text arrive | ~3–5 h | Meta developer account + test number; tester sends "Hi" first |
| **3. Real phone call** | Tap "Call me" → a real Indian phone rings → conversation in Hindi → hang up → WhatsApp arrives | ~1–1.5 days | Twilio trial + verified number + public HTTPS + Sarvam key |

**Recommended finale demo:** Level 3 + Level 2 live, with Level 1 as the backup if the network or trial fails. Script line: *"This is a prototype channel on trial infrastructure. Production needs an Indian business number and WhatsApp Business verification — approvals, not engineering."*

## 9. Design hooks that make these features easy to add
- Keep `engine/state_machine.step()` **channel-agnostic**: no web-specific assumptions; answers can arrive as `tile` OR `dtmf` OR text.
- Make the slip renderer produce **PNG** as well as PDF (already P0).
- Keep all prompts in `prompts.yaml` with stable keys, so phone-length variants can be added as `prompts.phone.yaml`.
- Add `channel` to session state (default `web`).
- Make sure explanations can be produced as a **plain script for TTS** (for the voice note).

## 10. Suggested build order
1. `channel` field + DTMF answer handling in the state machine + `prompts.phone.yaml` (½ day).
2. Level 1 simulated call mode in the UI (½ day).
3. `notify/whatsapp_cloud.py` + `voice_note.py` + webhook + consent step; Level 2 working end to end (1 day).
3b. F27: consent line, `followups` table (ref, cause, callback_at, encrypted phone, ≤8 days), "Simulate day 7" button, outcome logging (½ day).
4. `channels/telephony/twilio_adapter.py`: media stream, μ-law conversion, server VAD, barge-in, pre-rendered 8 kHz prompts; Level 3 (1–1.5 days).
5. Hardening: timeouts, retries, failed-delivery fallback, privacy purge job, tests with recorded phone-quality audio (1 day).
6. Rehearse the live demo 3 times on venue-like Wi-Fi/mobile data; prepare the Level 1 fallback.

## 11. Acceptance criteria
- [ ] A call (or callback) completes golden flows G1 (pension) and G3 (LPG) in < 4 min median, with keypad fallback on every question.
- [ ] Sensitive-number interruption works on calls.
- [ ] With consent, WhatsApp delivers slip image + PDF + voice note + text within 60 s of hang-up. Without consent, nothing is sent.
- [ ] No raw phone numbers, recordings or Aadhaar/account digits persist after 24 h (verified by a test).
- [ ] F27: with consent, "Simulate day 7" places the follow-up call, records the outcome against the ref ID, and deletes the phone number; without consent, nothing is stored.
- [ ] The app still starts with `docker compose up` and no keys. Phone/WhatsApp show "not configured".

## 12. Open questions (answer before building)
- Can the college or a partner NGO act as the registered entity for an Indian number and WhatsApp Business verification?
- Which Indian CPaaS gives the fastest student/startup onboarding (Exotel vs Plivo vs others)? Check KYC requirements and time.
- Sarvam streaming STT on 8 kHz phone audio: accuracy on elderly Hindi speech? Measure with recorded test calls.
- WhatsApp voice-note format and Meta's current India pricing and template rules: verify in the official docs.
