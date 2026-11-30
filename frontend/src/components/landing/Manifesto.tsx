import { useEffect, useRef } from "react";
import { BadgeIndianRupee, Fingerprint, Sparkle, Wheat } from "lucide-react";
import type { ReactNode } from "react";
import { brandName } from "../../brand";
import { useLang, useT } from "../../i18n";

type Item = { kind: "word"; text: string; muted: boolean } | { kind: "node"; node: ReactNode };

function Sticker({ label, bg, r }: { label: string; bg: string; r: number }) {
  return (
    <span
      className="hs-sticker inline-block whitespace-nowrap rounded-[.16em] px-[.62em] pb-[.3em] pt-[.28em] font-bold text-ink"
      style={{ background: bg, fontSize: ".42em", ["--r" as string]: `${r}deg`, boxShadow: "0 .12em .3em rgba(0,0,0,.35)" }}
    >
      {label}
    </span>
  );
}

function Trinket({ children, bg, r, size = 1 }: { children: ReactNode; bg: string; r: number; size?: number }) {
  return (
    <span
      className="hs-sticker inline-flex items-center justify-center rounded-[.3em] text-ink"
      style={{
        width: `${size}em`,
        height: `${size}em`,
        background: bg,
        ["--r" as string]: `${r}deg`,
        boxShadow: "0 .14em .36em rgba(0,0,0,.45), inset 0 .05em 0 rgba(255,255,255,.6), inset 0 -.08em .2em rgba(31,36,48,.18)",
      }}
    >
      {children}
    </span>
  );
}

const toWords = (s: string): Item[] =>
  s.split(/\s+/).filter(Boolean).map((w) => ({ kind: "word", text: w.replace(/\*/g, ""), muted: w.includes("*") }));

/** Night section: one huge line scrolls sideways; letters drop in, stickers pop on a spring. */
export function Manifesto() {
  const t = useT();
  const lang = useLang();
  const section = useRef<HTMLElement>(null);
  const track = useRef<HTMLDivElement>(null);

  const items: Item[] = [
    ...toWords(t("land_m1")),
    { kind: "node", node: <Sticker label={t("land_tag1")} bg="#EFCEBE" r={-8} /> },
    { kind: "node", node: <Trinket bg="linear-gradient(150deg,#F6E2D8,#DDAD95)" r={-12}><BadgeIndianRupee size=".62em" strokeWidth={1.6} /></Trinket> },
    { kind: "node", node: <Sticker label={t("land_tag2")} bg="#B0AEC6" r={6} /> },
    { kind: "node", node: <Sparkle size=".42em" color="#F4E3D3" fill="#F4E3D3" /> },
    ...toWords(t("land_m2", { name: brandName(lang) })),
    { kind: "node", node: <Trinket bg="linear-gradient(150deg,#D7EBF3,#BAD9E6)" r={10} size={0.9}><Wheat size=".56em" strokeWidth={1.6} /></Trinket> },
    { kind: "node", node: <Sticker label={t("land_tag3")} bg="#BAD9E6" r={-10} /> },
    { kind: "node", node: <Sticker label={t("land_tag4")} bg="#EBC9AE" r={4} /> },
    { kind: "node", node: <Trinket bg="linear-gradient(150deg,#A996FF,#6C4CF1)" r={-8} size={0.8}><Fingerprint size=".5em" color="#fff" strokeWidth={1.6} /></Trinket> },
    { kind: "node", node: <Sticker label={t("land_tag6")} bg="#EFCEBE" r={-4} /> },
    { kind: "node", node: <Sticker label={t("land_tag5")} bg="#B0AEC6" r={5} /> },
  ];

  useEffect(() => {
    const sec = section.current;
    const tr = track.current;
    if (!sec || !tr) return;
    let raf = 0;
    let x = NaN;
    const kids = Array.from(tr.children) as HTMLElement[];
    const frame = () => {
      const W = sec.clientWidth;
      const H = window.innerHeight;
      const rect = sec.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, -rect.top / Math.max(1, rect.height - H)));
      const start = W * 0.08;
      const end = -(tr.scrollWidth - W * 0.9);
      const target = start + (end - start) * p;
      x = Number.isNaN(x) ? target : x + (target - x) * 0.12;
      tr.style.transform = `translate3d(${x}px, -50%, 0)`;
      if (rect.top < H * 0.2) {
        for (const k of kids) {
          if (k.classList.contains("in")) continue;
          if (k.getBoundingClientRect().left < W * 0.88) k.classList.add("in");
        }
      }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [lang]);

  return (
    <section ref={section} className="relative h-[520vh] bg-night text-white" aria-label={t("land_m2", { name: brandName(lang) }).replace(/\*/g, "")}>
      <div className="sticky top-0 h-svh overflow-hidden">
        <div
          ref={track}
          aria-hidden="true"
          className="hs-display absolute left-0 top-1/2 flex items-center whitespace-nowrap font-bold"
          style={{ fontSize: "var(--mfs)", gap: "calc(var(--mfs) * .32)" }}
        >
          {items.map((it, i) =>
            it.kind === "word" ? (
              <span key={i} className={`hs-item ${it.muted ? "text-[#6E7180]" : ""}`}>
                {(/^[\x00-\x7F]+$/.test(it.text) ? Array.from(it.text) : [it.text]).map((c, j) => (
                  <span key={j} className="hs-char" style={{ transitionDelay: `${j * 35}ms` }}>
                    {c}
                  </span>
                ))}
              </span>
            ) : (
              <span key={i} className="hs-item inline-flex">
                {it.node}
              </span>
            ),
          )}
          <span className="inline-block w-[30vw]" />
        </div>
      </div>
    </section>
  );
}
