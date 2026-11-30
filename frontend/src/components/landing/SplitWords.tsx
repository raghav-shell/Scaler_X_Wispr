/**
 * A line split into words that rise and un-blur one after another when a parent gets `hs-in`.
 * Words wrapped in *stars* are the muted accent words (grey on light, lilac on dark).
 */
export function SplitWords({ text, offset = 0, stagger = 0.09, mutedClass = "text-muted" }: {
  text: string;
  offset?: number;
  stagger?: number;
  mutedClass?: string;
}) {
  const words = text.split(/\s+/).filter(Boolean);
  return (
    <>
      {words.map((w, i) => {
        const muted = /^\*.*\*[.,!?।]?$/.test(w);
        const clean = w.replace(/\*/g, "");
        return (
          <span key={i}>
            <span className={`hs-word ${muted ? mutedClass : ""}`} style={{ transitionDelay: `${(i + offset) * stagger}s` }}>
              {clean}
            </span>
            {i < words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </>
  );
}
