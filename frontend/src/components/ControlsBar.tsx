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
    "flex min-h-16 min-w-0 flex-1 flex-col items-center justify-center gap-0.5 rounded-xl px-1 text-base font-bold leading-tight disabled:opacity-40";

  return (
    <nav
      aria-label={t("controls_label")}
      className="sticky bottom-0 z-20 border-t-2 border-brand/20 bg-paper/95 px-2 pt-2 pb-[max(0.5rem,env(safe-area-inset-bottom))] backdrop-blur"
    >
      {confirmRestart && (
        <div className="mb-2 rounded-2xl border-2 border-accent bg-white p-3" role="alertdialog">
          <p className="mb-2 text-xl font-bold">{t("restart_confirm")}</p>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              data-action="restart_confirm_yes"
              className="min-h-14 rounded-xl bg-accent text-xl font-bold text-white"
              onClick={() => {
                setConfirmRestart(false);
                control("restart");
              }}
            >
              {t("yes")}
            </button>
            <button
              type="button"
              className="min-h-14 rounded-xl border-2 border-brand text-xl font-bold text-brand"
              onClick={() => setConfirmRestart(false)}
            >
              {t("no")}
            </button>
          </div>
        </div>
      )}
      {langOpen && (
        <div className="mb-2 rounded-2xl border-2 border-brand bg-white p-2" data-testid="lang-panel">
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
      <div className="flex gap-1">
        <button
          type="button"
          data-control="repeat"
          className={`${btn} text-brand`}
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
          className={`${btn} text-brand`}
          disabled={!allowed.has("back") || busy}
          onClick={() => control("back")}
        >
          <ArrowLeft size={26} aria-hidden="true" />
          <span>{t("ctl_back")}</span>
        </button>
        <button
          type="button"
          data-control="restart"
          className={`${btn} text-brand`}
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
          className={`${btn} text-brand`}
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
