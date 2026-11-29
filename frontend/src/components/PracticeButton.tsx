import { useState } from "react";
import { Languages, ListOrdered, Repeat, Volume2 } from "lucide-react";
import type { Explanation } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { textPrompt } from "../conversation/localPrompts";
import { pick, useLang, useT } from "../i18n";

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** Split the counter sentence at punctuation so it can be rehearsed phrase by phrase. */
function phrases(text: string): string[] {
  return text
    .split(/(?<=[,।.?!;:])\s+/)
    .map((s) => s.trim())
    .filter(Boolean);
}

/**
 * F25 "Practice what to say": the slow pre-rendered clip (practice_audio_url) when there is
 * one; phrase-by-phrase rehearsal with pauses; and the English line for the clerk.
 * No recording, no scoring.
 */
export function PracticeButton({ ex }: { ex: Explanation }) {
  const { voice } = useApp();
  const t = useT();
  const lang = useLang();
  const [active, setActive] = useState<number | null>(null);
  const sentence = pick(lang, ex.ask.text_hi, ex.ask.text_en, ex.ask.text_kn);
  const parts = phrases(sentence);

  const playSlow = () => {
    const url = ex.practice_audio_url;
    void voice.say(url ? textPrompt("practice", ex.ask.text_hi, ex.ask.text_en, url, ex.ask.text_kn) : ex.ask);
  };

  const playPhrases = async () => {
    for (let i = 0; i < parts.length; i++) {
      setActive(i);
      await voice.say(textPrompt("practice_phrase", parts[i], parts[i], null, parts[i]));
      await sleep(1500); // time to repeat it aloud
    }
    setActive(null);
  };

  const sub = "flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-brand px-3 text-xl font-bold text-brand";
  return (
    <div className="mt-3 flex flex-col gap-2">
      <button
        type="button"
        data-testid="practice"
        data-action="practice"
        onClick={playSlow}
        className="flex min-h-16 items-center justify-center gap-3 rounded-2xl bg-accent px-4 text-[1.4rem] font-bold text-white shadow"
      >
        <Volume2 size={32} aria-hidden="true" /> {t("ex_practice")}
      </button>
      {parts.length > 1 && (
        <ol className="flex flex-col gap-1">
          {parts.map((p, i) => (
            <li key={i} className={`rounded-lg px-2 py-1 ${active === i ? "bg-accent/15 font-bold" : ""}`}>
              {p}
            </li>
          ))}
        </ol>
      )}
      <div className="grid grid-cols-2 gap-2">
        {parts.length > 1 ? (
          <button type="button" onClick={() => void playPhrases()} className={sub}>
            <ListOrdered size={24} aria-hidden="true" /> {t("ex_phrases")}
          </button>
        ) : (
          <button type="button" onClick={playSlow} className={sub}>
            <Repeat size={24} aria-hidden="true" /> {t("ex_replay")}
          </button>
        )}
        <button
          type="button"
          onClick={() => void voice.say(textPrompt("clerk", ex.ask_en, ex.ask_en), "en")}
          className={sub}
        >
          <Languages size={24} aria-hidden="true" /> {t("ex_clerk")}
        </button>
      </div>
      <p lang="en" className="rounded-lg bg-paper px-2 py-1 text-xl text-ink/80">
        {ex.ask_en}
      </p>
    </div>
  );
}
