import { Building2, CircleAlert, FileText, MessageSquareText, Package, Phone, TriangleAlert } from "lucide-react";
import type { Decision, Explanation as ExplanationT } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { textPrompt } from "../conversation/localPrompts";
import { useTiles } from "../conversation/useTiles";
import { pick, useLang, useT } from "../i18n";
import { EnLine } from "../components/EnLine";
import { BigText } from "../components/BigText";
import { ExplanationCard } from "../components/ExplanationCard";
import { Icon } from "../components/icons";
import { MicButton } from "../components/MicButton";
import { MicHints } from "../components/MicHints";
import { PracticeButton } from "../components/PracticeButton";
import { ScreenShell } from "../components/ScreenShell";
import { TileGrid } from "../components/TileGrid";
import { WhyPanel } from "../components/WhyPanel";

/** Banners for unverified rules / low confidence / outages (docs/08 S6, CLAUDE.md §4). */
export function Honesty({ ex, decision }: { ex: ExplanationT; decision: Decision | null | undefined }) {
  const t = useT();
  const lang = useLang();
  const warnings = ex.warnings ?? [];
  const unverified = warnings.includes("unverified") || decision?.verified === false;
  const low = warnings.includes("low_confidence") || decision?.low_confidence;
  const outage = warnings.some((w) => w.startsWith("outage"));
  return (
    <>
      {unverified && (
        <p role="note" className="flex gap-2 rounded-2xl border-2 border-accent bg-accent/10 p-3 text-xl font-bold" data-testid="unverified">
          <TriangleAlert size={28} className="shrink-0" aria-hidden="true" /> {t("ex_unverified")}
        </p>
      )}
      {outage && (
        <p role="note" className="flex gap-2 rounded-2xl border-2 border-brand bg-brand/10 p-3 text-xl font-bold">
          <CircleAlert size={28} className="shrink-0" aria-hidden="true" /> {t("ex_outage")}
        </p>
      )}
      {low && (
        <div role="note" className="rounded-2xl border-2 border-accent bg-white p-3 text-xl">
          <p className="font-bold">{t("ex_low_conf")}</p>
          {(decision?.alternatives ?? []).length > 0 && (
            <ul className="mt-2 list-disc pl-6">
              {decision!.alternatives!.map((a) => (
                <li key={a.cause_id}>{pick(lang, a.check_hi, a.check_en, a.check_kn)}
                  <EnLine text={a.check_en} />
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </>
  );
}

export function SourceLine({ ex }: { ex: ExplanationT }) {
  const t = useT();
  return (
    <div className="text-xl text-ink/75">
      {(ex.sources ?? []).length > 0 && (
        <p className="break-words [overflow-wrap:anywhere]">
          {t("ex_source")}:{" "}
          {ex.sources!.map((s, i) => (
            <span key={s.id}>
              {i > 0 && "; "}
              {s.url ? (
                <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline">
                  {s.title}
                </a>
              ) : (
                s.title
              )}
            </span>
          ))}
        </p>
      )}
      <p>{t("ex_last_verified", { date: ex.last_verified })}</p>
    </div>
  );
}

/** S6 Explanation: what happened / where to go / what to say (+ Practice) / what to carry. */
export function Explanation() {
  const { conv, voice, demo } = useApp();
  const tiles = useTiles();
  const t = useT();
  const lang = useLang();
  const r = conv.response!;
  const ex = r.explanation;
  if (!ex) {
    return (
      <ScreenShell>
        <BigText prompt={r.prompt} />
        <TileGrid tiles={r.options} {...tiles} />
      </ScreenShell>
    );
  }
  const docs = ex.documents ?? [];
  return (
    <ScreenShell>
      <h1 className="text-[1.6rem] font-bold leading-snug text-brand">
        {pick(lang, ex.title_hi, ex.title_en, ex.title_kn)}
        <EnLine text={ex.title_en} />
      </h1>
      <Honesty ex={ex} decision={r.decision} />

      <ExplanationCard title={t("ex_what")} icon={<MessageSquareText size={26} />} onReplay={() => void voice.say(ex.explain)} tone="strong">
        <p>{pick(lang, ex.explain.text_hi, ex.explain.text_en, ex.explain.text_kn)}</p>
        <EnLine text={ex.explain.text_en} className="mt-1" />
      </ExplanationCard>

      <ExplanationCard
        title={t("ex_where")}
        icon={<Building2 size={26} />}
        onReplay={() => void voice.say(textPrompt("office", ex.office_hi, ex.office_en, null, ex.office_kn))}
      >
        <p className="font-bold">{pick(lang, ex.office_hi, ex.office_en, ex.office_kn)}</p>
        <EnLine text={ex.office_en} />
        {ex.no_bank_visit && <p className="mt-1 font-bold text-brand">{t("ex_no_bank")}</p>}
      </ExplanationCard>

      <ExplanationCard title={t("ex_say")} icon={<MessageSquareText size={26} />} onReplay={() => void voice.say(ex.ask)}>
        <p className="font-bold">“{pick(lang, ex.ask.text_hi, ex.ask.text_en, ex.ask.text_kn)}”</p>
        <PracticeButton ex={ex} />
      </ExplanationCard>

      <ExplanationCard title={t("ex_carry")} icon={<Package size={26} />}>
        {docs.length > 0 && (
          <ul className="grid grid-cols-2 gap-2">
            {docs.map((d) => (
              <li key={d.id}>
                <button
                  type="button"
                  onClick={tiles.onHear.bind(null, d)}
                  className="flex min-h-24 w-full flex-col items-center justify-center gap-1 rounded-xl border-2 border-brand/25 bg-paper p-2 text-center text-xl"
                >
                  <Icon name={d.icon} size={36} />
                  <span className="leading-tight [overflow-wrap:anywhere]">{pick(lang, d.label_hi, d.label_en, d.label_kn)}</span>
                  <EnLine text={d.label_en} className="leading-tight break-words" />
                </button>
              </li>
            ))}
          </ul>
        )}
        {ex.form_id && (
          <p className="mt-2 flex items-center gap-2 font-bold text-brand">
            <FileText size={24} aria-hidden="true" /> {t("ex_form_ready")}
          </p>
        )}
      </ExplanationCard>

      {(ex.helplines ?? []).length > 0 && (
        <ExplanationCard title={t("ex_helplines")} icon={<Phone size={26} />}>
          <ul className="flex flex-col gap-1">
            {ex.helplines!.map((h) => (
              <li key={h.id}>
                {pick(lang, h.label_hi, h.label_en, h.label_kn)} {!h.verified && <span className="text-ink/75">{t("ex_confirm_tag")}</span>}
              </li>
            ))}
          </ul>
        </ExplanationCard>
      )}

      <SourceLine ex={ex} />
      <WhyPanel decision={r.decision} defaultOpen={conv.helper || demo.finished} />

      <BigText prompt={r.prompt} className="mt-2" />
      <TileGrid tiles={r.options} {...tiles} />
      {r.allow_voice && <MicButton />}
      <MicHints />
    </ScreenShell>
  );
}
