import { useEffect, useState } from "react";
import { getProviders, getStats, type Providers as ProvidersT, type Stats } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";
import { BackBar } from "../components/BackBar";

function Row({ k, v }: { k: string; v: string }) {
  return (
    <div className="flex flex-wrap justify-between gap-x-3 border-b border-ink/10 py-2 text-xl">
      <dt className="min-w-0 [overflow-wrap:anywhere]">{k}</dt>
      <dd className="min-w-0 font-bold break-all">{v}</dd>
    </div>
  );
}

function Dist({ title, d }: { title: string; d: Record<string, number> | undefined }) {
  const entries = Object.entries(d ?? {});
  if (!entries.length) return null;
  return (
    <>
      <h3 className="mt-3 text-xl font-bold text-brand">{title}</h3>
      <dl>
        {entries.map(([k, v]) => (
          <Row key={k} k={k} v={String(Math.round(v * 100) / 100)} />
        ))}
      </dl>
    </>
  );
}

/** Providers + anonymous stats (docs/08 §8.4, F29): what is running, no keys needed. */
export function Providers() {
  const { hub } = useApp();
  const t = useT();
  const [p, setP] = useState<ProvidersT | null>(null);
  const [pFailed, setPFailed] = useState(false);
  const [s, setS] = useState<Stats | null>(null);
  const [sFailed, setSFailed] = useState(false);

  useEffect(() => {
    getProviders().then(setP, () => setPFailed(true));
    getStats().then(setS, () => setSFailed(true));
  }, []);

  const caps = hub.current.capabilities;
  const none = t("none");
  const pct = (x: number) => `${Math.round(x * 100)}%`;
  const sr = s?.scenario_results ?? {};
  return (
    <div data-screen="providers" className="mx-auto flex min-h-dvh w-full max-w-md flex-col">
      <BackBar title={t("prov_title")} />
      <main className="flex flex-col gap-4 px-4 py-4">
        <section className="rounded-2xl bg-white p-4 shadow-sm">
          {pFailed && <p className="text-xl">{t("prov_failed")}</p>}
          <dl>
            {p && (
              <>
                <Row k={t("prov_stt")} v={p.stt} />
                <Row k={t("prov_tts")} v={p.tts} />
                <Row k={t("prov_llm")} v={p.llm} />
                <Row k={t("prov_ocr")} v={p.ocr} />
                <Row k={t("prov_degraded")} v={(p.degraded ?? []).join(", ") || none} />
              </>
            )}
            <Row k={t("prov_input")} v={caps.inputMode} />
            <Row k={t("prov_hindi_voice")} v={caps.hindiVoice ? t("yes_word") : t("no_word")} />
          </dl>
          {p && (p.notes ?? []).length > 0 && (
            <>
              <h3 className="mt-3 text-xl font-bold text-brand">{t("prov_notes")}</h3>
              <ul className="list-disc pl-6 text-xl">
                {p.notes!.map((n) => (
                  <li key={n} className="break-words">{n}</li>
                ))}
              </ul>
            </>
          )}
        </section>

        <section className="rounded-2xl bg-white p-4 shadow-sm" data-testid="stats">
          <h2 className="text-[1.4rem] font-bold text-brand">{t("stats_title")}</h2>
          {sFailed && <p className="text-xl">{t("stats_unavailable")}</p>}
          {s && (
            <>
              <dl>
                <Row k={t("stats_started")} v={String(s.sessions_started)} />
                <Row k={t("stats_completed")} v={String(s.sessions_completed)} />
                <Row k={t("stats_completion")} v={pct(s.completion_rate)} />
                <Row
                  k={t("stats_median_time")}
                  v={s.median_seconds_to_slip == null ? none : t("stats_seconds", { s: Math.round(s.median_seconds_to_slip) })}
                />
                <Row k={t("stats_median_turns")} v={s.median_turns == null ? none : String(s.median_turns)} />
              </dl>
              <Dist title={t("stats_input")} d={s.input_mode_share} />
              <Dist title={t("stats_causes")} d={s.cause_distribution} />
              <Dist title={t("stats_outcomes")} d={s.outcomes} />
              {Object.keys(s.by_tester_tag ?? {}).length > 0 && (
                <>
                  <h3 className="mt-3 text-xl font-bold text-brand">{t("stats_by_tester")}</h3>
                  <dl>
                    {Object.entries(s.by_tester_tag!).map(([tag, b]) => (
                      <Row key={tag} k={tag} v={`${b.sessions_completed}/${b.sessions_started} · ${pct(b.completion_rate)}`} />
                    ))}
                  </dl>
                </>
              )}
              {Object.keys(sr).length > 0 && (
                <>
                  <h3 className="mt-3 text-xl font-bold text-brand">{t("stats_scenarios")}</h3>
                  <dl data-testid="scenario-results">
                    {sr.passed != null && sr.total != null && (
                      <Row k={t("stats_scenario_passed")} v={`${sr.passed}/${sr.total}`} />
                    )}
                    {typeof sr.cause_accuracy === "number" && <Row k={t("stats_cause_acc")} v={pct(sr.cause_accuracy)} />}
                    {typeof sr.golden_accuracy === "number" && <Row k={t("stats_golden_acc")} v={pct(sr.golden_accuracy)} />}
                    {sr.run_at != null && <Row k={t("stats_run_at")} v={String(sr.run_at)} />}
                  </dl>
                </>
              )}
            </>
          )}
        </section>
      </main>
    </div>
  );
}
