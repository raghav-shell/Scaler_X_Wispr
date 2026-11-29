// Tunable voice constants (docs/03 §11–§12, docs/08 S2 + §6, docs/scout/browser-vad.md).
// Kept in one place so they can be tuned after user testing without touching logic.
export const VOICE = {
  /** End the utterance after this much silence once speech has started (docs/08 S2). */
  silenceEndMs: 2500,
  /** No speech at all within this window → listen() resolves null (docs/08 §6). */
  noSpeechMs: 8000,
  /** getUserMedia can hang (permission prompt left open, broken audio service): give up → null. */
  getUserMediaMs: 15000,
  /** Hard cap per utterance; Sarvam REST takes ≤30 s, keep headroom. */
  maxUtteranceMs: 25000,
  /** Gap between stitched clips (docs/03 §11). */
  clipGapMs: 80,
  /** Client-side budget for POST /api/tts (server has its own 4 s timeout). */
  ttsFetchMs: 5000,
  /** Client-side budget for POST /api/stt (server has its own 6 s timeout). */
  sttFetchMs: 11000, // server worst case: ffmpeg 3 s + Sarvam 6 s + upload
  /** Budget for fetching + decoding all clips of one prompt before falling back. */
  clipFetchMs: 4000,
  /** GET /api/providers budget at S0. */
  providersFetchMs: 2500,
  /** Hindi voice test utterance must start within this time (Android lists uninstalled voices). */
  voiceCheckMs: 1500,
  /** Energy VAD (own RMS VAD, DECISIONS #39). */
  vadTickMs: 50,
  vadFloorMs: 300,
  vadFloorFactor: 2.5,
  vadMinRms: 0.012,
  /** Cap on the learned noise floor, so speech already under way at t=0 (barge-in) still counts. */
  vadFloorMax: 0.02,
  /** Noise hint: level above this for most of a 3 s window (docs/08 §6). */
  noiseRms: 0.08,
  noiseWindowMs: 3000,
  noiseFraction: 0.9,
  /** Barge-in on/off (off = the person taps stop to interrupt). */
  bargeIn: true,
  /**
   * Input order. false (default, docs/08 S0 + docs/03 §6): webspeech → recorder → tiles-only.
   * true: Sarvam recorder first whenever the server has the key (docs/03 §2 table). Main session decides.
   */
  preferSarvamStt: false,
  /** Consecutive /api/stt failures before the recorder path is dropped for this page. */
  sttFailuresToDemote: 2,
  /** Barge-in: sustained speech-level energy during playback. */
  bargeInRms: 0.06,
  bargeInSustainMs: 250,
  /** Text-only output: give the person time to read before auto-listen. */
  textOnlyMsPerChar: 55,
  textOnlyMaxMs: 6000,
  /** speechSynthesis watchdog (Chrome sometimes never fires onend). */
  synthMsPerChar: 140,
  synthExtraMs: 3000,
  /** Back to idle if nobody plays/listens after a result. */
  processingIdleMs: 15000,
  /** Decoded clip cache size. */
  clipCacheMax: 60,
} as const;
