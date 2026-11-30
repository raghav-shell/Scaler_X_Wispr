import { useEffect, useMemo, useState } from "react";

// 9×9 pixel icons of what the app is about. k ink · v violet · w white · p peach · l lilac.
const PAL: Record<string, string> = { k: "#1F2430", v: "#6C4CF1", w: "#FFFFFF", p: "#DDAD95", l: "#B0AEC6" };
const ICONS: string[][] = [
  // speech bubble (you speak)
  [".kkkkkkk.", "kwwwwwwwk", "kwvwvwvwk", "kwwwwwwwk", ".kkkkkkk.", "..kk.....", ".kk......", "k........", "........."],
  // rupee coin
  ["..kkkkk..", ".kpppppk.", "kpkkkkkpk", "kppppkppk", "kpkkkkkpk", "kppkkpppk", ".kpppkkk.", "..kkkkk..", "........."],
  // wheat (PM-KISAN)
  ["....k....", "...kpk...", "..kpkpk..", "...kpk...", "..kpkpk..", "...kpk...", "....k....", "....k....", "...kkk..."],
  // bank
  ["....k....", "..kkvkk..", ".kkkkkkk.", "kkkkkkkkk", ".kwkwkwk.", ".kwkwkwk.", ".kwkwkwk.", "kkkkkkkkk", "kkkkkkkkk"],
  // LPG cylinder
  ["...kkk...", "..kk.kk..", ".kkkkkkk.", ".kvvvvvk.", ".kvwvvvk.", ".kvwvvvk.", ".kvvvvvk.", ".kkkkkkk.", "..k...k.."],
  // the slip
  [".kkkkkk..", ".kwwwwkk.", ".kwkkwwk.", ".kwwwwwk.", ".kwllllk.", ".kwwwwwk.", ".kwllllk.", ".kwwwwwk.", ".kkkkkkk."],
  // mic
  ["...kkk...", "..kvvvk..", "..kvwvk..", "..kvvvk..", "k.kvvvk.k", "k..kkk..k", ".kk...kk.", "...kkk...", "....k...."],
];

function PixelIcon({ rows }: { rows: string[] }) {
  return (
    <svg viewBox="0 0 9 9" className="hs-pixel" aria-hidden="true">
      {rows.flatMap((row, y) =>
        [...row].map((c, x) => (c === "." ? null : <rect key={`${x}-${y}`} x={x} y={y} width={1.02} height={1.02} fill={PAL[c]} />)),
      )}
    </svg>
  );
}

function graphemes(text: string): string[] {
  const Seg = (Intl as unknown as { Segmenter?: new (l?: string, o?: object) => { segment(s: string): Iterable<{ segment: string }> } }).Segmenter;
  if (Seg) return Array.from(new Seg(undefined, { granularity: "grapheme" }).segment(text), (s) => s.segment);
  return Array.from(text);
}

const reduced = () => typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * The hero headline: seven pixel icons pop in, then each one squashes into an ink stroke as
 * the next letter of the product name wipes in. Ends as the plain word, centred.
 * Screen readers get the name once (aria-label); the animated pieces are hidden from them.
 */
export function PixelHeadline({ text }: { text: string }) {
  const chars = useMemo(() => graphemes(text), [text]);
  const n = chars.length;
  const [popped, setPopped] = useState(0);
  const [k, setK] = useState(0);

  useEffect(() => {
    if (reduced()) {
      setPopped(ICONS.length);
      setK(n);
      return;
    }
    setPopped(0);
    setK(0);
    const timers: number[] = [];
    ICONS.forEach((_, j) => timers.push(window.setTimeout(() => setPopped(j + 1), 250 + j * 90)));
    for (let i = 1; i <= n; i++) timers.push(window.setTimeout(() => setK(i), 1300 + i * 190));
    return () => timers.forEach(clearTimeout);
  }, [n, text]);

  const nonSpace = chars.filter((c) => c.trim()).length || 1;
  const shown = chars.slice(0, k).filter((c) => c.trim()).length;
  const iconsLeft = Math.ceil((ICONS.length * (nonSpace - shown)) / nonSpace);

  return (
    <h1 aria-label={text} className="hs-display font-bold leading-[1.05] text-ink" style={{ fontSize: "var(--hfs)" }}>
      <span className="hs-hl-row" aria-hidden="true" style={{ ["--ic" as string]: "calc(var(--hfs) * .62)" }}>
        {chars.map((c, i) => (
          <span key={`c${i}`} className={`hs-letter ${i < k ? "on" : ""}`}>
            {c === " " ? "\u00a0" : c}
          </span>
        ))}
        {ICONS.map((rows, j) => {
          const gone = j < ICONS.length - iconsLeft;
          const cls = gone ? "gone" : j < popped ? "pop" : "wait";
          return (
            <span key={`i${j}`} className={`hs-icon ${cls}`}>
              <PixelIcon rows={rows} />
            </span>
          );
        })}
      </span>
    </h1>
  );
}
