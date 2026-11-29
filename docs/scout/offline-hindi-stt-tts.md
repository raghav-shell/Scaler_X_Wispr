# Scout: offline Hindi STT/TTS for the optional `offline` compose profile (P2, brief)

Date: 2026-11-29 · Scout: open-source-scout · Status: decided (low priority)

## Need and constraints
Optional profile only; the default `docker compose up` must not depend on it. No gated models, no keys, permissive licences, CPU only.

## Candidates

| Name | Link | Licence | Last release | Size | Hindi fit | Risks |
|---|---|---|---|---|---|---|
| **Vosk + vosk-model-small-hi-0.22** | https://alphacephei.com/vosk/models · PyPI `vosk` | Engine Apache-2.0 (PyPI classifier); model Apache-2.0 (models page) | vosk 0.3.45 (2022-12); model 0.22 | model 42 MB; wheels x86_64 + aarch64 | WER ~21–25% on IITM/MUCS (models page) | Engine unmaintained since 2022 but stable; accuracy well below Sarvam/Chrome. Big model is 1.5 GB (skip). |
| Piper TTS (engine) | https://github.com/OHF-Voice/piper1-gpl · PyPI `piper-tts` | **GPL-3.0** (PyPI + GitHub) | 1.8.0, 2026-09 | onnxruntime dep | Hindi voices exist | Engine licence needs main-session approval. |
| Piper Hindi voices `hi_IN` pratham / priyamvada | huggingface.co/rhasspy/piper-voices | Training data **CC-BY-NC-SA-4.0** (model cards) | — | ~60 MB each (unverified) | Female voice (priyamvada) | **Non-commercial → reject.** |
| Piper `hi_IN` rohan | same | Dataset under IIT Madras IndicTTS licence PDF (custom; not read) | — | — | Male voice (persona is female) | Custom licence + wrong persona → reject. |

## Recommendation
- **STT offline: Vosk small-hi 0.22** in a separate `vosk` service under `profiles: ["offline"]`. `pip install vosk==0.3.45` in that service only. Feed 16 kHz mono PCM (ffmpeg converts the browser's webm/opus).
- **TTS offline: no new engine.** Use the pre-rendered clips (`public/audio/`) plus browser `speechSynthesis`, which the plan already has. Piper is blocked by NC voice licences (and GPL engine).

```python
from vosk import Model, KaldiRecognizer
model = Model("/models/vosk-model-small-hi-0.22")
rec = KaldiRecognizer(model, 16000)
rec.AcceptWaveform(pcm_bytes); text = json.loads(rec.FinalResult())["text"]
```
How to test: one synthetic/own-recorded Hindi WAV → non-empty transcript; profile off → main app unaffected.

## Rejected
- Piper Hindi voices: CC-BY-NC-SA data (pratham, priyamvada), custom licence (rohan).
- vosk-model-hi-0.22 (1.5 GB): too large.

## Request for fetcher
Only if the team builds the offline profile: `vosk-model-small-hi-0.22.zip` from https://alphacephei.com/vosk/models → download at **image build time of the optional service** (or a `scripts/fetch_assets.sh` step), never in the default image; record Apache-2.0 in assets/MANIFEST.md.
