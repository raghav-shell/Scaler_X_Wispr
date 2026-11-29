# Scout index

One row per open-source-scout report (docs/09 §4.1).

| Topic | Report | Recommendation | Date |
|---|---|---|---|
| Hindi/Hinglish normalisation + transliteration | [hindi-normalisation-transliteration.md](hindi-normalisation-transliteration.md) | Own ~60-line normaliser + dual-script lexicon; no dependency (indic-transliteration output ≠ Hinglish; aksharamukha AGPL, Unidecode GPL) | 2026-11-29 |
| Number words → digits + redaction detection | [hindi-number-words-digit-detection.md](hindi-number-words-digit-detection.md) | Own implementation (0–100 table, both scripts) + separator-tolerant regex; no maintained Hindi library exists | 2026-11-29 |
| Fuzzy status matching | [fuzzy-status-matching.md](fuzzy-status-matching.md) | rapidfuzz==3.14.6 (MIT, cp311 amd64+arm64 wheels), token_set_ratio on normalised text, ≥85 match / 70–85 confirm | 2026-11-29 |
| Browser VAD | [browser-vad.md](browser-vad.md) | Own RMS energy VAD by default; @ricky0123/vad-web 0.0.31 (ISC verified, Silero MIT) only as opt-in, self-hosted (~17 MB wasm+model) | 2026-11-29 |
| Picture-tile icons | [picture-tile-icons.md](picture-tile-icons.md) | lucide-react 1.83.0 (ISC) + @tabler/icons-react 3.53.0 (MIT) for gaps (`old`, `woman`, `wheelchair`); no LPG cylinder anywhere | 2026-11-29 |
| OpenAPI types + React state | [openapi-types-and-react-state.md](openapi-types-and-react-state.md) | openapi-typescript 7.13.0 (dev, MIT) + hand-written fetch client; plain useReducer/context (zustand 5.1.0 if needed) | 2026-11-29 |
| Vite PWA | [vite-pwa.md](vite-pwa.md) | vite-plugin-pwa 2.0.0 (MIT), generateSW, audio CacheFirst, /api NetworkOnly | 2026-11-29 |
| Playwright e2e | [playwright-e2e.md](playwright-e2e.md) | @playwright/test 1.65.1 (Apache-2.0), Chromium, 360×800, fake-media flags, stubbed Web Speech | 2026-11-29 |
| WeasyPrint Devanagari + QR | [weasyprint-devanagari-qrcode.md](weasyprint-devanagari-qrcode.md) | weasyprint==70.0 (BSD) + apt libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0; qrcode==8.2 (BSD) SVG; container shaping unverified | 2026-11-29 |
| Offline Hindi STT/TTS | [offline-hindi-stt-tts.md](offline-hindi-stt-tts.md) | Vosk 0.3.45 + small-hi-0.22 (Apache, 42 MB) in offline profile; no Piper (Hindi voices CC-BY-NC-SA, engine GPL) | 2026-11-29 |
