import { Check, Clapperboard, FolderOpen, Gauge, HeartHandshake, X } from "lucide-react";
import { brandName, brandTagline } from "../brand";
import { useApp } from "../conversation/AppContext";
import { pick, second, useLang, useT } from "../i18n";
import { LangChoice } from "../components/LangChoice";
import { BigText } from "../components/BigText";
import { Icon } from "../components/icons";
import { StatusChip } from "../components/StatusChip";
import { NetworkBanner } from "../components/NetworkBanner";

/**
 * S1 Consent (docs/08). Nothing is spoken before the "Haan" tap; that tap is also the
 * audio unlock (voice.unlock() runs synchronously in the handler, before any await).
 * Also the home: helper-mode link, the judges' 60-second demo, saved slips, providers.
 */
export function Consent() {
  const { conv, hub, tapTile, setView, chooseLang } = useApp();
  const t = useT();
  const lang = useLang();
  const r = conv.response;
  const name = brandName(lang);
  const tagline = brandTagline(lang);

  const choose = (id: string) => {
    void hub.unlock(); // user gesture → audio unlock (docs/03 §6 Autoplay)
    tapTile(id);
  };

  const link =
    "flex min-h-14 w-full min-w-0 items-center gap-3 rounded-xl px-3 text-left text-xl font-bold text-brand active:bg-brand/10";

  return (
    <div data-screen={r ? r.screen : "home"} className="mx-auto flex min-h-dvh w-full max-w-md flex-col gap-5 px-4 py-5">
      <header className="min-w-0">
        <h1 className="text-[2rem] font-bold leading-tight text-brand">{name}</h1>
        <p className="mt-1 text-xl">{tagline}</p>
      </header>

      <LangChoice onChoose={chooseLang} disabled={conv.pending} />
      {lang === "kn" && <p className="-mt-2 text-xl text-ink/80">{t("kn_unverified")}</p>}

      <NetworkBanner />

      {conv.helper && (
        <p className="flex items-center gap-2 rounded-xl bg-brand text-white px-3 py-2 text-xl font-bold">
          <HeartHandshake size={24} aria-hidden="true" /> {t("helper_on")}
        </p>
      )}

      {conv.booting && !r ? (
        <p className="text-xl">{t("app_loading")}</p>
      ) : r ? (
        <>
          <BigText prompt={r.prompt} />
          <div className="flex flex-col gap-3">
            {(r.options ?? []).map((tile) => {
              const yes = tile.icon === "check"; // styling only; ids are never used for logic
              return (
                <button
                  key={tile.id}
                  type="button"
                  data-tile={tile.id}
                  data-tile-id={tile.id}
                  data-action={yes ? "start" : undefined}
                  disabled={conv.pending}
                  onClick={() => choose(tile.id)}
                  className={`flex min-h-20 items-center justify-center gap-3 rounded-2xl px-4 text-[1.5rem] font-bold shadow ${
                    yes ? "bg-brand text-white" : "border-2 border-brand bg-white text-brand"
                  }`}
                >
                  <Icon name={tile.icon} size={36} />
                  <span className="flex min-w-0 flex-col">
                    <span>{pick(lang, tile.label_hi, tile.label_en, tile.label_kn)}</span>
                    {second(lang, tile.label_en) && (
                      <span lang="en" className="text-xl font-normal">
                        {tile.label_en}
                      </span>
                    )}
                  </span>
                </button>
              );
            })}
          </div>
        </>
      ) : (
        <>
          <p className="text-[1.6rem] font-bold leading-snug">{t("consent_text_fallback")}</p>
          <p className="text-xl">{t("boot_failed")}</p>
          <button
            type="button"
            data-action="retry"
            onClick={() => {
              void hub.unlock();
              void conv.start();
            }}
            className="flex min-h-20 items-center justify-center gap-3 rounded-2xl bg-brand px-4 text-[1.5rem] font-bold text-white"
          >
            <Check size={36} aria-hidden="true" /> {t("retry")}
          </button>
        </>
      )}

      <nav className="mt-2 flex flex-col gap-1 border-t-2 border-brand/15 pt-3">
        <button type="button" data-action="helper" className={link} onClick={() => void conv.start({ helper: !conv.helper })}>
          {conv.helper ? <X size={26} aria-hidden="true" /> : <HeartHandshake size={26} aria-hidden="true" />}
          <span className="min-w-0">{conv.helper ? t("helper_off_link") : t("helper_link")}</span>
        </button>
        <button type="button" data-action="saved" className={link} onClick={() => setView("saved")}>
          <FolderOpen size={26} aria-hidden="true" />
          <span className="min-w-0">{t("saved_link")}</span>
        </button>
        <button type="button" className={link} onClick={() => setView("demo")} data-testid="demo-link">
          <Clapperboard size={26} aria-hidden="true" />
          <span className="min-w-0">{t("demo_button")}</span>
        </button>
        <button type="button" data-action="providers" className={link} onClick={() => setView("providers")}>
          <Gauge size={26} aria-hidden="true" />
          <span className="min-w-0">{t("providers_link")}</span>
        </button>
      </nav>

      <footer className="mt-auto">
        <StatusChip />
      </footer>
    </div>
  );
}
