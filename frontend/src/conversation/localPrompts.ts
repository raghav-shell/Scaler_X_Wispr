// Lines the client itself speaks (mic pre-explanation, network lost, "slip saved"...).
// The text comes from i18n (hi/en/kn); a pre-rendered clip is attached only if
// /audio/manifest.json lists /audio/prompts/<key>.mp3, else the voice layer uses TTS.
import { t, type StringKey } from "../i18n";
import type { Prompt } from "../api/client";

let clips: Set<string> | null = null;
// Speech language of the session (set by VoiceHub): Kannada sessions use prompts/kn/<key>.mp3.
let speechLang: string = "hi";
export function setLocalPromptLang(lang: string): void {
  speechLang = lang;
}

function collectStrings(x: unknown, out: Set<string>): void {
  if (typeof x === "string") out.add(x.replace(/^\/?(audio\/)?/, ""));
  else if (Array.isArray(x)) x.forEach((v) => collectStrings(v, out));
  else if (x && typeof x === "object")
    Object.entries(x).forEach(([k, v]) => {
      if (k.endsWith(".mp3")) out.add(k.replace(/^\/?(audio\/)?/, ""));
      collectStrings(v, out);
    });
}

export async function loadAudioManifest(): Promise<void> {
  if (clips) return;
  clips = new Set();
  try {
    const res = await fetch("/audio/manifest.json");
    if (res.ok) collectStrings(await res.json(), clips);
  } catch {
    /* no manifest: TTS fallback for local lines */
  }
}

/** A Prompt for a client-side line. `say_<key>` must exist in both i18n files. */
export function localPrompt(key: string): Prompt {
  const sk = `say_${key}` as StringKey;
  // Hindi clips live at prompts/<key>.mp3, Kannada at prompts/kn/<key>.mp3 (DECISIONS #70).
  // English or a missing clip → no clip, so the voice layer uses TTS in the right language.
  const clip = speechLang === "kn" ? `prompts/kn/${key}.mp3` : speechLang === "hi" ? `prompts/${key}.mp3` : null;
  return {
    key,
    text_hi: t("hi", sk),
    text_en: t("en", sk),
    text_kn: t("kn", sk),
    audio_sequence: clip && clips?.has(clip) ? [`/audio/${clip}`] : [],
    speak: true,
  };
}

/** A Prompt built from server text that has no clip of its own (office line, document label). */
export function textPrompt(
  key: string,
  text_hi: string,
  text_en: string,
  audioUrl?: string | null,
  text_kn?: string | null,
): Prompt {
  return { key, text_hi, text_en, text_kn: text_kn ?? null, audio_sequence: audioUrl ? [audioUrl] : [], speak: true };
}
