/** The logo mark: a voice wave rising out of a coin (the money that should arrive). currentColor. */
export function BrandMark({ size = 36, className = "", inverse = false }: { size?: number; className?: string; inverse?: boolean }) {
  const cut = inverse ? "#0c0b12" : "var(--color-paper, #f1ecea)";
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" aria-hidden="true" className={className}>
      <circle cx="24" cy="24" r="21" fill="currentColor" />
      <g stroke={cut} strokeWidth="3.6" strokeLinecap="round" fill="none">
        <path d="M14 21v6" />
        <path d="M20 16v16" />
        <path d="M26 12.5v23" />
        <path d="M32 18v12" />
      </g>
      <circle cx="38.5" cy="9.5" r="5" fill="#8f78ff" stroke={cut} strokeWidth="2.5" />
    </svg>
  );
}
