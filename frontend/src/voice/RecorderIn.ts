// MediaRecorder → POST /api/stt (Sarvam Saaras v4) with our own energy VAD for end-of-speech
// (docs/03 §2, §12; DECISIONS #39). Used only when /api/providers says stt=sarvam.
import { getAudioContext } from "./audio";
import { VOICE } from "./config";
import { EnergyVad, NoiseDetector, rmsOf } from "./vad";
import type { Heard, VoiceLang } from "./types";
import { isPermissionError, MicDeniedError, type ListenHooks, type VoiceIn } from "./VoiceIn";

const MIME_PREFS = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/mp4", "audio/aac"];

export function pickMime(isSupported: (m: string) => boolean): string | null {
  for (const m of MIME_PREFS) {
    try {
      if (isSupported(m)) return m;
    } catch {
      /* ignore */
    }
  }
  return null;
}

function delay(ms: number): Promise<void> {
  return new Promise((r) => setTimeout(r, ms));
}

export function extFor(mime: string): string {
  if (mime.includes("webm")) return "webm";
  if (mime.includes("ogg")) return "ogg";
  if (mime.includes("mp4") || mime.includes("aac")) return "m4a";
  return "bin";
}

/** Heard, null (nothing said) or "failed" (upload/provider error → caller may switch input mode). */
export async function postStt(blob: Blob, mime: string, lang: VoiceLang): Promise<Heard | null | "failed"> {
  if (!blob.size) return null; // Sarvam rejects empty blobs
  const fd = new FormData();
  fd.append("file", blob, `speech.${extFor(mime)}`);
  fd.append("lang", lang);
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), VOICE.sttFetchMs);
  try {
    const res = await fetch("/api/stt", { method: "POST", body: fd, signal: ac.signal });
    if (!res.ok) return "failed"; // silent fallback (docs/03 §12)
    const j = (await res.json()) as { text?: string; confidence?: number | null };
    const text = (j.text ?? "").trim();
    return text ? { text, confidence: j.confidence ?? null, source: "sarvam" } : null;
  } catch {
    return "failed";
  } finally {
    clearTimeout(timer);
  }
}

export class RecorderIn implements VoiceIn {
  readonly kind = "recorder" as const;
  private finish: (() => void) | null = null;
  /** Per-call token: stop()/cancel()/a newer listen() invalidate older calls, even mid-await. */
  private call = 0;
  private cancelledCall = -1;
  private stoppedCall = -1;
  /** Last upload failed (network / provider), as opposed to "nobody spoke". */
  lastUploadFailed = false;

  async listen(lang: VoiceLang, hooks: ListenHooks): Promise<Heard | null> {
    this.cancel();
    const my = ++this.call;
    this.lastUploadFailed = false;
    let stream: MediaStream;
    try {
      const gum = navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
      });
      const got = await Promise.race([gum, delay(VOICE.getUserMediaMs).then(() => null)]);
      if (!got) {
        void gum.then((s) => s.getTracks().forEach((t) => t.stop())).catch(() => undefined); // late stream: release
        return null;
      }
      stream = got;
    } catch (e) {
      if (isPermissionError(e) || (e as { name?: string })?.name === "NotFoundError") throw new MicDeniedError();
      return null;
    }
    // stop()/cancel() pressed while the permission prompt was open: release the mic, record nothing.
    if (my !== this.call || this.cancelledCall === my || this.stoppedCall === my) {
      stream.getTracks().forEach((t) => t.stop());
      return null;
    }
    const mime = pickMime((m) => MediaRecorder.isTypeSupported(m));
    let recorder: MediaRecorder;
    try {
      recorder = mime ? new MediaRecorder(stream, { mimeType: mime }) : new MediaRecorder(stream);
    } catch {
      stream.getTracks().forEach((t) => t.stop());
      return null;
    }
    const usedMime = recorder.mimeType || mime || "audio/webm";
    const chunks: Blob[] = [];
    recorder.ondataavailable = (e) => {
      if (e.data && e.data.size) chunks.push(e.data);
    };

    const ctx = getAudioContext();
    let analyser: AnalyserNode | null = null;
    let source: MediaStreamAudioSourceNode | null = null;
    if (ctx) {
      try {
        source = ctx.createMediaStreamSource(stream);
        analyser = ctx.createAnalyser();
        analyser.fftSize = 1024;
        source.connect(analyser);
      } catch {
        analyser = null;
      }
    }

    const vad = new EnergyVad();
    const noise = new NoiseDetector();
    let spoke = false;

    const outcome = await new Promise<"speech" | "none">((resolve) => {
      const t0 = performance.now();
      const buf = new Float32Array(1024);
      let tick: ReturnType<typeof setInterval> | null = null;
      let done = false;
      const end = (r: "speech" | "none") => {
        if (done) return;
        done = true;
        if (tick) clearInterval(tick);
        this.finish = null;
        resolve(r);
      };
      this.finish = () => end(spoke ? "speech" : "none");
      recorder.start(250);
      tick = setInterval(() => {
        const t = performance.now() - t0;
        if (!analyser) {
          // No Web Audio: no VAD. Stop at the cap; the visible stop button is the main end signal.
          if (t >= VOICE.maxUtteranceMs) end("speech");
          return;
        }
        analyser.getFloatTimeDomainData(buf);
        const rms = rmsOf(buf);
        hooks.onLevel(Math.min(1, rms * 4));
        if (noise.feed(rms, t)) hooks.onNoise();
        const ev = vad.feed(rms, t);
        if (ev === "speech_start") {
          spoke = true;
          hooks.onSpeechStart();
        } else if (ev === "speech_end" || ev === "max_length") end("speech");
        else if (ev === "no_speech") end("none");
      }, VOICE.vadTickMs);
    });

    const blob = await new Promise<Blob>((resolve) => {
      recorder.onstop = () => resolve(new Blob(chunks, { type: usedMime }));
      try {
        if (recorder.state !== "inactive") recorder.stop();
        else resolve(new Blob(chunks, { type: usedMime }));
      } catch {
        resolve(new Blob(chunks, { type: usedMime }));
      }
    });
    stream.getTracks().forEach((t) => t.stop());
    try {
      source?.disconnect();
    } catch {
      /* ignore */
    }
    hooks.onLevel(0);

    if (outcome === "none" || my !== this.call || this.cancelledCall === my) return null;
    hooks.onSpeechEnd();
    if (blob.size > 2 * 1024 * 1024) return null; // server limit (docs/03 §12)
    const r = await postStt(blob, usedMime, lang);
    if (my !== this.call || this.cancelledCall === my) return null;
    this.lastUploadFailed = r === "failed";
    return r === "failed" ? null : r;
  }

  /** End the utterance now and submit what was heard. */
  stop(): void {
    this.stoppedCall = this.finish ? -1 : this.call; // before recording started → nothing to submit
    const f = this.finish;
    if (f) f();
  }

  /** Abort without uploading. */
  cancel(): void {
    this.cancelledCall = this.call;
    const f = this.finish;
    if (f) f();
  }
}
