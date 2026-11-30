import { useState } from "react";
import { ChevronDown, ChevronUp, CircleHelp } from "lucide-react";
import type { Decision, RuleHit } from "../api/client";
import { hasKey, useT, type StringKey } from "../i18n";

/**
 * "Yeh jawab kyun? / Why this answer?" (F28, docs/03 §4.7): the decision trace from
 * decision.hits, grouped into Facts used / Rules that matched / Ruled out. Not spoken.
 * Grouping is presentation only; the engine already decided.
 */
export function groupHits(decision: Decision) {
  const hits = decision.hits ?? [];
  const ruledOut = hits.filter((h) => h.kind === "contradicts" || h.cause_id !== decision.cause_id);
  const rules = hits.filter((h) => !ruledOut.includes(h));
  const seen = new Set<string>();
  const facts: { slot: string; value: string }[] = [];
  for (const h of hits) {
    if (!h.slot || h.value == null) continue;
    const k = `${h.slot}=${h.value}`;
    if (seen.has(k)) continue;
    seen.add(k);
    facts.push({ slot: h.slot, value: h.value });
  }
  return { facts, rules, ruledOut };
}

function HitList({ items }: { items: RuleHit[] }) {
  const tr = useT();
  return (
    <ul className="flex flex-col gap-2">
      {items.map((h, i) => (
        <li key={i} className="rounded-lg bg-paper p-2 break-words [overflow-wrap:anywhere]">
          <span className="font-bold">{hasKey(`hit_${h.kind}`) ? tr(`hit_${h.kind}` as StringKey) : h.kind}</span> · <code className="font-sans">{h.cause_id}</code>
          <br />
          <span lang="en">{h.detail_en}</span>
          {h.source_id && <span className="text-ink/75"> [{h.source_id}]</span>}
        </li>
      ))}
    </ul>
  );
}

export function WhyPanel({ decision, defaultOpen = false }: { decision: Decision | null | undefined; defaultOpen?: boolean }) {
  const t = useT();
  const [open, setOpen] = useState(defaultOpen);
  if (!decision) return null;
  const { facts, rules, ruledOut } = groupHits(decision);
  const h3 = "mb-2 mt-3 text-xl font-bold text-brand";
  return (
    <section className="rounded-2xl border-2 border-brand/25 bg-white" data-testid="why-panel">
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
        className="flex min-h-14 w-full items-center justify-between gap-2 px-4 text-xl font-bold text-brand"
      >
        <span className="flex items-center gap-2">
          <CircleHelp size={26} aria-hidden="true" /> {t("why_link")}
        </span>
        {open ? <ChevronUp size={26} aria-hidden="true" /> : <ChevronDown size={26} aria-hidden="true" />}
      </button>
      {open && (
        <div className="px-4 pb-4 text-xl">
          <p>
            {t("why_cause")}: <code className="font-sans font-bold break-all">{decision.cause_id}</code>
          </p>
          <p>{t("why_confidence", { pct: Math.round(decision.confidence * 100) })}</p>
          <h3 className={h3}>{t("why_facts")}</h3>
          {facts.length ? (
            <ul className="flex flex-col gap-1">
              {facts.map((f) => (
                <li key={`${f.slot}=${f.value}`} className="break-words [overflow-wrap:anywhere]">
                  <code className="font-sans">{f.slot}</code> = <b>{f.value}</b>
                </li>
              ))}
            </ul>
          ) : (
            <p>{t("why_empty")}</p>
          )}
          <h3 className={h3}>{t("why_rules")}</h3>
          {rules.length ? <HitList items={rules} /> : <p>{t("why_empty")}</p>}
          <h3 className={h3}>{t("why_ruled_out")}</h3>
          {ruledOut.length ? <HitList items={ruledOut} /> : <p>{t("why_empty")}</p>}
          {(decision.alternatives ?? []).length > 0 && (
            <>
              <h3 className={h3}>{t("why_alternatives")}</h3>
              <ul className="flex flex-col gap-1">
                {decision.alternatives!.map((a) => (
                  <li key={a.cause_id} className="break-words [overflow-wrap:anywhere]">
                    <code className="font-sans">{a.cause_id}</code> · {Math.round(a.confidence * 100)}%
                  </li>
                ))}
              </ul>
            </>
          )}
          {(decision.questions_asked ?? []).length > 0 && (
            <>
              <h3 className={h3}>{t("why_questions")}</h3>
              <p className="break-words">{decision.questions_asked!.join(", ")}</p>
            </>
          )}
        </div>
      )}
    </section>
  );
}
