# Sarvam API reference (summary)

Fetched by the fetcher agent, **accessed 2026-11-29** from https://docs.sarvam.ai (the `.md` page variants listed in https://docs.sarvam.ai/llms.txt). Raw copies are in `.cache/reference/2026-11-29-sarvam-docs/` (not committed; `SHA256SUMS` included). The summary is in our own words. Check again before any live demo, because Sarvam changes things often.

## Things that differ from what our docs assume

1. **"Bulbul v4" is really `bulbul:v4-flash`.** It is not the API default. If `model` is left out, the API uses `bulbul:v3`, so always send `model` explicitly. Speaker IDs belong to one model only: v4-flash uses persona IDs such as `aparna_hi_customer`, v3 uses short names such as `ritu`. Sending a speaker from the wrong model returns 400.
2. **TTS returns JSON, not audio bytes.** The response is `{request_id, audios: [base64...]}`, WAV by default. Our `/api/tts` (docs/03 says `audio/mpeg`) has to set `output_audio_codec: "mp3"` and base64-decode the result.
3. **STT gives no transcript confidence.** The only score is `language_probability`, and it appears only when `language_code` is `unknown` or omitted. Our "read back below 0.8" rule therefore cannot use a Sarvam score. It needs our own heuristic, e.g. extractor/lexicon match quality.
4. **`sarvam-105b` reasons by default.** Reasoning tokens count against `max_tokens` (default 2048 on `/v1`), so a small `max_tokens` can come back with empty `content`. For slot extraction, send `reasoning_effort: null`, or use `sarvam-105b-conversations`, which never reasons.

## Auth (all endpoints)
- Header `api-subscription-key: <SARVAM_API_KEY>`. `Authorization: Bearer <key>` is also accepted.
- Source: https://docs.sarvam.ai/api-reference/authentication

## (a) Speech-to-text: Saaras v4, REST
- `POST https://api.sarvam.ai/speech-to-text`, `multipart/form-data`.
- Fields:
  - `file` (required)
  - `model` = `saaras:v4` (the default)
  - `mode` = `transcribe` (default), `translate` (to English), `verbatim`, `translit` (Roman script) or `codemix` (English words in Latin script, Hindi in Devanagari; the docs recommend it for Hinglish)
  - `language_code`: `hi-IN`, `en-IN`, … or `unknown` to auto-detect
  - `keyterms`: optional, v4 only. A JSON array of up to 50 bias terms, each ≤64 chars. Useful for scheme words such as "PM-KISAN", "DBT", "NPCI".
  - `timestamp_granularity` = `word` or `segment` (optional). `with_timestamps` is being deprecated.
- Audio:
  - Formats: WAV, MP3, AAC, AIFF, OGG/Opus, FLAC, MP4/M4A, AMR, WMA, WebM, auto-detected. Raw PCM needs `input_audio_codec` and must be 16 kHz.
  - Multi-channel audio is merged to mono.
  - 16 kHz works best. 8, 22.05 and 44.1 kHz are also accepted on REST.
  - The browser's WebM/Opus should be accepted directly, so ffmpeg conversion is optional. The FAQ warns that an empty WebM blob is rejected.
- **Max 30 s per REST request.** Longer audio returns 400 and needs the Batch API (up to 2 h per file).
- Response:
  - `request_id`, `transcript`
  - `language_code`: the dominant language, or null
  - optional `language_probability` (0–1)
  - optional `words` / `segments` lists of `{text, start, end}`
- Errors: 400, 403, 429 (rate limit), 402 (`insufficient_quota_error`: out of credits, retrying won't help), 500, 503.
- Sources:
  - https://docs.sarvam.ai/api-reference/speech-to-text/transcribe
  - https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/rest-api
  - https://docs.sarvam.ai/api/speech-to-text/faq
  - https://docs.sarvam.ai/api/api-guides-tutorials/models/saaras

## (b) Text-to-speech: Bulbul v4 Flash, REST
- `POST https://api.sarvam.ai/text-to-speech`, JSON body.
- Body:
  - `text` (required): 1–2,500 chars, code-mixed text OK
  - `language_code` (required): `hi-IN`, `en-IN`, …
  - `model`: `bulbul:v4-flash` or `bulbul:v3`
  - `speaker`
  - **`pace`**: 0.5–2.0, default 1.0. Use about 0.8 for our "slow" practice clip.
  - `pitch`: −0.5 to 0.5
  - `loudness`: 0.1–2.5
  - `temperature`: 0.01–1.0, default 0.6
  - `speech_sample_rate`: 8000/16000/22050/24000/32000/44100/48000, default **22050**
  - `output_audio_codec`: `wav` (default), `mp3`, `aac`, `flac`, `opus`, `linear16`, `mulaw` or `alaw`. Opus does not work at 22050 Hz.
  - `enable_preprocessing`: normalises numbers and English words
  - `dict_id`: pronunciation dictionary
- No SSML.
- **Female Hindi speakers:**
  - v4-flash: the docs' ranked female picks for Hindi are `aparna_hi_customer` (rank 1 for customer care and receptionist use) and `aarti_hi_customer`. Also `simran_hi_recovery` for reminders. For mixed Hindi/English text, the docs suggest `_enhi_` personas such as `simran_enhi_customer` and `ishita_enhi_customer`. The v4 catalogue lists no gender column, so pick by these recommendations or by listening.
  - v3 female voices: ritu, priya, neha, pooja, simran, kavya, ishita, shreya, roopa, tanya, shruti, suhani, kavitha, rupali.
  - Suggested default: `aparna_hi_customer` on v4-flash, with v3 `ritu` or `ishita` as fallback.
- Response: `{request_id, audios: [base64 string]}`.
- Sources:
  - https://docs.sarvam.ai/api-reference/text-to-speech/convert
  - https://docs.sarvam.ai/api/api-guides-tutorials/models/bulbul
  - https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/voices
  - https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/best-practices

## (c) Chat: sarvam-105b with structured output
- Endpoint: `POST https://api.sarvam.ai/v1/chat/completions`, OpenAI-compatible. `sarvam-105b` also works on `/v2/chat/completions`.
- Models:
  - `sarvam-105b`: 128K context. Reasoning is on by default (`low`); turn it off with `reasoning_effort: null`. Default temperature is 1.0 with reasoning on and 0.6 with it off.
  - `sarvam-105b-conversations`: 32K context, reasoning always off, only on `/v1`.
  - Both now run on the "1711" weights, per the changelog dated 2026-11-22. Nothing changes in the API.
- **Structured output:**
  - `response_format: {"type":"json_schema","json_schema":{"name":..., "schema":{...}, "strict":true}}` constrains the reply to the schema.
  - `{"type":"json_object"}` only guarantees valid JSON.
  - The JSON arrives as a string in `choices[0].message.content`. The docs advise validating it anyway, which for us means a Pydantic model.
  - Tool calling with a forced `tool_choice` is an alternative.
- Limits:
  - `max_tokens` defaults to 2048 on `/v1`. The plan caps are Starter 4096, Pro 16384, Business 128000.
  - `n` = 1 only. `temperature` 0–2, `top_p` 0–1.
- Response:
  - `choices[].message.content`
  - `reasoning_content` when reasoning is on
  - `finish_reason`
  - `usage`: prompt, completion and total tokens
- Sources:
  - https://docs.sarvam.ai/api/token-factory/chat-completions
  - https://docs.sarvam.ai/api/token-factory/models/sarvam-105b
  - https://docs.sarvam.ai/api-reference/chat/chat-completions-v1

## (d) Pricing and rate limits
Prices are in ₹ and exclude GST. Rate limits are per account, shared by all keys, on a token-bucket basis.

**Credits:** ₹100 free on signup, for verified users. Credits never expire. When they run out, calls fail with 402.

**Prices (pay-as-you-go):**

| Service | Price |
|---|---|
| STT | ₹0.49/min, billed per second, rounded up, minimum 1 s |
| TTS, Bulbul v4 Flash | ₹2.00 per 1K chars |
| TTS, Bulbul v3 | ₹3.00 per 1K chars |
| `sarvam-105b` / `-conversations` | ₹10 input, ₹0.25 cached input, ₹25 output per 1M tokens. Reasoning tokens bill as output. Introductory price through end of 2026 |

**Rate limits (pay-as-you-go / Pro / Growth):**

| API | Limits |
|---|---|
| STT REST | 60 / 100 / 4,000 req/min |
| STT WebSocket | 20 concurrent |
| TTS REST | 60 / 200 / 1,000 req/min |
| sarvam-105b | 60 / 200 / 300 req/min |

On 429, back off. A `Retry-After` header is documented for some APIs.

Source: https://docs.sarvam.ai/api/getting-started/pricing (includes the `#rate-limits` section).

## Data use
The pages fetched say nothing about whether Sarvam keeps audio or trains on it. Check this before sending real user audio (CLAUDE.md §4).

## Kannada (kn-IN), for F19 (looked up 2026-11-30)
**STT, Saaras v4:** Kannada is supported, with `language_code` `kn-IN`. The Saaras model page lists it among the 23 supported languages. It also claims support for dialects and code-mixed audio. The STT API reference lists `saaras:v4` (the default) and `saaras:v3` (legacy). Both accept `kn-IN`. `mode` (`transcribe`, `codemix`, etc.) works the same as for Hindi. The page has no Kannada-specific caveat.
- https://docs.sarvam.ai/api/api-guides-tutorials/models/saaras.md
- https://docs.sarvam.ai/api-reference-docs/speech-to-text/transcribe

**TTS, Bulbul v4-flash:** `kn-IN` is supported. The v4-flash catalogue has exactly 4 Kannada personas:

| Speaker ID | Name | Style | Likely gender (from the name, not stated in docs) |
|---|---|---|---|
| `chaitra_kn_conversation` | Chaitra | conversation | female |
| `chaitra_kn_narration` | Chaitra | narration | female |
| `suchitra_kn_narration` | Suchitra | narration | female |
| `chetan_kn_conversation` | Chetan | conversation | male |

- **Gender is not documented.** The v4 catalogue has no gender column and no ranked Kannada picks. The female labels above come from the names only, so confirm by listening, e.g. on indus.sarvam.ai or with one test call.
- **Suggested female default:** `chaitra_kn_conversation`, the only conversation-style persona with a female name. Fallbacks:
  - `suchitra_kn_narration` on v4-flash
  - `ishita` on `bulbul:v3`. The v3 voices page uses ishita as the female sample voice for Kannada. Remember that v3 speakers are invalid on v4-flash and vice versa.
- Sources:
  - https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/voices.md (section "Kannada (kn-IN) (4 voices)")
  - https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert
