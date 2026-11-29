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
      className={`flex w-full min-w-0 select-none flex-col items-center justify-center gap-2 rounded-2xl border-2 p-3 text-center text-xl font-bold shadow-sm transition active:scale-[0.98] disabled:opacity-60 ${
        big ? "min-h-32" : "min-h-28"
      } ${primary ? "border-brand bg-brand text-white" : "border-brand/40 bg-white text-ink active:bg-brand/10"}`}
    >
      <Icon name={tile.icon} size={big ? 48 : 40} />
      <span className="break-words leading-tight [overflow-wrap:anywhere]">{label}</span>
      <EnLine text={tile.label_en} className={`leading-tight [overflow-wrap:anywhere] ${primary ? "text-white" : ""}`} />
    </button>
  );
}
