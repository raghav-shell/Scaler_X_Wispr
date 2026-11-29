/** Live microphone level (docs/02 §12). rms is 0..~0.3; shown as 5 bars. */
export function LevelMeter({ rms, active }: { rms: number; active: boolean }) {
  const level = active ? Math.min(1, rms / 0.15) : 0;
  return (
    <div className="flex h-8 items-end gap-1.5" aria-hidden="true">
      {[0.15, 0.35, 0.55, 0.75, 0.9].map((th, i) => (
        <span
          key={i}
          className={`w-2.5 rounded-full transition-all ${level >= th ? "bg-accent" : "bg-ink/20"}`}
          style={{ height: `${30 + i * 17}%` }}
        />
      ))}
    </div>
  );
}
