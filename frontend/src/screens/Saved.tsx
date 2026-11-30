import { useEffect, useRef, useState } from "react";
import { CalendarClock, Check, Clock, Trash2, X } from "lucide-react";
import { postOutcome } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { localPrompt, textPrompt } from "../conversation/localPrompts";
import { locale, pick, useLang, useT } from "../i18n";
import { EnLine } from "../components/EnLine";
import { BackBar } from "../components/BackBar";
import { Icon } from "../components/icons";
import { deleteSlip, listSlips, storageAvailable, updateOutcome, type SavedSlip } from "../storage/savedSlips";

type Outcome = "resolved" | "not_resolved" | "not_visited";

/** S9 Returning: saved slips (IndexedDB) and "Kya kaam hua?" → POST /api/outcome. */
export function Saved() {
  const { voice, hub } = useApp();
  const t = useT();
  const lang = useLang();
  const [slips, setSlips] = useState<SavedSlip[] | null>(null);
  const [open, setOpen] = useState<SavedSlip | null>(null);
  const [answer, setAnswer] = useState<Outcome | null>(null);

  useEffect(() => {
    void listSlips().then(setSlips);
  }, []);

  // Each readout gets a token; leaving or opening another slip cancels the rest of the list
  // (voice.say resolves on stop, so without this the loop read on after "Back").
  const readRun = useRef(0);
  useEffect(() => () => void ++readRun.current, []);

  const openSlip = (s: SavedSlip) => {
    readRun.current++;
    void hub.unlock();
    setOpen(s);
    setAnswer(null);
    void voice.say(localPrompt("did_it_work"));
  };

  const answerWith = async (o: Outcome) => {
    if (!open) return;
    setAnswer(o);
    await updateOutcome(open.id, o);
    if (open.ref) postOutcome({ ref: open.ref, cause_id: open.causeId, outcome: o }).catch(() => undefined);
    const ex = open.explanation;
    const my = ++readRun.current;
    if (o === "resolved") void voice.say(localPrompt("did_it_work_yes"));
    else if (o === "not_resolved") void voice.say(localPrompt("outcome_no"));
    else {
      // Replay office + sentence (docs/08 S9 "Abhi gaye nahi").
      await voice.say(textPrompt("office", ex.office_hi, ex.office_en, null, ex.office_kn));
      if (my !== readRun.current) return;
      await voice.say(ex.ask);
      for (const d of ex.documents ?? []) {
        if (my !== readRun.current) return;
        await voice.say(textPrompt("document", d.label_hi, d.label_en, null, d.label_kn));
      }
    }
  };

  const big = "flex min-h-20 min-w-0 flex-col items-center justify-center gap-1 rounded-2xl border-2 px-1 text-xl font-bold";
  return (
    <div data-screen="saved" className="mx-auto flex min-h-dvh w-full max-w-md flex-col">
      <BackBar title={t("saved_title")} />
      <main className="flex flex-col gap-4 px-4 py-4">
        {!storageAvailable() && <p className="text-xl">{t("saved_storage_off")}</p>}
        {slips && slips.length === 0 && <p className="text-xl">{t("saved_empty")}</p>}

        {open ? (
          <section className="flex flex-col gap-4">
            <h2 className="text-[1.5rem] font-bold text-brand">{pick(lang, open.titleHi, open.titleEn, open.titleKn)}
              <EnLine text={open.titleEn} />
            </h2>
            <p className="text-xl">
              {new Date(open.savedAt).toLocaleDateString(locale(lang))} {open.ref ? `· ${open.ref}` : ""}
            </p>
            <p className="text-[1.6rem] font-bold">{t("saved_did_it_work")}</p>
            <div className="grid grid-cols-3 gap-2">
              <button type="button" data-action="outcome_yes" className={`${big} border-brand bg-brand text-white`} onClick={() => void answerWith("resolved")}>
                <Check size={30} aria-hidden="true" /> {t("outcome_yes")}
              </button>
              <button type="button" data-action="outcome_no" className={`${big} border-brand bg-white text-brand`} onClick={() => void answerWith("not_resolved")}>
                <X size={30} aria-hidden="true" /> {t("outcome_no")}
              </button>
              <button type="button" data-action="outcome_not_visited" className={`${big} border-brand bg-white text-brand`} onClick={() => void answerWith("not_visited")}>
                <Clock size={30} aria-hidden="true" /> {t("outcome_not_visited")}
              </button>
            </div>
            {answer === "resolved" && <p className="text-[1.6rem] font-bold text-brand">{t("outcome_thanks")}</p>}
            {answer === "not_resolved" && (
              <>
                {open.escalationText ? (
                  <div>
                    <p className="mb-2 text-xl font-bold">{t("outcome_escalate")}</p>
                    <pre className="whitespace-pre-wrap break-words rounded-xl bg-white p-3 font-sans text-xl">{open.escalationText}</pre>
                  </div>
                ) : (
                  <p className="text-xl">{t("outcome_no_letter")}</p>
                )}
                {(open.alternatives ?? []).length > 0 && (
                  <div className="rounded-2xl border-2 border-brand/25 bg-white p-4 text-xl">
                    <p className="font-bold">{t("outcome_next_checks")}</p>
                    <ul className="mt-2 list-disc pl-6">
                      {(open.alternatives ?? []).map((a) => (
                        <li key={a.cause_id}>
                          {pick(lang, a.check_hi, a.check_en, a.check_kn)}
                          <EnLine text={a.check_en} />
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}
            {answer === "not_visited" && (
              <div className="rounded-2xl border-2 border-brand/25 bg-white p-4 text-xl">
                <p className="font-bold">{t("outcome_recap")}</p>
                <p className="mt-2">
                  <b>{t("ex_where")}:</b> {pick(lang, open.explanation.office_hi, open.explanation.office_en, open.explanation.office_kn)}
                </p>
                <EnLine text={open.explanation.office_en} />
                <p className="mt-2">
                  <b>{t("ex_say")}:</b> “{pick(lang, open.explanation.ask.text_hi, open.explanation.ask.text_en, open.explanation.ask.text_kn)}”
                </p>
                <ul className="mt-2 grid grid-cols-2 gap-2">
                  {(open.explanation.documents ?? []).map((d) => (
                    <li key={d.id} className="flex flex-col items-center gap-1 rounded-xl bg-paper p-2 text-center">
                      <Icon name={d.icon} size={32} />
                      <span className="[overflow-wrap:anywhere]">{pick(lang, d.label_hi, d.label_en, d.label_kn)}</span>
                      <EnLine text={d.label_en} className="[overflow-wrap:anywhere]" />
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {open.slipHtml && (
              <iframe title={t("slip_title")} srcDoc={open.slipHtml} sandbox="" className="h-96 w-full shrink-0 rounded-2xl border-2 border-brand/25 bg-white" />
            )}
            <button
              type="button"
              onClick={() => setOpen(null)}
              className="min-h-14 rounded-xl border-2 border-brand text-xl font-bold text-brand"
            >
              {t("back_home")}
            </button>
          </section>
        ) : (
          <ul className="flex flex-col gap-3">
            {(slips ?? []).map((s) => (
              <li key={s.id} className="flex items-stretch gap-2">
                <button
                  type="button"
                  onClick={() => openSlip(s)}
                  className="flex min-h-20 min-w-0 flex-1 items-center gap-3 rounded-2xl border-2 border-brand/30 bg-white p-3 text-left"
                >
                  <CalendarClock size={32} className="shrink-0 text-brand" aria-hidden="true" />
                  <span className="min-w-0">
                    <span className="block text-xl font-bold [overflow-wrap:anywhere]">{pick(lang, s.titleHi, s.titleEn, s.titleKn)}</span>
                    <span className="block text-xl text-ink/75">
                      {new Date(s.savedAt).toLocaleDateString(locale(lang))}
                      {s.outcome ? ` · ${t(s.outcome === "resolved" ? "outcome_yes" : s.outcome === "not_resolved" ? "outcome_no" : "outcome_not_visited")}` : ""}
                    </span>
                  </span>
                </button>
                <button
                  type="button"
                  aria-label={t("delete")}
                  onClick={() => void deleteSlip(s.id).then(() => listSlips().then(setSlips))}
                  className="flex w-14 shrink-0 items-center justify-center rounded-2xl border-2 border-brand/30 bg-white text-brand"
                >
                  <Trash2 size={26} aria-hidden="true" />
                </button>
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  );
}
