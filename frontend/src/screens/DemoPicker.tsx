import { useEffect, useState } from "react";
import { Clapperboard, Play } from "lucide-react";
import { getDemoScripts, type DemoScriptInfo } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { pick, useLang, useT } from "../i18n";
import { BackBar } from "../components/BackBar";

// The judges' picker shows four golden flows (docs/08 §8, DECISIONS #71); G1-KN is added
// only when the UI is in Kannada. Other scripts stay available to e2e and replay tooling.
const PICKER = ["G1", "G2", "G3", "G5"];
export function pickerScripts(all: DemoScriptInfo[], lang: string): DemoScriptInfo[] {
  const ids = lang === "kn" ? ["G1-KN", ...PICKER] : PICKER;
  return ids.map((id) => all.find((s) => s.id === id)).filter((s): s is DemoScriptInfo => !!s);
}

/** Judges' demo picker (docs/08 §8): scripted turns through the real /api/turn and UI. */
export function DemoPicker() {
  const { startDemo } = useApp();
  const t = useT();
  const lang = useLang();
  const [scripts, setScripts] = useState<DemoScriptInfo[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [mishear, setMishear] = useState(false);

  useEffect(() => {
    const ctrl = new AbortController();
    getDemoScripts(ctrl.signal)
      .then(setScripts)
      .catch((e: unknown) => {
        if (!(e instanceof DOMException && e.name === "AbortError")) setFailed(true);
      });
    return () => ctrl.abort();
  }, []);

  const shown = scripts ? pickerScripts(scripts, lang) : null;
  const anyMisheard = (shown ?? []).some((s) => (s.turns_misheard ?? []).length > 0);

  return (
    <div data-screen="demo_picker" className="mx-auto flex min-h-dvh w-full max-w-md flex-col">
      <BackBar title={t("demo_title")} />
      <main className="flex flex-col gap-4 px-4 py-4">
        <p className="text-xl">{t("demo_intro")}</p>
        <label className="flex min-h-14 items-center gap-3 rounded-2xl bg-white px-3 text-xl font-bold shadow-sm">
          <input
            type="checkbox"
            className="h-12 w-12 shrink-0 accent-[var(--color-brand)]"
            checked={mishear}
            onChange={(e) => setMishear(e.target.checked)}
          />
          {t("demo_mishear")}
        </label>
        {mishear && !anyMisheard && <p className="text-xl text-ink/75">{t("demo_mishear_off")}</p>}
        {failed && <p className="text-xl font-bold">{t("demo_load_failed")}</p>}
        {!scripts && !failed && <p className="text-xl">{t("app_loading")}</p>}
        <ul className="flex flex-col gap-3">
          {(shown ?? []).map((s) => (
            <li key={s.id}>
              <button
                type="button"
                data-demo={s.id}
                data-demo-id={s.id}
                disabled={!s.turns?.length}
                onClick={() => startDemo(s, mishear)}
                className="flex w-full min-w-0 flex-col gap-1 rounded-2xl border-2 border-brand/40 bg-white p-4 text-left shadow-sm disabled:opacity-60"
              >
                <span className="flex items-center gap-2 text-xl font-bold text-brand">
                  <Clapperboard size={26} aria-hidden="true" /> {s.id} · {pick(lang, s.title_hi, s.title_en, s.title_kn)}
                </span>
                <span lang="en" className="text-xl">{s.description_en}</span>
                <span className="text-xl text-ink/75 break-all">{t("demo_expected", { cause: s.expected_cause_id })}</span>
                {s.turns?.length ? (
                  <span className="mt-1 flex min-h-12 items-center gap-2 self-start rounded-xl bg-accent px-4 text-xl font-bold text-white">
                    <Play size={22} aria-hidden="true" /> {mishear && s.turns_misheard?.length ? t("demo_mishear") : "▶"}
                  </span>
                ) : (
                  <span className="text-xl">{t("demo_no_turns")}</span>
                )}
              </button>
            </li>
          ))}
        </ul>
      </main>
    </div>
  );
}
