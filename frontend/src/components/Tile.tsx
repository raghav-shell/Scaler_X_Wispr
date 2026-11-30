import { useRef } from "react";
import type { Tile as TileT } from "../api/client";
import { pick, useLang } from "../i18n";
import { Icon } from "./icons";
import { EnLine } from "./EnLine";

const YES = new Set(["check", "yes", "circle-check"]);

/**
 * A picture tile: icon + words, ≥48 px target, text ≥20 px. Holding it for 0.6 s reads
 * the label aloud (`onHear`) instead of selecting.
 */
export function Tile({
  tile,
  onSelect,
  onHear,
  disabled,
  big,
}: {
  tile: TileT;
  onSelect: (id: string) => void;
  onHear?: (tile: TileT) => void;
  disabled?: boolean;
  big?: boolean;
}) {
  const lang = useLang();
  const timer = useRef<number | null>(null);
  const held = useRef(false);
  const label = pick(lang, tile.label_hi, tile.label_en, tile.label_kn);
  const primary = YES.has(tile.icon);

  const down = () => {
    held.current = false;
    if (!onHear) return;
    timer.current = window.setTimeout(() => {
      held.current = true;
      onHear(tile);
    }, 600);
  };
  const up = () => {
    if (timer.current) window.clearTimeout(timer.current);
    timer.current = null;
  };

  return (
    <button
      type="button"
      data-tile={tile.id}
      data-tile-id={tile.id}
      disabled={disabled}
      onPointerDown={down}
      onPointerUp={up}
      onPointerLeave={up}
      onPointerCancel={up}
      onContextMenu={(e) => e.preventDefault()}
      onClick={() => {
        if (held.current) {
          held.current = false;
          return;
        }
        onSelect(tile.id);
      }}
      className={`group flex w-full min-w-0 select-none flex-col items-center justify-center gap-2.5 rounded-[24px] p-3 text-center text-xl font-bold transition duration-200 active:scale-[0.97] disabled:opacity-60 ${
        big ? "min-h-32" : "min-h-28"
      } ${
        primary
          ? "bg-ink text-paper shadow-[0_16px_30px_-14px_rgba(31,36,48,.7)] hover:bg-[#2E3546]"
          : "hs-card text-ink ring-1 ring-ink/5 hover:-translate-y-0.5 hover:ring-violet/40"
      }`}
    >
      <span
        className={`flex items-center justify-center rounded-2xl transition ${big ? "h-16 w-16" : "h-14 w-14"} ${
          primary ? "bg-white/12 text-white" : "bg-paper text-ink group-hover:bg-violet/10 group-hover:text-violet"
        }`}
      >
        <Icon name={tile.icon} size={big ? 38 : 32} />
      </span>
      <span className="break-words leading-tight [overflow-wrap:anywhere]">{label}</span>
      <EnLine text={tile.label_en} className={`leading-tight [overflow-wrap:anywhere] ${primary ? "text-white" : ""}`} />
    </button>
  );
}
