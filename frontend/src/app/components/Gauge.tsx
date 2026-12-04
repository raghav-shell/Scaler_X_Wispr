type GaugeProps = {
  value: number;
  color?: string;
  showLabels?: boolean;
  min?: string;
  max?: string;
};

const TICKS = 40;
const CX = 100;
const CY = 100;
const R = 80;

export function Gauge({ value, color = "#ef4d23", showLabels = false, min, max }: GaugeProps) {
  const active = Math.round((value / 100) * TICKS);
  const marks = Array.from({ length: TICKS }, (_, i) => {
    const angle = Math.PI + (i / (TICKS - 1)) * Math.PI;
    const inner = R - 10;
    return {
      x1: CX + inner * Math.cos(angle),
      y1: CY + inner * Math.sin(angle),
      x2: CX + R * Math.cos(angle),
      y2: CY + R * Math.sin(angle),
      on: i < active,
    };
  });

  return (
    <div className="mx-auto w-full max-w-[260px]">
      <svg viewBox="0 0 200 120" className="w-full" aria-hidden="true">
        {marks.map((mark, i) => (
          <line
            key={i}
            x1={mark.x1}
            y1={mark.y1}
            x2={mark.x2}
            y2={mark.y2}
            stroke={mark.on ? color : "#d4d4d8"}
            strokeWidth={2.5}
            strokeLinecap="round"
          />
        ))}
        <text x={100} y={105} textAnchor="middle" fontSize={22} fontWeight={600} fill="#0b0f1a">
          {value}%
        </text>
      </svg>
      {showLabels ? (
        <div className="flex justify-between text-[11px] text-neutral-500">
          <span>{min}</span>
          <span>{max}</span>
        </div>
      ) : null}
    </div>
  );
}
