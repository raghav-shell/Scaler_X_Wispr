import type { Tile as TileT } from "../api/client";
import { Tile } from "./Tile";

/** Server tiles in a 2-column grid (1 column for a yes/no pair on a decision screen). */
export function TileGrid({
  tiles,
  onSelect,
  onHear,
  disabled,
  columns = 2,
  big,
}: {
  tiles: TileT[] | undefined;
  onSelect: (id: string) => void;
  onHear?: (tile: TileT) => void;
  disabled?: boolean;
  columns?: 1 | 2;
  big?: boolean;
}) {
  if (!tiles || tiles.length === 0) return null;
  const odd = columns === 2 && tiles.length % 2 === 1;
  return (
    <div className={`grid gap-3 ${columns === 2 ? "grid-cols-2" : "grid-cols-1"}`} role="group">
      {tiles.map((tile, i) => (
        <div key={tile.id} className={odd && i === tiles.length - 1 ? "col-span-2" : ""}>
          <Tile tile={tile} onSelect={onSelect} onHear={onHear} disabled={disabled} big={big} />
        </div>
      ))}
    </div>
  );
}
