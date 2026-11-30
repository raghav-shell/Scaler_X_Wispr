import { useEffect, useRef, useState } from "react";
import { Ban, BadgeCheck, Fingerprint, Flame, IdCard, Landmark, Link2Off, ScrollText, Sprout, UserX } from "lucide-react";
import type { StringKey } from "../../i18n";
import { useT } from "../../i18n";
import { SplitWords } from "./SplitWords";

// Ten real failure types the engine diagnoses, as pastel cards.
const CARDS: { key: StringKey; Icon: typeof Ban; bg: string; fg: string }[] = [
  { key: "land_c1", Icon: Link2Off, bg: "linear-gradient(160deg,#EFCEBE,#DDAD95)", fg: "#1F2430" },
  { key: "land_c2", Icon: Ban, bg: "linear-gradient(160deg,#C9C6E0,#B0AEC6)", fg: "#1F2430" },
  { key: "land_c3", Icon: ScrollText, bg: "linear-gradient(160deg,#D7EBF3,#BAD9E6)", fg: "#1F2430" },
  { key: "land_c4", Icon: UserX, bg: "linear-gradient(160deg,#2B2F3D,#1F2430)", fg: "#F1ECEA" },
  { key: "land_c5", Icon: IdCard, bg: "linear-gradient(160deg,#F3DCCB,#EBC9AE)", fg: "#1F2430" },
  { key: "land_c6", Icon: BadgeCheck, bg: "linear-gradient(160deg,#8F78FF,#6C4CF1)", fg: "#FFFFFF" },
  { key: "land_c7", Icon: Sprout, bg: "linear-gradient(160deg,#DCE7D5,#B9CDB0)", fg: "#1F2430" },
  { key: "land_c8", Icon: Landmark, bg: "linear-gradient(160deg,#E7D3D6,#BF9FA5)", fg: "#1F2430" },
  { key: "land_c9", Icon: Flame, bg: "linear-gradient(160deg,#F6E2D8,#EFCEBE)", fg: "#1F2430" },
  { key: "land_c10", Icon: Fingerprint, bg: "linear-gradient(160deg,#5E7378,#4C6165)", fg: "#F1ECEA" },
];

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const eInOut = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const ease = (p: number, a: number, b: number) => eInOut(clamp((p - a) / (b - a)));

type Pose = [number, number, number, number]; // x, y, rotation°, opacity

/**
 * Pinned stage: the cards fall into a pile, fan out along an arc and turn right-to-left as
 * you scroll, each one gliding with its own small lag. Pure transforms (no layout per frame).
 */
export function CauseWheel() {
  const t = useT();
  const section = useRef<HTMLElement>(null);
  const cardEls = useRef<(HTMLDivElement | null)[]>([]);
  const [revealed, setRevealed] = useState(false);
  const revRef = useRef(false);

  useEffect(() => {
    const sec = section.current;
    if (!sec) return;
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const shown: Pose[] = CARDS.map(() => [0, 0, 0, 0]);
    let raf = 0;
    let last = performance.now();
    let first = true;

    const frame = (now: number) => {
      const dt = Math.min(64, now - last);
      last = now;
      const W = sec.clientWidth;
      const H = window.innerHeight;
      const mobile = W < 820;
      const rect = sec.getBoundingClientRect();
      const p = clamp(-rect.top / Math.max(1, rect.height - H));
      if (p > 0.02 && !revRef.current) {
        revRef.current = true;
        setRevealed(true);
      }
      const cw = mobile ? Math.min(W * 0.36, H * 0.22) : Math.min(W / 1440, H / 780) * 210;
      const R = mobile ? W * 1.25 : (900 * W) / 1440;
      const step = 2 * Math.asin(Math.min(1, (1.08 * cw) / (2 * R)));
      const cx = W / 2;
      const cy = (mobile ? H * 0.78 : H * 0.76) + R;
      const gather = ease(p, 0.0, 0.18); // from below into the pile
      const fan = ease(p, 0.18, 0.36); // pile → arc
      const turn = ease(p, 0.36, 0.92) * 5; // arc turns 5 slots
      CARDS.forEach((_, i) => {
        const startY = H + cw * 1.4;
        const pile: Pose = [cx + ((i % 3) - 1) * cw * 0.1, H * 0.62 + (((i * 7) % 5) - 2) * cw * 0.05, (i % 2 ? 1 : -1) * (4 + i * 1.3), 1];
        const from: Pose = [cx + (i - 4.5) * cw * 0.5, startY, (i - 4.5) * 6, 1];
        const slot = i - 4.5 - turn + 2.5;
        const a = slot * step;
        const arc: Pose = [cx + R * Math.sin(a), cy - R * Math.cos(a), (a * 180) / Math.PI, Math.abs(a) < 1.1 ? 1 : 0];
        const mid: Pose = from.map((v, j) => v + (pile[j] - v) * gather) as Pose;
        const target: Pose = mid.map((v, j) => v + (arc[j] - v) * fan) as Pose;
        const s = shown[i];
        const w = reduce || first ? 1 : 1 - Math.pow(1 - (0.07 + (i % 4) * 0.01), dt / 16.67);
        for (let j = 0; j < 4; j++) s[j] += (target[j] - s[j]) * w;
        const el = cardEls.current[i];
        if (el) {
          el.style.width = `${cw}px`;
          el.style.height = `${cw * 1.32}px`;
          el.style.transform = `translate3d(${s[0] - cw / 2}px, ${s[1] - cw * 0.66}px, 0) rotate(${s[2]}deg)`;
          el.style.opacity = String(s[3]);
          el.style.fontSize = `${cw * 0.095}px`;
        }
      });
      first = false;
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, []);

  return (
    <section ref={section} aria-labelledby="how-title" className="relative h-[340vh] bg-paper">
      <div className="sticky top-0 h-svh overflow-hidden">
        <div className={`absolute inset-x-0 top-[16%] z-10 px-4 text-center ${revealed ? "hs-in" : ""}`}>
          <h2 id="how-title" className="hs-display mx-auto max-w-4xl font-bold leading-[1.12] text-ink" style={{ fontSize: "var(--pfs)" }}>
            <SplitWords text={t("land_how_a")} />
            <br />
            <SplitWords text={t("land_how_b")} offset={6} />
          </h2>
          <p className="mx-auto mt-4 max-w-xl text-[#5B5A62]" style={{ fontSize: "max(18px, calc(var(--pfs) * .32))" }}>
            {t("land_how_sub")}
          </p>
        </div>
        <div aria-hidden="true">
          {CARDS.map(({ key, Icon, bg, fg }, i) => (
            <div
              key={key}
              ref={(el) => {
                cardEls.current[i] = el;
              }}
              className="absolute left-0 top-0 flex flex-col justify-between overflow-hidden rounded-[1.1em] p-[0.9em] will-change-transform"
              style={{
                background: bg,
                color: fg,
                opacity: 0,
                boxShadow: "0 14px 34px -12px rgba(31,36,48,.35), inset 0 0 0 1px rgba(255,255,255,.35)",
              }}
            >
              <span className="flex h-[2.6em] w-[2.6em] items-center justify-center rounded-full bg-white/30">
                <Icon size="1.5em" strokeWidth={1.8} />
              </span>
              <span className="text-[1.25em] font-bold leading-tight">{t(key)}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
