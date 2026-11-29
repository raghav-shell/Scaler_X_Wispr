import { useState } from "react";
import { brand } from "../brand";
import { t, type Lang, type StringKey } from "../i18n";
import { StatusChip } from "../components/StatusChip";
import micIcon from "../assets/icons/mic.svg";
import userIcon from "../assets/icons/user.svg";
import flameIcon from "../assets/icons/flame.svg";
import wheatIcon from "../assets/icons/wheat.svg";

const TILES: { id: string; label: StringKey; icon: string }[] = [
  { id: "pension", label: "tile_pension", icon: userIcon },
  { id: "lpg", label: "tile_lpg", icon: flameIcon },
  { id: "pm_kisan", label: "tile_pm_kisan", icon: wheatIcon },
];

// PHASE-0 placeholder Home screen. interface-engineer owns frontend/src from Phase 1.
export function Home() {
  const [lang, setLang] = useState<Lang>("hi");
  const [note, setNote] = useState(false);
  const name = lang === "hi" ? brand.productNameHi : brand.productName;
  const tagline = lang === "hi" ? brand.taglineHi : brand.tagline;

  return (
    <main lang={lang} className="mx-auto flex min-h-dvh max-w-md flex-col gap-6 px-4 py-6">
      <header className="flex items-start justify-between gap-3">
        <div>
          <h1 className="text-4xl font-bold text-brand">{name}</h1>
          <p className="mt-1 text-xl">{tagline}</p>
        </div>
        <button
          type="button"
          onClick={() => setLang(lang === "hi" ? "en" : "hi")}
          className="min-h-12 min-w-12 rounded-xl border-2 border-brand px-3 text-xl font-bold text-brand"
        >
          {t(lang, "switch_lang")}
        </button>
      </header>

      <section className="flex flex-col items-center gap-3 py-4">
        <button
          type="button"
          aria-label={t(lang, "mic_label")}
          onClick={() => setNote(true)}
          className="flex h-32 w-32 items-center justify-center rounded-full bg-accent shadow-lg active:scale-95"
        >
          <img src={micIcon} alt="" className="h-16 w-16 invert" />
        </button>
        <p className="text-2xl font-bold">{t(lang, "mic_label")}</p>
        <p className="text-xl text-ink/70">{t(lang, "mic_hint")}</p>
        {note && <p className="text-xl text-accent">{t(lang, "coming_soon")}</p>}
      </section>

      <section>
        <h2 className="mb-3 text-xl font-bold">{t(lang, "tiles_heading")}</h2>
        <div className="grid grid-cols-3 gap-3">
          {TILES.map((tile) => (
            <button
              key={tile.id}
              type="button"
              onClick={() => setNote(true)}
              className="flex min-h-28 flex-col items-center justify-center gap-2 rounded-2xl border-2 border-brand/30 bg-white p-2 text-xl font-bold shadow-sm active:bg-brand/10"
            >
              <img src={tile.icon} alt="" className="h-10 w-10" />
              <span className="text-center leading-tight">{t(lang, tile.label)}</span>
            </button>
          ))}
        </div>
      </section>

      <footer className="mt-auto">
        <StatusChip lang={lang} />
      </footer>
    </main>
  );
}
