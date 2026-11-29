# Scout: browser voice-activity detection (end-of-speech)

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
Detect when the user stops speaking so we can stop recording (MediaRecorder → Sarvam STT path) without a "stop" tap. Must work on mobile Chrome on low-end Android, self-hosted (no CDN at runtime, no keys), small bundle. With browser Web Speech (`hi-IN`, zero-key path), Chrome already ends the utterance itself (`onspeechend`/`onend` with `continuous=false`), so VAD is only needed for the recorder path.

## Candidates

| Name | Link | Licence | Last release | Size/platform | Fit | Risks |
|---|---|---|---|---|---|---|
| @ricky0123/vad-web (+ @ricky0123/vad-react) | https://github.com/ricky0123/vad · npm | **ISC verified**: npm `license: ISC` and repo `LICENSE` is ISC; the bundled Silero model is MIT (stated in the same LICENSE file). GitHub's licence detector shows "Other" only because the file holds two licences. | vad-web 0.0.31, 2026-09-12 (repo pushed 2026-09-12, ~2.1k stars) | Model `silero_vad_v5.onnx` 2.3 MB (legacy 1.8 MB) + worklet 2.5 KB + **onnxruntime-web wasm ≈ 14.8 MB** (`ort-wasm-simd-threaded.wasm`, v1.31.1) | Language-agnostic neural VAD, robust in noise | Heavy first load on 2G/3G (~17 MB); README shows jsDelivr CDN script tags, but the npm code defaults `baseAssetPath`/`onnxWASMBasePath` to `"./"` (same origin), so self-hosting works if we copy the files. Mobile Chrome performance on low-end phones: unverified. Pre-1.0 API. |
| **Own energy VAD (Web Audio AnalyserNode RMS + hangover)** | — | ours | — | ~40 lines, 0 assets | Good enough for quiet-ish rooms; tune threshold from first 300 ms noise floor | Worse in loud markets/crowds; needs a max-duration cap and a tap-to-stop button anyway. |
| hark | https://github.com/otalk/hark | MIT | old (≈2019, unverified exact date) | tiny | Same RMS approach | Unmaintained; trivial to write ourselves. |
| WebRTC VAD ports (wasm) | various | mixed | — | — | — | No well-maintained browser package found; unverified. |

## Recommendation
**Default: our own energy-based VAD (no dependency).** RMS from an `AnalyserNode` every ~50 ms; noise floor = median of the first 300 ms; speech = RMS > floor × 2.5 (min absolute); end-of-speech after 1.2 s below threshold once speech has started; hard cap 20 s; always show a big stop button (tap-only path). Constants in a config file, not hardcoded in components.

**Optional upgrade (P2, only if noisy-room tests fail):** `@ricky0123/vad-web@0.0.31` with `onnxruntime-web` pinned, assets self-hosted:
- Install: `npm i @ricky0123/vad-web@0.0.31 onnxruntime-web@1.31.1` (frontend owner does it).
- Copy at build (e.g. `vite-plugin-static-copy`): `node_modules/@ricky0123/vad-web/dist/{vad.worklet.bundle.min.js,silero_vad_v5.onnx}` and `node_modules/onnxruntime-web/dist/{ort-wasm-simd-threaded.wasm,ort-wasm-simd-threaded.mjs}` into `public/vad/`.
- `MicVAD.new({ baseAssetPath: "/vad/", onnxWASMBasePath: "/vad/", model: "v5", onSpeechEnd })`.
- Lazy-load only when the recorder path is used; never block first paint; exclude from PWA precache or cache on first use.

Own-VAD sketch:
```ts
const an = ctx.createAnalyser(); an.fftSize = 1024; src.connect(an);
const buf = new Float32Array(an.fftSize); let floor = 0, started = false, quietMs = 0;
const tick = () => { an.getFloatTimeDomainData(buf);
  const rms = Math.sqrt(buf.reduce((s, x) => s + x * x, 0) / buf.length);
  if (elapsed < 300) floor = Math.max(floor, rms);
  else if (rms > Math.max(floor * 2.5, MIN_RMS)) { started = true; quietMs = 0; }
  else if (started && (quietMs += 50) >= 1200) return onEnd();
  if (elapsed > 20000) return onEnd(); setTimeout(tick, 50); };
```
How to test: Playwright with `--use-fake-device-for-media-stream --use-file-for-fake-audio-capture=<wav>` using a synthetic WAV (tone/speech + 2 s silence) and assert recording stops within ~1.5 s of silence; unit-test the state logic with recorded RMS arrays.

## Rejected
- hark: unmaintained; same algorithm as our 40 lines.
- vad-web as default: ~17 MB of wasm+model is too heavy for the first-run experience of rural users; keep as opt-in.
- Any CDN loading (the README's jsDelivr tags): breaks offline/self-host rule.

## Request for fetcher
None now. If the vad-web upgrade is taken, assets come from npm packages at build time (no separate download).
