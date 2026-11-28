# 07 — Top-5 Technical Feasibility (Phase 6)

_Built from the verified tech-stack research (Part 3 of this file, sourced 28 Nov 2026) plus competitor evidence from file 04. Prices and model names were checked against official pages on 28 Nov 2026. Many model names you may know are deprecated (OpenAI gpt-4o-transcribe, Sarvam Saarika and sarvam-30b API, Gemini 2.0 Flash)._

---

## Part 1 — Shared architecture (all five ideas)

All five ideas share one skeleton. That matters: if the team pivots late, most code carries over.

```
[Browser PWA]  mic + Silero VAD (vad-web) ──audio──▶ [API: FastAPI]
  big buttons, live transcript                         │
  plays TTS audio / pre-rendered prompts               ├─ STTProvider   : DemoScript | WebSpeech(client) | Sarvam Saaras v4 (codemix) | Deepgram/Google (alt)
                                                       ├─ Extractor     : LLM → JSON-schema slots (Sarvam-105b | Gemini 2.5 Flash-Lite) + regex/rule validators
                                                       ├─ DecisionEngine: deterministic rules / tables (NO LLM decides outcomes)
                                                       ├─ ResponseComposer: templates per language (+ optional LLM rephrase, constrained)
                                                       ├─ TTSProvider   : PreRendered cache | browser speechSynthesis | Sarvam Bulbul v4 Flash
                                                       └─ Artifact      : PDF/PNG (slip, report, form) + share link
docker-compose: web (port 3000) + api (8000) [+ optional profile: vosk-hi + piper-hi for offline]
No keys → DEMO MODE (scripted audio + transcripts + real UI + real rule engine) ; settings panel shows "SARVAM_API_KEY not set"
```

**Design rules from the evidence:**
1. **The LLM extracts; rules decide.** ARMMAN's FormBharo study found that form completion falls by up to ~41 points when the LLM gets real ASR transcripts instead of clean ones, and that deterministic validation recovers much of that loss (arXiv 2608.06027, Aug 2026).
2. **Confirm back every fact that matters.** Read numbers back digit by digit (as specified in the R1 prompt).
3. **Pre-render fixed prompts.** TTS is ~73% of the per-conversation cost on the Sarvam path (₹3.00 of ₹4.09).
4. **Keyless by default.** Gated Hugging Face models (IndicConformer, Indic Parler-TTS, IndicF5, Indic-Transcribe) need a token, which breaks the "starts without keys" rule. The offline profile should use **Vosk small-hi (Apache-2.0, 42 MB)** and **Piper hi (MIT)**, which are not gated.
5. **Browser speech is a fallback, not the plan.**
   - Chrome sends audio to a server by default; on-device recognition is desktop-only.
   - Not supported in Edge or Opera.
   - On Android, `getVoices()` lists voices that aren't installed and silently falls back to English.
   - Test on a cheap Android phone before demo day.
6. **Privacy by design (DPDP + Aadhaar Act s.29):**
   - Never take a full Aadhaar number (last 4 at most); redact 12-digit patterns before any LLM call.
   - No raw audio retention by default.
   - Spoken consent at the start of each session.
   - Synthetic data only in the demo.
   - Don't send real user audio to Gemini's free tier (its content is used to improve Google's products).

**Cost per 1,000 conversations** (assumes 2 min of user speech, 1,500 characters of bot speech, 9k input and 900 output tokens):
- Demo Mode: ₹0.
- Browser speech + Gemini 2.5 Flash-Lite (paid): ≈ $1.26.
- All-Sarvam: ≈ ₹4,093.
- Gemini Live: ≈ $37.
- Deepgram + ElevenLabs + small OpenAI: ≈ $72.

The ₹100 Sarvam signup credit covers ≈24 full conversations, enough to record the demo. Arithmetic is in Part 3 §7.

---

## Part 2 — Per-idea feasibility

### 2.1 Haq Saathi 2.0 — DBT Payment Doctor (rank 1)

**1. Required components:**
- Voice intake: hi-IN, plus Hinglish codemix, plus one regional language (Tamil or Bengali, depending on team fluency).
- Status-string decoder.
- Failure taxonomy and rule engine.
- Bilingual slip generator (PDF/PNG).
- Helper mode.
- Escalation draft.
- Pre-rendered prompt audio.

**2. Architecture:** the shared skeleton. DecisionEngine = a YAML/JSON table of **cause codes** (~15–25), each holding:
- `triggers`: spoken symptoms plus status strings, e.g. "UID is Disable for DBT", "Aadhaar Number is not seeded in NPCI", "Validation Pending Since Last 6 Month", PM-KISAN flags "e-KYC Status: No" / "Aadhaar Bank Seeding: No", NPCI mapper "Inactive";
- `responsible_office` (bank branch / CSC / block / district social welfare / PFMS via department);
- `exact_ask` (one sentence to say at the counter, in both languages);
- `documents`;
- `form_name` (e.g. NPCI seeding/DBT consent);
- `source_url` and `last_verified`.

Clarifying questions are chosen by **information gain over the remaining candidate causes** (at most 3). Unknown → "General CSC/bank check" slip, which lists what to ask the clerk to look up.

**2a. Design change after the independent review: make the status string optional (three input tiers).** The real pensioner usually *cannot* get or read a PFMS/PM-KISAN status string. Those strings are English and OTP-gated. If the demo relies on a helper reading a perfect string, judges will say "a form would do". So:
- **Tier 1, story only (default, voice-native).** The spoken story narrows the case to the 2–3 most likely causes via clarifying questions. Output: a **"questions to ask at the counter" slip**, e.g. "Is my Aadhaar seeded *and* NPCI-mapped to this account? Is the account KYC-frozen? Has my life certificate been recorded this year?" This alone prevents a wasted trip to the wrong office.
- **Tier 2, photo of an SMS, passbook entry or status screen.** OCR gives the exact string, which is decoded to a precise cause. This is the real AI step, and the user still speaks throughout.
- **Tier 3, a helper reads the status aloud** (helper mode).
- **New cause class: "state/treasury-side block".** For an Odisha-type software failure or a mass cancellation, the slip says **"no bank trip needed"** and gives a Samadhan Didi/CPGRAMS-ready escalation plus the district social welfare office contact. Preventing a wasted trip counts as impact.

**3. Data / integrations:**
- Public documents only: PFMS Validation/Payment Rejection Remedies PDF; PM-KISAN status flag definitions (PIB backgrounder Nov 2025); RBI inoperative-accounts circular (2 Dec 2024); NSAP guidelines; MoSJE scholarship DBT guidance (SIH25059).
- **No government API** (none verified public). Input is what the user reads out, an SMS, or (Round 3) a screenshot via OCR.

**4. Complexity:** Medium. The hard part is curating the taxonomy correctly, not the code. About 600–1,200 lines of own code [A].

**5. Major technical risks:**
- Hinglish ASR mishearing scheme names and numbers. Mitigation: confirm-back, picture-button fallback.
- Users can't read the status string. Mitigation: a symptom-only path plus a "General check" slip.
- Wrong cause leads to a wasted trip (the biggest *product* risk). Mitigation:
  - deterministic rules with sources;
  - a "last verified" date on each rule;
  - the slip tells the clerk what to check, not just what we concluded;
  - a "Mujhe pakka nahi pata" fallback.

**6. Privacy:**
- Only the last 4 digits of the account or Aadhaar number; 12-digit redaction.
- Slips store no Aadhaar.
- Consent line at the start.
- DPDP core obligations from 13 May 2027, but designed for them now.

**7. ASR errors / misunderstanding:**
- Confidence below 0.6 → re-ask shorter.
- Second failure → picture tiles for that question.
- Facts below 0.8 confidence are confirmed back.
- A summary confirmation ("Aapki budhapa pension March se nahi aayi. Sahi?") before deciding.

**8. Demonstrating reliability:**
- A **test-case suite of 25–40 scripted cases** (cause × language × noise), run in CI. Report "cause-correct on N/N scripted cases" and "M/K real-user cases where a bank/BC agent agreed with the slip".
- Demo Mode plays 3 golden cases.
- A live "try it" path uses browser speech.

### 2.2 Padh Ke Sunao — reading coach + parent voice report (rank 2)

1. **Components:** passage library (graded, child and adult content); word-level ASR; forced alignment against the passage; WCPM and miscue scoring; parent voice report (TTS) and WhatsApp-style audio note.
2. **Architecture:** shared skeleton. DecisionEngine = an alignment scorer (Levenshtein on word sequences, tolerant to dialect).
3. **Data:** open graded passages ([A] Pratham StoryWeaver, CC-BY; licence to verify). No external API.
4. **Complexity:** Medium–high. Child speech is hard for ASR; alignment needs word timestamps, which are not available from the browser Web Speech API.
5. **Risks:**
   - ASR under-recognises child speech, so a correct reading is marked as a miss. That is demotivating, and it is the core failure.
   - Google Read Along already does on-device reading feedback for 30M+ kids.
6. **Privacy:** **Children's voice.** DPDP needs verifiable parental consent for under-18s. No audio retention.
7. **ASR errors:** Lenient scoring; report only "struggle patterns" seen 2+ times; a human-listener spot-check mode.
8. **Reliability demo:** Agreement between ASR miscues and a human listener on 10 recorded readings (with consent).

### 2.3 Visit Bolo — ASHA voice-to-form (rank 3)

1. **Components:** Hindi voice note capture; ANC field extraction (RCH-like schema); numeric read-back; danger-sign rules (MoHFW thresholds); offline queue; CSV/JSON export.
2. **Architecture:** shared skeleton. DecisionEngine = field validators (BP ranges, gestational week) and red-flag rules.
3. **Data:** RCH/ANMOL ANC field definitions; MoHFW danger-sign list. **No write-back API into ANMOL/RCH**, so integration needs NHM.
4. **Complexity:** Medium.
5. **Risks:**
   - Misheard vitals hide a danger sign (safety-critical).
   - ASR on rural accents.
   - ARMMAN FormBharo (pilot) and others are already in the space.
6. **Privacy:** Pregnant women's health data; government is the data fiduciary; avoid cloud LLMs for real data.
7. **ASR errors:** Every number read back and confirmed; danger flags only advise referral.
8. **Reliability demo:** Field-level accuracy against a typed gold form on 20 scripted visit notes; time per record, voice vs typing.

### 2.4 Pehle Bolo — OPD patient voice intake (rank 4)

1. **Components:** kiosk/phone interview (5–6 questions); symptom, duration, medicine and allergy extraction; one-screen English doctor summary; token link.
2. **Architecture:** shared skeleton. DecisionEngine = a question script; **no triage logic**.
3. **Data:** None external. A hospital partner is needed for a pilot.
4. **Complexity:** Medium.
5. **Risks:** A wrong or missed symptom misleads the doctor; noisy waiting rooms; competition (O-Health, EkaCare scribe, many prototypes).
6. **Privacy:** Health data; kiosk consent; no retention.
7. **ASR errors:** Read the summary back to the patient before sending; flag low-confidence fields to the doctor.
8. **Reliability demo:** Medical-student raters score summary accuracy on 10 role-played patients.

### 2.5 Turant — cyber-fraud golden-hour responder (rank 5)

1. **Components:** voice incident intake; SMS/UTR/VPA parser; NCRP-format complaint text; bank dispute/freeze letter; "call 1930 now" script; scam-check mode.
2. **Architecture:** shared skeleton. DecisionEngine = fraud-type classifier rules (from I4C advisories) and required-field checklist.
3. **Data:** NCRP form fields (public); bank letter templates. No API to NCRP, so the user still submits.
4. **Complexity:** Low–medium.
5. **Risks:**
   - **Strategic, not technical:** Telangana's Cyber Sarathi AI voice agent is in pilot, and MHA ordered an AI + multilingual 1930 revamp (Jun 2026).
   - Mis-parsed UTR.
6. **Privacy:** Financial identifiers; mask the account number; no OTP/PIN capture (interrupt if spoken).
7. **ASR errors:** Read the UTR and amount back digit by digit; prefer the pasted SMS over speech for identifiers.
8. **Reliability demo:** Field completeness against a gold standard on 20 scripted incidents; time-to-complete-report.

---

## Part 2b — Feasibility comparison

| | Haq Saathi 2.0 | Padh Ke Sunao | Visit Bolo | Pehle Bolo | Turant |
|---|---|---|---|---|---|
| Core AI difficulty | Med (taxonomy curation) | **High** (child ASR + alignment) | Med (numbers safety) | Med | Low–Med |
| External data/API needed | No (public docs) | No | Needs NHM for real use | Needs hospital | No |
| Keyless Demo Mode convincing? | **Yes** (rules run for real) | Partly (scoring needs real ASR) | Yes | Yes | Yes |
| Safety-critical errors | Wasted trip | Demotivation | **Hidden danger sign** | Misleading summary | Wrong UTR |
| Real-user validation this weekend | Medium (campus-staff families, BC agent) | Medium (children + consent) | **Hard** (ASHAs) | Hard (mock only) | Easy (families) |
| Reuse if we pivot late | — | Skeleton only | High | High | **High** |

---

# Part 3 — Verified tech-stack research (agent file, full)


**Researched:** 28 Nov 2026 (every source below was fetched that day unless a date is given).
**Method:** WebSearch and WebFetch against official docs and pricing pages wherever possible. Secondary sources are labelled **[secondary]**. Vendor-reported accuracy numbers are labelled **[vendor claim]**.
**Caveat on method:** WebFetch returns a model's summary of each page, not the raw page. Re-check any number before it goes on a slide; the URL is given for each one.
**Currency:** prices stay in the currency the source uses. No USD/INR conversion is applied because no exchange rate was sourced.

---

## 0. Key findings at a glance

1. **The no-keys rule is easy to meet with a Demo Mode plus browser Web Speech.** Real providers then switch on when keys are present. Chrome's speech recognition is server-backed by default. On-device recognition only shipped on **desktop**, not Android ([blink-dev intent, Jan 2025](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM)).
2. **Sarvam is the strongest India-native paid option.** It covers STT (Saaras v4, 22 Indic languages plus English, has a codemix mode, streams over WebSocket), TTS (Bulbul v4 Flash / v3, 11 languages) and LLMs (sarvam-105b) on one key. New verified users get **₹100 free credit** ([pricing](https://docs.sarvam.ai/api/getting-started/pricing)). Saarika is now **deprecated**, so use Saaras.
3. **Several model names you may know are deprecated:** OpenAI `gpt-4o-transcribe` and `gpt-4o-mini-transcribe`, and Sarvam `sarvam-30b` and Saarika. Gemini 2.0 Flash was shut down on 1 Jun 2026.
4. **Most self-hosted Indic models on Hugging Face are gated:** IndicConformer, Indic Parler-TTS, IndicF5, Indic-Transcribe and pyannote community-1. Downloading them needs an HF token, which clashes with "starts with no keys" unless the weights are baked into the image. **Vosk (Apache-2.0) and Piper (MIT) voices are the non-gated offline fallback.**
5. **Telephony is not realistic for students in 2.5 days.** Twilio sells no Indian numbers. Plivo and Exotel need business KYC (GST, CoI or Udyam).
6. **Meta's WhatsApp Cloud API test number** can message up to 5 recipients for free. That is fine for a demo but not a launch.
7. **DPDP's core obligations start on 13 May 2027.** Build consent, minimisation and erasure in now anyway. Do not store Aadhaar numbers: UIDAI requires an Aadhaar Data Vault for any entity that stores them.

---

## 1. Speech-to-text (STT) for Indian languages

| Provider / model | Languages (Indic) | Streaming | Price (as of 28 Nov 2026) | Free tier | Offline / self-host | Licence | Source |
|---|---|---|---|---|---|---|---|
| **Sarvam Saaras v4** (`saaras:v4`, default; v3 legacy, v2.5 deprecated; Saarika deprecated) | 22 Indic + English, with auto language detection. Modes: transcribe, translate, verbatim, translit, codemix | Yes, WebSocket. REST limited to 30 s per request; Batch API up to 2 h | ₹0.49/min PAYG (₹0.45 Pro, ₹0.41 Growth); with diarization (batch) ₹0.59/min. Excl. GST | ₹100 credit on signup, never expires | A self-hosted "Saaras v4" is listed on the pricing page (terms not checked) | Proprietary API | [models/saaras](https://docs.sarvam.ai/api/getting-started/models/saaras.md), [pricing](https://docs.sarvam.ai/api/getting-started/pricing) |
| **Bhashini (ULCA / Dhruva)** | Indian languages via ISO-639 codes; no full list on the page | A WebSocket ASR API is documented | Not stated. Docs say API usage is **"for the purposes of PoC only"**; production needs the paid version | Appears free for PoC. Register, verify email, generate a key (max 5 keys) | No | Government service | [Bhashini API docs](https://bhashini.gitbook.io/bhashini-apis/), [onboarding](https://bhashini.gitbook.io/bhashini-apis/pre-requisites-and-onboarding), [WS ASR](https://dibd-bhashini.gitbook.io/bhashini-apis/websocket-asr-api) |
| **AI4Bharat IndicConformer 600M multilingual** | 22 official Indian languages | CTC/RNNT decoding; streaming not documented | Free | n/a | Self-host via HF `transformers` (trust_remote_code) or the AI4Bharat NeMo fork. **CPU feasibility not documented.** **Gated on HF** | MIT | [HF card](https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual), [GitHub](https://github.com/AI4Bharat/IndicConformerASR) |
| **Indic-Transcribe (Bodhan AI + AI4Bharat)** core/flex, 1.2B, built on nvidia/canary-1b-v2 | 25 (22 scheduled + Indian English + Bhojpuri + Bhili) | Not stated | Free weights | n/a | Self-host. 4.6 GB checkpoint; only GPU figures given. **Gated** | "Indic Open Model License v1.0": hosting it as an API for others needs written sign-off unless nonprofit, government or academic | [HF card](https://huggingface.co/bodhan-ai/indic-transcribe-core), [Business Today 18 Aug 2026](https://www.businesstoday.in/technology/artificial-intelligence/story/from-hindi-to-regional-accents-this-new-ai-model-is-built-to-understand-26-indian-languages-549708-2026-08-18) [secondary] |
| **AI4Bharat IndicWhisper (Vistaar)** | Fine-tuned Whisper per language | No | Free | n/a | Self-host | MIT ("applies to all the fine-tuned language models") | [Vistaar GitHub](https://github.com/AI4Bharat/vistaar) |
| **OpenAI Whisper / faster-whisper / whisper.cpp** | Multilingual. Vanilla quality on Indic is poor (see §5) | whisper.cpp / faster-whisper: chunked | Free | n/a | Yes, CPU. faster-whisper small int8 on an i7-12700K (8 threads) transcribed 13 min of audio in 1m42s using 1,477 MB RAM; whisper.cpp fp32 took 2m05s | MIT (faster-whisper) | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) |
| **Groq-hosted Whisper** | Whisper languages | No | `whisper-large-v3` $0.111/h; `-turbo` $0.04/h | Free tier: 20 RPM, 2K RPD, 7.2K audio-seconds/hour, 28.8K audio-seconds/day | No | API | [Groq models](https://console.groq.com/docs/models), [rate limits](https://console.groq.com/docs/rate-limits) |
| **OpenAI `gpt-transcribe`** (current). `gpt-4o-transcribe` and `gpt-4o-mini-transcribe` are **deprecated** | No language list. Accepts multiple language hints for code-switching | Yes (Realtime transcription sessions) | $0.0045/min | **Free tier not supported** | No | API | [gpt-transcribe](https://developers.openai.com/api/docs/models/gpt-transcribe), [gpt-4o-transcribe](https://developers.openai.com/api/docs/models/gpt-4o-transcribe.md) |
| **OpenAI Realtime** `gpt-realtime-2.1-mini` | n/a | Speech-to-speech | Audio $10 in / $20 out per 1M tokens; text $0.60 / $2.40 | No | No | API | [OpenAI pricing](https://developers.openai.com/api/docs/pricing) |
| **Google Cloud STT Chirp 3** (`chirp_3`) | hi-IN, en-IN (with diarization); bn, ta, te, mr, gu, kn, ml, pa-Guru, or, as (-IN) without diarization. ur-IN not listed (ur-PK only). Needs a regional endpoint (not global) | Yes (StreamingRecognize). Diarization not available in streaming | V2 standard list price $0.016/min for 0–500K min. The page groups "chirp" in the Standard model group, so it most likely applies (verify). Dynamic batch $0.003/min | No V2 free tier (the 60 min/month tier is V1 only). $300 general GCP new-customer credit | No | API | [Chirp 3](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3), [languages](https://docs.cloud.google.com/speech-to-text/docs/speech-to-text-supported-languages), [pricing](https://cloud.google.com/speech-to-text/pricing/) |
| **Deepgram Nova-3** | Multilingual (code-switching) list includes hi, ta, bn, te, mr, kn, gu. ml, pa, ur are monolingual only. Flux multilingual includes hi | Yes | Nova-3 Multilingual $0.0058/min (promo; previously $0.0092); Monolingual $0.0048 | **$200 credit**, no card | No | API | [pricing](https://www.deepgram.com/pricing), [models](https://developers.deepgram.com/docs/models-overview) |
| **ElevenLabs Scribe** v2 / v3 / v3 Live | 90+ languages incl. all 12 major Indic. Scribe v2 tiers [vendor claim]: Kannada and Malayalam "Excellent ≤5% WER"; Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Odia ">5–10%"; Assamese, Punjabi ">10–20%"; Urdu ">25–50%" | Yes (v3 Live, "~150ms" claimed) | Scribe v2 $0.20/h; realtime $0.22/h | Free plan 10k credits/month, commercial use "limited" | No | API | [API pricing](https://elevenlabs.io/pricing/api), [STT capabilities](https://elevenlabs.io/docs/overview/capabilities/speech-to-text), [realtime page](https://elevenlabs.io/realtime-speech-to-text-api), [plans](https://elevenlabs.io/pricing) |
| **Azure AI Speech** | as, bn, gu, hi, kn, ml, mr, or, pa, ta, te, ur (-IN) plus en-IN: real-time, batch and fast transcription | Yes | **Could not verify**: the pricing page showed "$-" placeholders | F0 tier: 5 audio hours/month real-time STT | No (containers not checked) | API | [language support](https://learn.microsoft.com/azure/ai-services/speech-service/language-support?tabs=stt), [pricing](https://azure.microsoft.com/en-us/pricing/details/speech/) |
| **Gemini audio input / Live** | No Indic language statement on the audio page | Live API: yes | `gemini-3.1-flash-live-preview`: audio in $0.005/min, out $0.018/min. `gemini-2.5-flash-lite` audio in $0.30/1M tokens. 32 tokens per second of audio | Free tier listed as "Free of charge" for these models, **but free-tier content is used to improve Google's products** | No | API | [pricing](https://ai.google.dev/gemini-api/docs/pricing), [audio](https://ai.google.dev/gemini-api/docs/audio) |
| **Browser Web Speech API** (`SpeechRecognition`) | Set `lang` (e.g. `hi-IN`). **No official per-locale list found for Chrome** | Interim results | Free | n/a | Default lets the browser go remote. `processLocally=true` plus `install()` downloads about 60 MB language packs, **desktop only** (Chrome 138 target; Android not included) | n/a | [caniuse](https://caniuse.com/speech-recognition), [MDN guide](https://developer.mozilla.org/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API), [blink-dev](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM) |
| **Vosk** | Hindi (`vosk-model-small-hi-0.22` 42 MB; `hi-0.22` 1.5 GB), Indian English, Telugu (small), Gujarati. No Tamil, Malayalam or Bengali | Yes (Kaldi streaming) | Free | n/a | **Yes, fully offline on CPU, not gated** | Apache-2.0 | [Vosk models](https://alphacephei.com/vosk/models) |

**Browser support (caniuse, 28 Nov 2026):** SpeechRecognition is "partial" in Chrome desktop, Chrome Android 157, Safari / iOS Safari, Samsung Internet and UC Browser. It is **not supported in Edge or Opera** per caniuse, and disabled by default in Firefox. Global usage is 88.82%, all of it partial ([caniuse](https://caniuse.com/speech-recognition)). MDN: when a browser uses an online service, "your apps won't work offline" ([MDN](https://developer.mozilla.org/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API)).

**Bhashini reliability and rate limits:** could not find official figures. Treat it as best-effort and PoC-only.

**Sarvam reliability:** third-party monitors log incidents. One example: all Sarvam API endpoints returned errors or timed out for about 3 h on 26 Mar 2026 ([isdown](https://isdown.app/status/sarvam-ai/incidents/560865-api-service-disruption-all-apis-affected)) [secondary]. Status page: [status.sarvam.ai](https://status.sarvam.ai/incidents/01KMM94MN12MXRQEYGC16KACX1).

**Sarvam rate limits (PAYG):** STT REST 60 req/min; STT WebSocket 20 concurrent; TTS 60 req/min; sarvam-105b 60 req/min. A `402` means credits are exhausted ([pricing](https://docs.sarvam.ai/api/getting-started/pricing)).

---

## 2. Text-to-speech (TTS) for Indian languages

| Provider / model | Languages | Streaming | Price | Free | Offline | Licence | Source |
|---|---|---|---|---|---|---|---|
| **Sarvam Bulbul v4 Flash** (`bulbul:v4-flash`, recommended) / **v3** (API default) | 11 (10 Indic + English). v4 has 200+ personas; v3 has 37 speakers | REST (2,500 chars), HTTP stream (3,500), WebSocket | v4 Flash ₹2.00 per 1K chars PAYG; v3 ₹3.00 per 1K | ₹100 credit | No | API | [bulbul](https://docs.sarvam.ai/api/getting-started/models/bulbul.md), [pricing](https://docs.sarvam.ai/api/getting-started/pricing) |
| **AI4Bharat Indic Parler-TTS** | 21 official (incl. Hindi, Tamil, Bengali, Telugu, Marathi, etc.) plus 3 unofficial; 69 voices | Inference guide mentions streaming | Free | n/a | Self-host. 0.9B params. **CPU performance not documented. Gated** | Apache-2.0 | [HF card](https://huggingface.co/ai4bharat/indic-parler-tts) |
| **AI4Bharat IndicF5** | 11 Indic | n/a | Free | n/a | About 0.4B params. **Needs a reference audio clip plus its transcript** (voice cloning). Gated. The card now recommends "Indic-Speak" (22 languages) | MIT | [HF card](https://huggingface.co/ai4bharat/IndicF5) |
| **Google Cloud TTS Chirp 3: HD** | bn, en, gu, hi, kn, ml, mr, ta, te, ur (-IN). pa-IN in Preview | Yes | Chirp 3 HD $30/1M chars (first 1M free/month); WaveNet/Standard $4/1M (first 4M free); Neural2 $16/1M | Monthly free characters (above) | No | API | [Chirp 3 HD](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd), [pricing](https://cloud.google.com/text-to-speech/pricing) |
| **ElevenLabs** | Eleven v3 and v4 Turbo: as, bn, gu, hi, kn, ml, mr, or, pa, ta, te, ur. **Flash v2.5 and Multilingual v2: Hindi and Tamil only** | Yes. Flash v2.5 "~100ms" median model latency [vendor claim] | Flash/Turbo $0.04 per 1K chars; v2/v3 $0.08 per 1K chars | 10k credits/month | No | API | [models](https://elevenlabs.io/docs/overview/models), [API pricing](https://elevenlabs.io/pricing/api) |
| **Azure neural TTS** | An Indian voices GA blog exists (page modified Nov 2024); per-locale voice list **not verified** | Yes | **Could not verify** (masked) | F0 tier: 0.5M neural chars/month | No | API | [pricing](https://azure.microsoft.com/en-us/pricing/details/speech/), [blog](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/announcing-ga-of-new-indian-voices/4247044) |
| **Gemini TTS** (`gemini-3.1-flash-tts-preview`, `gemini-2.5-flash-preview-tts`) | Not verified for Indic | n/a | 3.1: $1.00/1M input, $20/1M audio output; 2.5: $0.50 / $10 | Free tier listed | No | API | [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing) |
| **Browser `speechSynthesis`** | Depends on the OS TTS engine. On Android, Chrome returns "an unfiltered list of languages/regions", **including languages whose voice pack is not installed**. Picking one silently falls back to English. Uses underscore tags such as `en_us` | n/a | Free | n/a | `localService` flags offline voices | n/a | [Readium WebSpeech notes](https://readium.org/speech/docs/WebSpeech.html) [secondary, data from Apr 2024], [MDN](https://developer.mozilla.org/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API) |
| **Piper TTS** | Visible language folders include **hi, bn, ml, mr, ne, te**. No Tamil folder in the visible list | n/a | Free | n/a | **Yes, offline CPU, not gated** | Repo licence tag: MIT (individual voice datasets may differ; check each voice's MODEL_CARD) | [piper-voices](https://huggingface.co/rhasspy/piper-voices), [file tree](https://huggingface.co/rhasspy/piper-voices/tree/main) |

---

## 3. LLMs for Indic conversational extraction and tool calling

| Model | Indic ability (sourced) | Tool calling | Price | Free tier | Licence / hosting | Source |
|---|---|---|---|---|---|---|
| **Sarvam 105B** (`sarvam-105b`, `-conversations`) | Sarvam's flagship; `sarvam-30b` is deprecated in favour of it | Yes (the LiveKit plugin lists tool calling) | ₹10 in / ₹25 out per 1M tokens (introductory pricing "through the end of 2026") | ₹100 credit | API; open weights on HF under Apache-2.0 | [pricing](https://docs.sarvam.ai/api/getting-started/pricing), [sarvam-30b doc](https://docs.sarvam.ai/api/getting-started/models/sarvam-30b.md), [HF 105b](https://huggingface.co/sarvamai/sarvam-105b) |
| **Sarvam 30B (open weights)** | MoE, 32B total / 2.4B active, 22 Indian languages; the card says it can do multilingual voice calls with tool calls | Yes (deprecated API doc: "Native tool calling"; 64K context) | Self-host | n/a | Apache-2.0. Community quantizations for llama.cpp, Ollama, LM Studio | [HF](https://huggingface.co/sarvamai/sarvam-30b) |
| **Gemini 2.5 Flash-Lite** | No Indic benchmark found on Google's page | Yes (Gemini API) | $0.10 in (text) / $0.40 out per 1M; audio in $0.30 | Free tier (content used to improve products). **RPM/RPD shown only in AI Studio; not verified** | API | [pricing](https://ai.google.dev/gemini-api/docs/pricing), [rate limits](https://aistudio.google.com/docs/rate-limits) |
| **Gemini 3.1 Flash-Lite / 3 Flash preview / 3.5 Flash** | n/a | Yes | 3.1 Flash-Lite $0.25/$1.50; 3 Flash preview $0.50/$3.00; 3.5 Flash $1.50/$9.00 | Free tier listed | API | [pricing](https://ai.google.dev/gemini-api/docs/pricing) |
| **OpenAI small models** | n/a | Yes | The cheapest listed is `gpt-6-luna` at $0.05 in / $0.25 out per 1M. gpt-4o-mini and gpt-4.1-mini **no longer appear** in the standard tables | Not verified | API | [OpenAI pricing](https://developers.openai.com/api/docs/pricing) |
| **Groq** | n/a | Yes | `openai/gpt-oss-20b` $0.075/$0.30; `gpt-oss-120b` $0.15/$0.60. Llama 3.1 8B / 3.3 70B listed as **"Contact sales"** | Free tier, e.g. gpt-oss-120b 30 RPM / 1K RPD / 8K TPM | API | [models](https://console.groq.com/docs/models), [limits](https://console.groq.com/docs/rate-limits) |
| **Krutrim** | Krutrim-2 (12B) | n/a | **Not verified** | n/a | The company is "shifting from AI model development to cloud services" (5 May 2026). **Avoid** | [Yahoo Finance, May 2026](https://finance.yahoo.com/sectors/technology/articles/india-first-genai-unicorn-shifts-131850629.html) [secondary] |
| **Local via Ollama (small)** | In a Hindi benchmark suite (MT-Bench-Hi, IFEval-Hi, BFCL-Hi function calling, etc.), **Gemma-2-9b-it** was the strongest small model (BFCL-Hi 50.51). **Nemotron-4-Mini-Hindi-4B** led small models on BFCL-Hi at 52.82. Llama-3.2-3B and Gemma-2-2b trailed. No small Qwen was tested | BFCL-Hi measures function calling | Free | n/a | Various | [arXiv 2508.19831](https://arxiv.org/html/2508.19831v2) |

Practical note (my inference, not sourced): an LLM is the riskiest component for code-mixed slot extraction. Use JSON-schema / structured output, plus a regex or rule validator for numbers, dates and IDs.

---

## 4. Voice infrastructure

| Component | Facts | Licence | Source |
|---|---|---|---|
| **Silero VAD** | About 2 MB JIT model; under 1 ms per 30+ ms chunk on one CPU thread; 8 kHz and 16 kHz; ONNX supported. Trained on corpora covering 6,000+ languages | **MIT** per the LICENSE file. A README badge says CC BY-NC 4.0; the LICENSE file says MIT | [GitHub](https://github.com/snakers4/silero-vad), [LICENSE](https://raw.githubusercontent.com/snakers4/silero-vad/master/LICENSE) |
| **Browser VAD** `@ricky0123/vad-web` / `vad-react` | Runs Silero VAD in the browser via ONNX Runtime Web. Mobile support not stated | Licence not verified | [GitHub](https://github.com/ricky0123/vad) |
| **LiveKit Agents** | Framework under Apache-2.0; turn-detector models under the separate "LiveKit Model License". Telephony stack supported. `livekit-plugins-sarvam` 1.9.0 (25 Nov 2026) provides Saaras STT, Bulbul TTS and sarvam-30b/105b LLM with tool calling. Hindi turn-detection support **not verified** | Apache-2.0 | [agents](https://github.com/livekit/agents), [PyPI plugin](https://pypi.org/project/livekit-plugins-sarvam/) |
| **Pipecat** | Services include Sarvam (STT/LLM/TTS), Google, Deepgram, ElevenLabs and Gemini Multimodal Live. Exotel, Plivo and Twilio are frame **serializers**; transports include WebSocket, SmallWebRTC, Daily, LiveKit and WhatsApp | BSD-2-Clause | [GitHub](https://github.com/pipecat-ai/pipecat) |
| **Twilio (India)** | **Does not offer Indian local or mobile numbers.** Outbound calls to India "can only be made from international (non-Indian) numbers". Voice OTP is not permitted. Outbound to Indian mobile $0.0496/min; WebRTC client $0.004/min | n/a | [support](https://support.twilio.com/hc/en-us/articles/22550748886043-Does-Twilio-offer-Local-or-Mobile-United-Arab-Emirates-UAE-or-India-phone-numbers), [guidelines](https://www.twilio.com/en-us/guidelines/in/voice), [pricing](https://www.twilio.com/voice/pricing/in) |
| **Plivo (India)** | Domestic calls ₹0.38/min in or out (30 s pulse); browser/WebRTC ₹0.25/min; number rental ₹200/month; $10 free trial credit. **Indian numbers need an India-region org plus business KYC (GST, CoI or Udyam; "Business PAN alone is not accepted")** | n/a | [pricing](https://www.plivo.com/voice/pricing/in/), [rent India numbers](https://www.plivo.com/docs/numbers/rent-india-numbers.md) |
| **Exotel** | Trial: limited credits, shared trial number, expires after 15 days, no card needed. Production numbers and go-live need KYC (business identity, GST/CoI/Shop licence, PAN); review takes 1–3 business days (up to 5). Per-minute rates not published on the FAQ | n/a | [pricing FAQ](https://developer.exotel.com/docs/faqs/pricing-plans), [KYC](https://developer.exotel.com/docs/getting-started/kyc-verification) |
| **Knowlarity** | Not researched (time) | n/a | n/a |
| **WhatsApp Business Platform (Cloud API)** | Test number sends free messages to **up to 5 recipients**. Per-message pricing since 1 Jul 2025. Since **1 Oct 2026**: 1,000 free service messages per number per month, then charged; utility messages inside the window are now charged. India utility ≈ **₹0.115 per message** before GST [secondary]. Non-INR accounts must migrate by 31 Dec 2026 | n/a | [get started](https://developers.facebook.com/docs/whatsapp/cloud-api/get-started/), [pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing), [Goodreturns 30 Sep 2026](https://www.goodreturns.in/news/whatsapp-business-new-rules-from-october-1-service-messages-to-become-chargeable-check-india-rates-1538179.html) |

**Realistic for this hackathon?**
- **Phone/IVR:** no. KYC and business documents are needed; at most a recorded mock call. Pitch it as roadmap.
- **WhatsApp voice notes:** possible as an optional demo through the test number. It needs a Meta developer account, a public webhook URL and a token, so it **cannot** be part of the no-keys main screen. Whether audio arrives via webhook was not confirmed on the page fetched.

---

## 5. Benchmarks: diarization, noise and code-mixing

All numbers are WER % (lower is better) unless noted. Each one is copied from its source.

**IndicVoices** (AI4Bharat, ACL Findings 2024): 7,348 h, 22 languages, 16,237 speakers, 145 districts; 74% extempore, 17% conversational, 9% read; CC BY 4.0 ([arXiv 2403.01926](https://arxiv.org/html/2403.01926v1)). Table 7 (average WER on the IndicVoices test set):

| Language | IndicASR | Google USM | Azure | Whisper |
|---|---|---|---|---|
| Hindi | 15.0 | 20.5 | 27.2 | 34.0 |
| Tamil | 31.2 | 58.9 | 61.2 | 78.4 |
| Bengali | 15.9 | n/r | 33.6 | 93.2 |

**Vistaar** (AI4Bharat, Interspeech 2023), Hindi average WER across 7 benchmarks: IndicWhisper 13.6; Nvidia-large 18.6; Nvidia-medium 19.4; Azure STT 20.0; IndicWav2vec 21.0; Google STT 23.9. IndicWhisper per-language averages: Bengali 20.1, Hindi 13.6, Tamil 25.3 ([GitHub](https://github.com/AI4Bharat/vistaar)).

**Vanilla Whisper on Kathbath** (read speech), pretrained Whisper-Medium: Hindi 42.64, Tamil 63.90, Bengali 134.98. Fine-tuned Large: Hindi 9.56, Tamil 22.80, Bengali 11.34. Whisper's tokenizer over-splits Indic scripts (Malayalam sentence 79 tokens vs 31 with a custom tokenizer), which slows decoding ([arXiv 2412.19785](https://arxiv.org/pdf/2412.19785)).

**IndicConformer 600M:** Hindi WER 13.2 on Vaani-Benchmark-V1.0 ([HF](https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual)).

**Indic-Transcribe** [vendor claim, OIWER metric, not standard WER] on "Voice of India", average: Indic-Transcribe-core 8.7; Saaras V3 10.7; flex 11.3; Indic Conformer 17.8; Gemini 3 Pro 21.1; Gemini 3 Flash 23.1 ([HF](https://huggingface.co/bodhan-ai/indic-transcribe-core)).

**Sarvam Saaras v4** (released 25 Sep 2026) [vendor claim]: 16.03% WER on IndicContextEval with keyword prompting; language-ID error 5.22% across 22 languages. Streaming time to first token is claimed under 150 ms. **No code-mix WER is published** ([blog](https://www.sarvam.ai/blogs/introducing-saaras-v4)).

**Vosk Hindi:** small model 20.89 (IITM Challenge) / 24.72 (MUCS); large 14.85 (CV) / 13.11 (MUCS) ([Vosk](https://alphacephei.com/vosk/models)).

**Diarization (pyannote):** MIT; pipelines `community-1` (open, needs an HF token and accepted conditions), `precision-2` (paid pyannoteAI API, free credits) and `legacy` 3.1. DER examples for community-1: AMI-IHM 17.0, CALLHOME 26.7, DIHARD3 20.2. **No Indian-language diarization benchmark listed** ([GitHub](https://github.com/pyannote/pyannote-audio)). Sarvam also offers batch STT with diarization (₹0.59/min). Google Chirp 3 offers diarization for hi-IN and en-IN only, and not in streaming.

**Code-mixing / Hinglish:** I found **no independent, published code-mixed WER benchmark** comparing current commercial APIs. Sarvam has a `codemix` mode, and Deepgram Nova-3 multilingual and OpenAI gpt-transcribe accept multiple language hints, but none of these come with independent numbers.

**Noise robustness:** no Indic-specific noisy-audio WER found beyond the vendor claims above. IndicVoices (mostly extempore, collected in 145 districts) is the closest proxy for realistic audio.

---

## 6. Privacy: DPDP Act 2023, DPDP Rules 2025 and the Aadhaar Act

- **DPDP Rules notified 13/14 Nov 2025**, with an 18-month phased rollout ([PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf)). Phases per [Khaitan & Co](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20Digital%20Personal%20%20Data%20Protection%20Rules%20-%2015%20November%202025.pdf) [secondary, law firm]:
  - **Immediately:** definitions, the Board, and government powers.
  - **13 Nov 2026:** consent-manager registration.
  - **13 May 2027:** core consent and fiduciary obligations.
- **Consent notice** must be separate, "clear and easy to understand", purpose-specific and withdrawable ([PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf)). For low-literacy users that implies a **spoken consent prompt in the user's language**. That is my inference, not a legal requirement stated in the source.
- **Breach:** tell affected users "without delay". The detailed report to the Board is due within **72 hours** of becoming aware (Khaitan).
- **Rights:** access, correction and erasure requests must be handled within a maximum of 90 days (PIB).
- **Retention:** Seventh Schedule purposes require keeping personal data, traffic data and logs for at least 1 year (Khaitan).
- **Children:** verifiable parental consent, with exemptions for essential services such as healthcare and education (PIB).
- **Penalties:** up to ₹250 crore for failing to keep reasonable security safeguards; up to ₹200 crore for breach-notification and children's-data violations; up to ₹50 crore for others (PIB).
- **Voice recordings:** a recording of an identifiable person is personal data (it is digital data about an identifiable individual). The DPDP Act has no special "sensitive/biometric" category. This is my reading; no source verified it.
- **Aadhaar Act s.29:**
  - (1) Core biometrics are never shared.
  - (4) An Aadhaar number, demographic information or photograph must not be published, displayed or posted publicly except as regulations allow ([s.29 text](https://www.advocatekhoj.com/library/bareacts/aadhaar2016/29.php)).
- **UIDAI Aadhaar Data Vault FAQ (v10, 03 Nov 2025):**
  - Requesting entities storing full Aadhaar numbers must use an ADV with an HSM.
  - Aadhaar numbers "should not be stored in any other storage than Aadhaar Data Vault".
  - Aadhaar numbers entered in an authentication app must not be stored in any form ([UIDAI FAQ](https://www.uidai.gov.in/images/FAQs_Aadhaar_Data_Vault_03112025_v10.pdf)).
- **Free-tier LLM APIs:** Gemini free-tier content "is used to improve Google's products"; paid-tier content is not ([pricing](https://ai.google.dev/gemini-api/docs/pricing)). Do not send real beneficiary voice through free tiers.

**Design rules for the prototype (my recommendations):**
1. Never ask for or store a full Aadhaar number. At most the last 4 digits, masked. Redact 12-digit patterns from transcripts before storage or LLM calls.
2. Don't persist raw audio by default. Keep transcripts with a TTL and offer "delete my data".
3. Give a spoken consent line at session start and log the consent with a timestamp.
4. Use only synthetic or scripted data in the demo.

---

## 7. Recommended stacks

### Assumptions used for every cost estimate (mine, not sourced)
One **conversation** means:
- 2.0 min of user speech sent to STT;
- bot reply text totalling 1,500 characters sent to TTS, about 1.5 min of audio (the duration is an assumption);
- 6 LLM turns, totalling 9,000 input tokens and 900 output tokens.

Prices exclude GST and taxes.

### DEFAULT STACK: "Demo Mode first, progressive enhancement"
How it degrades:
1. **No keys (the judges' `docker compose up`):**
   - The app opens straight into **Demo Mode**. Scripted Hindi, Hinglish and Tamil audio clips with pre-computed transcripts and extraction JSON play through the *real* UI pipeline.
   - A **"Try live (browser)"** button uses Web Speech `SpeechRecognition` (`lang=hi-IN` etc.) and `speechSynthesis`, with a rule-based or regex extractor for slots.
   - The settings panel shows "SARVAM_API_KEY not set", "GEMINI_API_KEY not set" and so on.
2. **With `SARVAM_API_KEY`:**
   - Saaras v4 STT: REST for clips of 30 s or less, WebSocket for streaming, `mode=codemix` for Hinglish.
   - Bulbul v4 Flash TTS and sarvam-105b with tool calling, all on one key and one bill, India-hosted vendor.
3. **Optional `GEMINI_API_KEY`:** Gemini 2.5 Flash-Lite as the LLM, or as a fallback STT through audio input.

Components:
- **Frontend:** a PWA with `@ricky0123/vad-web` (Silero) for end-of-speech detection, big icon buttons, audio-first UI.
- **Backend:** FastAPI with a provider-adapter interface (`STTProvider`, `TTSProvider`, `LLMProvider`) chosen by which env vars exist. Docker Compose runs web plus api, with optional `vosk` / `piper` services.
- **Offline fallback (optional profile):** Vosk small-hi (42 MB, Apache-2.0) and Piper `hi` voice (MIT). Neither is gated, so they can be downloaded in the Dockerfile without a token.

**Cost per 1,000 conversations:**

| Path | Arithmetic | Per 1,000 |
|---|---|---|
| Demo Mode | no API calls | ₹0 |
| Browser path + Gemini 2.5 Flash-Lite (paid) | LLM: 9,000 × $0.10/1M = $0.00090; 900 × $0.40/1M = $0.00036; total $0.00126 per conversation | **≈ $1.26** (STT and TTS free in browser; $0 on the free tier, with its data-use caveat) |
| **Sarvam path** (Saaras + Bulbul v4 Flash + sarvam-105b) | STT 2 × ₹0.49 = ₹0.98; TTS 1.5 × ₹2.00 = ₹3.00; LLM 9,000 × ₹10/1M = ₹0.09 plus 900 × ₹25/1M = ₹0.0225; total ₹4.0925 | **≈ ₹4,093** |
| Sarvam path with Bulbul v3 | TTS 1.5 × ₹3.00 = ₹4.50, total ₹5.5925 | ≈ ₹5,593 |
| ₹100 free credit covers | ₹100 / ₹4.0925 | ≈ 24 conversations, enough for demo recording |

TTS is about 73% of the Sarvam-path cost (₹3.00 / ₹4.09). Caching fixed prompts (greeting, consent line, confirmations) as pre-rendered audio cuts this sharply.

### ALTERNATIVE 1: Gemini Live, end-to-end speech-to-speech
`gemini-3.1-flash-live-preview` over WebSocket, with Pipecat's Gemini Multimodal Live service or a direct client.
- **Cost:** input 2 min × $0.005 = $0.010; output 1.5 min × $0.018 = $0.027; total $0.037 per conversation, so **≈ $37 per 1,000**. This assumes per-minute billing applies and ignores any context re-billing in long sessions, which was not verified.
- **Pros:** lowest latency architecture, one key, a free tier exists.
- **Cons:** preview model; Indic audio quality not documented by Google; free-tier data used for training; harder to show "our own code" (300+ lines is still fine).

### ALTERNATIVE 2: global best-of-breed APIs (Deepgram + ElevenLabs + small OpenAI/Groq LLM)
- **Cost:**
  - STT, Deepgram Nova-3 Multilingual: 2 × $0.0058 = $0.0116.
  - TTS, ElevenLabs Flash: 1.5 × $0.04 = $0.060. **Flash supports Hindi and Tamil only**; for other languages use v3 at $0.08, which gives $0.12.
  - LLM `gpt-6-luna`: 9,000 × $0.05/1M = $0.00045 plus 900 × $0.25/1M = $0.000225.
  - Total ≈ $0.0723, so **≈ $72 per 1,000** (≈ $132 with Eleven v3).
- Swapping STT to Groq `whisper-large-v3` gives (2/60) × $0.111 = $0.0037. That is cheaper, but vanilla Whisper's Indic WER is poor (§5).
- **Pros:** Deepgram gives $200 free credit, good streaming and code-switching lists incl. Hindi.
- **Cons:** three keys, foreign data processing, weaker regional coverage on cheap TTS.

### (Bonus) Fully self-hosted / offline
IndicConformer (MIT) or Vosk, plus Indic Parler-TTS (Apache-2.0) or Piper, plus Ollama (Gemma-2-9b or a Sarvam-30B quant).
- **Cost:** ₹0 marginal API cost. Compute cost is **not estimated**: no sourced CPU latency exists for IndicConformer or Parler-TTS.
- **Risks:** gated HF downloads need a token, image sizes run to many GB, CPU latency is unknown. Use it as a pitch point ("works without internet at a CSC kiosk") and demo only Vosk and Piper.

### Telephony add-on (roadmap only)
Plivo domestic at ₹0.38/min, for an assumed 4 min per call (2 user, 1.5 bot, 0.5 silence): 4 × ₹0.38 = ₹1.52 per conversation, so **≈ ₹1,520 per 1,000**, plus ₹200/month per number. This needs business KYC.

---

## 8. Provider risk table (for the "Dependencies and risks" slide)

| Dependency | What could go wrong (evidence) | Impact | Fallback / mitigation |
|---|---|---|---|
| **Sarvam** (STT, TTS, LLM) | Outages happen (≈3 h all-API disruption on 26 Mar 2026 [isdown]). Introductory LLM pricing ends "end of 2026". Models churn (Saarika and sarvam-30b deprecated). PAYG limit of 20 concurrent STT WebSockets | Live voice stops; cost rises | Adapter layer can swap to Google Chirp 3 / Deepgram / ElevenLabs; browser Web Speech; Demo Mode always works; pre-rendered TTS cache |
| **Bhashini** | Docs say "PoC only"; no published SLA or rate limits found | Can't rely on it in production | Use only as optional free STT/NMT for PoC; Sarvam or Google as primary |
| **Browser Web Speech** | Server-backed in Chrome (no offline); on-device is desktop-only; not supported in Edge or Opera (caniuse); no official Indic locale list; Android `getVoices()` lists uninstalled voices that fall back to English | Unpredictable on cheap Android | Feature-detect; check `voice.localService` and the voice's lang before use; fall back to server TTS or pre-recorded prompts |
| **Google Gemini** | Free tier uses content for training; preview models (Live, TTS) "may change"; Gemini 2.0 Flash shut down 1 Jun 2026 shows how fast models retire | Privacy issue for real data; breaking changes | Pin model IDs in config; paid tier for any real user data; Sarvam LLM as alternative |
| **OpenAI** | gpt-4o-transcribe and gpt-4o-mini-transcribe already deprecated; no free tier for gpt-transcribe | Code churn | Keep it behind the adapter; not in the default path |
| **Deepgram / ElevenLabs** | Deepgram prices marked "promo" (previous $0.0092/min); ElevenLabs Flash covers only Hindi and Tamil | Cost jump; language gaps | Config-driven provider per language |
| **Hugging Face gated models** (IndicConformer, Parler-TTS, IndicF5, Indic-Transcribe, pyannote) | Need an HF token and licence acceptance to download; Indic-Transcribe licence restricts hosting it as an API | Breaks "no keys" startup; legal risk | Don't download at build time without a token; use Vosk and Piper for the offline profile |
| **Telephony** (Twilio, Plivo, Exotel) | Twilio has no Indian numbers; Plivo and Exotel need business KYC (1–3+ days) | No IVR for the hackathon | Browser/PWA voice now; IVR via an NGO or partner's KYC later; Plivo at ₹0.38/min for the roadmap |
| **WhatsApp Cloud API** | 5-recipient test limit; service and utility messages now charged (from 1 Oct 2026); business verification for scale | Can't launch on WhatsApp quickly | Optional demo only; PWA is the primary channel |
| **Regulation** (DPDP / Aadhaar) | DPDP core obligations from 13 May 2027; penalties up to ₹250 crore; Aadhaar numbers only in an ADV | Legal exposure if storing IDs or voice | No Aadhaar storage; redaction; consent; TTL; synthetic demo data |
| **Krutrim** | Company pivoting away from models (May 2026) | Dead dependency | Don't use |

---

## 9. Things I could NOT verify

1. **Azure Speech prices:** the pricing pages showed "$-" placeholders. The Indian neural TTS voice list was not retrieved.
2. **Bhashini:** cost after PoC, rate limits, uptime/SLA, full language list.
3. **Chrome (desktop and Android) Web Speech:** an official list of supported Indian locales, and accuracy for hi-IN, ta-IN or bn-IN. Must be tested on a real cheap Android phone.
4. **Gemini free-tier RPM/RPD/TPM:** these are shown only inside AI Studio. Whether the free tier covers Live API sessions; Indic quality for Gemini audio input and TTS.
5. **CPU latency and RAM** for IndicConformer 600M, Indic Parler-TTS 0.9B and IndicF5 inside Docker; whether IndicConformer runs without GPU-only dependencies.
6. **Groq Llama prices** (listed as "Contact sales"). OpenAI's free tier for small text models; whether `gpt-6-luna` is good at Hindi.
7. **Exotel per-minute rates and plan prices;** whether an individual or student can pass Exotel or Plivo KYC. Knowlarity not researched.
8. **WhatsApp:** an official India rate card (only a secondary ₹0.115 utility figure); whether voice notes arrive via the webhook in test mode.
9. **Google Chirp exact per-minute price.** The Standard-group $0.016/min appears to apply but is not stated explicitly. Chirp 3 GA status per Indian locale.
10. **Licences:** `@ricky0123/vad-web`; individual Piper voice dataset licences; quality of the Piper `hi` voice; no Tamil Piper voice seen.
11. **LiveKit turn-detector Hindi support.**
12. **Independent code-mixed (Hinglish) WER** for any commercial API. All code-mix claims found are vendor claims.
13. **Sarvam Saaras v4 latency** under Indian mobile network conditions. The sub-150 ms first-token figure is a vendor claim with no stated test setup.
14. **Bulbul TTS output duration per 1,000 chars.** The cost model assumes 1,500 chars ≈ 1.5 min.
15. **The DPDP phase dates** come from a law-firm summary (Khaitan). The PIB note confirms only the 18-month span, not the per-phase dates.
