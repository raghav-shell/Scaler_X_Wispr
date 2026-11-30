import { useEffect, useRef, useState } from "react";
import { ArrowRight, ArrowUp, Check, Clapperboard, Flame, FolderOpen, Gauge, HeartHandshake, Landmark, ReceiptText, Wheat, X } from "lucide-react";
import { brandName, brandTagline } from "../brand";
import { useApp } from "../conversation/AppContext";
import { pick, second, useLang, useT } from "../i18n";
import { LangChoice } from "../components/LangChoice";
import { BigText } from "../components/BigText";
import { BrandMark } from "../components/BrandMark";
import { Icon } from "../components/icons";
import { StatusChip } from "../components/StatusChip";
import { NetworkBanner } from "../components/NetworkBanner";
import { PixelHeadline } from "../components/landing/PixelHeadline";
import { CauseWheel } from "../components/landing/CauseWheel";
import { DuskSteps } from "../components/landing/DuskSteps";
import { Manifesto } from "../components/landing/Manifesto";

/**
 * S1 Consent (docs/08), shown as the landing page. The consent card sits in the first screen:
 * nothing is spoken before the "Haan" tap, and that tap is also the audio unlock
 * (voice.unlock() runs synchronously in the handler, before any await). Below it the page
 * tells the story (cards → dusk → night) for judges and helpers; the person never has to scroll.
 */
export function Consent() {
  const { conv, hub, tapTile, setView, chooseLang } = useApp();
  const t = useT();
  const lang = useLang();
  const r = conv.response;
  const name = brandName(lang);
  const tagline = brandTagline(lang);
  const root = useRef<HTMLDivElement>(null);
  const card = useRef<HTMLDivElement>(null);
  const [navDark, setNavDark] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  // Nav turns light-on-dark over the night sections.
  useEffect(() => {
    const onScroll = () => {
      setScrolled(window.scrollY > 8);
      const dark = Array.from(root.current?.querySelectorAll<HTMLElement>("[data-dark]") ?? []).some((el) => {
        const b = el.getBoundingClientRect();
        return b.top <= 40 && b.bottom > 40;
      });
      setNavDark(dark);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.scrollTo(0, 0); // the next screen starts at the top
    };
  }, []);

  const choose = (id: string) => {
    void hub.unlock(); // user gesture → audio unlock (docs/03 §6 Autoplay)
    tapTile(id);
  };
  const toStart = () => card.current?.scrollIntoView({ behavior: "smooth", block: "center" });

  const chip =
    "flex min-h-12 min-w-0 items-center gap-2 rounded-full border border-ink/12 bg-white/70 px-4 text-lg font-bold text-ink backdrop-blur transition hover:bg-white active:scale-[.98]";
  return (
    <div
      ref={root}
      data-screen={r ? r.screen : "home"}
      className="relative w-full"
      style={{
        ["--hfs" as string]: "clamp(46px, min(9.4vw, 13vh), 116px)",
        ["--pfs" as string]: "clamp(30px, min(4.8vw, 7.2vh), 66px)",
        ["--mfs" as string]: "clamp(60px, min(9vw, 14vh), 150px)",
      }}
    >
      {/* ── Nav ─────────────────────────────────────────────────────── */}
      <header
        className={`fixed inset-x-0 top-0 z-50 transition-colors duration-500 ${
          scrolled ? (navDark ? "bg-night/70 backdrop-blur-xl" : "hs-glass") : ""
        }`}
      >
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-3 px-4 md:h-20 md:px-8">
          <button
            type="button"
            onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
            className={`flex min-w-0 items-center gap-2.5 transition-colors ${navDark ? "text-white" : "text-ink"}`}
          >
            <BrandMark size={34} inverse={navDark} />
            <span className="hs-display whitespace-nowrap text-[1.1rem] font-bold sm:text-[1.25rem]">{name}</span>
          </button>
          <button
            type="button"
            data-testid="demo-link"
            onClick={() => setView("demo")}
            className={`flex h-11 shrink-0 items-center gap-2 rounded-xl pl-3 pr-3 text-[15px] font-bold sm:pl-4 sm:text-base transition active:scale-[.98] ${
              navDark ? "bg-white text-ink hover:bg-white/90" : "bg-ink text-paper hover:bg-[#2E3546]"
            }`}
          >
            <Clapperboard size={18} aria-hidden="true" />
            <span className="whitespace-nowrap">{t("demo_button")}</span>
            <ArrowRight size={16} aria-hidden="true" className="hidden sm:block" />
          </button>
        </div>
      </header>

      {/* ── Hero + consent ──────────────────────────────────────────── */}
      <section className="hs-backdrop relative flex min-h-svh flex-col items-center overflow-hidden px-4 pb-14 pt-24 md:pt-32">
        <FloatingCards />
        <p className="hs-rise relative mb-5 rounded-full border border-ink/10 bg-white/60 px-4 py-1.5 text-center text-[13px] font-bold sm:text-base text-ink/70 backdrop-blur">
          {t("land_kicker")}
        </p>
        <div className="relative w-full">
          <PixelHeadline text={name} />
        </div>
        <p className="hs-rise relative mt-4 max-w-2xl text-center text-[1.3rem] leading-snug text-[#5B5A62] md:text-[1.5rem]" style={{ animationDelay: ".5s" }}>
          {tagline}
        </p>

        <div
          ref={card}
          className="hs-card hs-rise relative mt-8 flex w-full max-w-[34rem] flex-col gap-4 rounded-[28px] p-4 md:p-6"
          style={{ animationDelay: ".7s" }}
        >
          <LangChoice onChoose={chooseLang} disabled={conv.pending} />
          {lang === "kn" && <p className="-mt-1 text-lg text-ink/70">{t("kn_unverified")}</p>}
          <NetworkBanner />
          {conv.helper && (
            <p className="flex items-center gap-2 rounded-2xl bg-ink px-3 py-2 text-xl font-bold text-white">
              <HeartHandshake size={24} aria-hidden="true" /> {t("helper_on")}
            </p>
          )}

          {conv.booting && !r ? (
            <p className="text-xl">{t("app_loading")}</p>
          ) : r ? (
            <>
              <BigText prompt={r.prompt} />
              <div className="flex flex-col gap-2.5">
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
                      className={`group flex min-h-[4.25rem] items-center justify-between gap-3 rounded-2xl px-4 text-[1.3rem] font-bold transition sm:px-5 sm:text-[1.45rem] active:scale-[.99] disabled:opacity-60 ${
                        yes
                          ? "bg-ink text-paper shadow-[0_14px_30px_-12px_rgba(31,36,48,.6)] hover:bg-[#2E3546]"
                          : "border border-ink/15 bg-paper/60 text-ink hover:bg-paper"
                      }`}
                    >
                      <span className="flex min-w-0 items-center gap-3">
                        <Icon name={tile.icon} size={30} />
                        <span className="flex min-w-0 flex-col text-left">
                          <span>{pick(lang, tile.label_hi, tile.label_en, tile.label_kn)}</span>
                          {second(lang, tile.label_en) && (
                            <span lang="en" className="text-lg font-normal opacity-80">
                              {tile.label_en}
                            </span>
                          )}
                        </span>
                      </span>
                      {yes && (
                        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-violet text-white transition group-hover:translate-x-0.5">
                          <ArrowRight size={20} aria-hidden="true" />
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
            </>
          ) : (
            <>
              <p className="text-[1.5rem] font-bold leading-snug">{t("consent_text_fallback")}</p>
              <p className="text-xl">{t("boot_failed")}</p>
              <button
                type="button"
                data-action="retry"
                onClick={() => {
                  void hub.unlock();
                  void conv.start();
                }}
                className="flex min-h-[4.25rem] items-center justify-center gap-3 rounded-2xl bg-ink px-4 text-[1.45rem] font-bold text-paper"
              >
                <Check size={30} aria-hidden="true" /> {t("retry")}
              </button>
            </>
          )}
        </div>

        <nav className="hs-rise relative mt-5 flex max-w-[34rem] flex-wrap justify-center gap-2" style={{ animationDelay: ".85s" }}>
          <button type="button" data-action="helper" className={chip} onClick={() => void conv.start({ helper: !conv.helper })}>
            {conv.helper ? <X size={20} aria-hidden="true" /> : <HeartHandshake size={20} aria-hidden="true" />}
            <span className="min-w-0">{conv.helper ? t("helper_off_link") : t("helper_link")}</span>
          </button>
          <button type="button" data-action="saved" className={chip} onClick={() => setView("saved")}>
            <FolderOpen size={20} aria-hidden="true" />
            <span className="min-w-0">{t("saved_link")}</span>
          </button>
          <button type="button" data-action="providers" className={chip} onClick={() => setView("providers")}>
            <Gauge size={20} aria-hidden="true" />
            <span className="min-w-0">{t("providers_link")}</span>
          </button>
        </nav>

        <a href="#how" className="relative mt-10 text-base font-bold text-muted transition hover:text-ink">
          {t("land_scroll")}
        </a>
      </section>

      {/* ── Story: cards → dusk → night ─────────────────────────────── */}
      <div id="how">
        <CauseWheel />
      </div>
      <DuskSteps />
      <div data-dark="">
        <Manifesto />
        <section className="relative overflow-hidden bg-night px-4 pb-16 pt-24 text-white">
          <div className="hs-glow pointer-events-none absolute -top-40 left-1/2 h-[60vmin] w-[90vmin] -translate-x-1/2 rounded-full opacity-70" aria-hidden="true" />
          <div className="relative mx-auto flex max-w-3xl flex-col items-center text-center">
            <BrandMark size={56} className="text-white" inverse />
            <p className="hs-display mt-6 text-[2.2rem] font-bold leading-tight md:text-[3rem]">{tagline}</p>
            <button
              type="button"
              onClick={toStart}
              className="mt-8 flex h-14 items-center gap-2 rounded-2xl bg-white pl-6 pr-4 text-xl font-bold text-ink transition hover:bg-white/90 active:scale-[.98]"
            >
              {t("land_cta")} <ArrowUp size={20} aria-hidden="true" />
            </button>
          </div>
          <div className="relative mx-auto mt-14 max-w-3xl">
            <StatusChip />
          </div>
          <p className="relative mx-auto mt-10 max-w-3xl border-t border-white/10 pt-6 text-center text-base text-white/50">
            {name} · {t("land_kicker")}
          </p>
        </section>
      </div>
    </div>
  );
}

/** Pastel cards drifting at the hero's edges (wide screens only). */
function FloatingCards() {
  const cards = [
    { c: "linear-gradient(160deg,#EFCEBE,#DDAD95)", s: "left-[6%] top-[22%] -rotate-12", d: "0s", I: Wheat, fg: "#1F2430" },
    { c: "linear-gradient(160deg,#C9C6E0,#B0AEC6)", s: "left-[11%] top-[58%] rotate-6", d: "1.2s", I: Landmark, fg: "#1F2430" },
    { c: "linear-gradient(160deg,#8F78FF,#6C4CF1)", s: "right-[7%] top-[20%] rotate-12", d: ".6s", I: ReceiptText, fg: "#FFFFFF" },
    { c: "linear-gradient(160deg,#D7EBF3,#BAD9E6)", s: "right-[12%] top-[60%] -rotate-6", d: "1.8s", I: Flame, fg: "#1F2430" },
  ];
  return (
    <div className="pointer-events-none absolute inset-0 hidden lg:block" aria-hidden="true">
      {cards.map((k, i) => (
        <div key={i} className={`absolute ${k.s}`}>
          <div
            className="hs-float flex h-40 w-[7.5rem] flex-col justify-between rounded-[22px] p-3"
            style={{ background: k.c, color: k.fg, animationDelay: k.d, boxShadow: "0 24px 44px -18px rgba(31,36,48,.35), inset 0 0 0 1px rgba(255,255,255,.4)" }}
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-full bg-white/30">
              <k.I size={22} strokeWidth={1.8} />
            </span>
            <span className="flex flex-col gap-1.5" aria-hidden="true">
              <span className="h-1.5 w-4/5 rounded-full bg-current opacity-25" />
              <span className="h-1.5 w-1/2 rounded-full bg-current opacity-25" />
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}
