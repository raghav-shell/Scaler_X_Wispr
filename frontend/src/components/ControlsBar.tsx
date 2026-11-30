import { useState } from "react";
import { ArrowLeft, Languages, Repeat, RotateCcw } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { useT } from "../i18n";
import { localPrompt } from "../conversation/localPrompts";
import { LangChoice } from "./LangChoice";

/**
 * Global controls on every screen after consent (docs/08 §1.5, F31): repeat · back ·
 * start over · language. Each is enabled only if the server lists it in `controls`.
 * Repeat asks the server (which returns the same response, spoken again); offline it
 * replays locally.
 */
export function ControlsBar() {
  const { conv, voice, control, chooseLang } = useApp();
  const t = useT();
  const [confirmRestart, setConfirmRestart] = useState(false);
  const [langOpen, setLangOpen] = useState(false);
  const r = conv.response;
  if (!r || r.screen === "consent") return null;
  const allowed = new Set(r.controls ?? []);
  const busy = conv.pending;

  const btn =
    "flex min-h-16 min-w-0 flex-1 flex-col items-center justify-center gap-1 rounded-2xl px-1 text-base font-bold leading-tight transition hover:bg-white active:scale-95 disabled:opacity-35 disabled:hover:bg-transparent";

  return (
    <nav
      aria-label={t("controls_label")}
      className="z-20 shrink-0 px-3 pt-2 pb-[max(0.75rem,env(safe-area-inset-bottom))]"
    >
      {confirmRestart && (
        <div className="hs-card hs-rise mb-2 rounded-[24px] p-4" role="alertdialog">
          <p className="mb-2 text-xl font-bold">{t("restart_confirm")}</p>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              data-action="restart_confirm_yes"
              className="min-h-14 rounded-2xl bg-ink text-xl font-bold text-paper"
              onClick={() => {
                setConfirmRestart(false);
                control("restart");
              }}
            >
              {t("yes")}
            </button>
            <button
              type="button"
              className="min-h-14 rounded-2xl border border-ink/15 bg-paper text-xl font-bold text-ink"
              onClick={() => setConfirmRestart(false)}
            >
              {t("no")}
            </button>
          </div>
        </div>
      )}
      {langOpen && (
        <div className="hs-card hs-rise mb-2 rounded-[24px] p-3" data-testid="lang-panel">
          <p className="mb-2 text-xl font-bold">{t("lang_label")}</p>
          <LangChoice
            disabled={busy}
            onChoose={(l) => {
              setLangOpen(false);
              chooseLang(l);
            }}
          />
        </div>
      )}
      <div className="hs-glass flex gap-1 rounded-[22px] p-1.5 ring-1 ring-ink/8 shadow-[0_18px_40px_-20px_rgba(31,36,48,.45)]">
        <button
          type="button"
          data-control="repeat"
          className={`${btn} text-ink`}
          disabled={!allowed.has("repeat") && !r.prompt}
          onClick={() => {
            // The server's repeat response is spoken by the voice driver; offline → local replay.
            if (allowed.has("repeat") && !busy && !conv.offline) {
              voice.stop();
              void conv.sendControl("repeat").then((resp) => {
                if (!resp) voice.replay();
              });
            } else voice.replay();
          }}
        >
          <Repeat size={26} aria-hidden="true" />
          <span>{t("ctl_repeat")}</span>
        </button>
        <button
          type="button"
          data-control="back"
          className={`${btn} text-ink`}
          disabled={!allowed.has("back") || busy}
          onClick={() => control("back")}
        >
          <ArrowLeft size={26} aria-hidden="true" />
          <span>{t("ctl_back")}</span>
        </button>
        <button
          type="button"
          data-control="restart"
          className={`${btn} text-ink`}
          disabled={!allowed.has("restart") || busy}
          onClick={() => {
            setLangOpen(false);
            setConfirmRestart(true);
            void voice.say(localPrompt("restart_confirm"));
          }}
        >
          <RotateCcw size={26} aria-hidden="true" />
          <span>{t("ctl_restart")}</span>
        </button>
        <button
          type="button"
          data-control="switch_lang"
          className={`${btn} text-ink`}
          aria-expanded={langOpen}
          onClick={() => {
            setConfirmRestart(false);
            setLangOpen((o) => !o);
          }}
        >
          <Languages size={26} aria-hidden="true" />
          <span>{t("ctl_lang")}</span>
        </button>
      </div>
    </nav>
  );
}
