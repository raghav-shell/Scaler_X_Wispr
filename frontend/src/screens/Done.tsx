import { FolderOpen, RotateCcw } from "lucide-react";
import { useApp } from "../conversation/AppContext";
import { useTiles } from "../conversation/useTiles";
import { useT } from "../i18n";
import { BigText } from "../components/BigText";
import { ScreenShell } from "../components/ScreenShell";
import { TileGrid } from "../components/TileGrid";

/** S8 Done: the follow-up line, a big "Naya shuru", and the saved slips. */
export function Done() {
  const { conv, control, setView } = useApp();
  const tiles = useTiles();
  const t = useT();
  const r = conv.response!;
  const hasRestartTile = (r.options ?? []).length > 0;
  return (
    <ScreenShell>
      <BigText prompt={r.prompt} />
      {hasRestartTile ? (
        <TileGrid tiles={r.options} columns={1} big {...tiles} />
      ) : (
        <button
          type="button"
          data-testid="done-restart"
          onClick={() => control("restart")}
          disabled={conv.pending}
          className="flex min-h-20 items-center justify-center gap-3 rounded-2xl bg-brand px-4 text-[1.5rem] font-bold text-white shadow"
        >
          <RotateCcw size={34} aria-hidden="true" /> {t("done_new")}
        </button>
      )}
      <button
        type="button"
        data-action="saved"
        onClick={() => setView("saved")}
        className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-brand px-4 text-xl font-bold text-brand"
      >
        <FolderOpen size={26} aria-hidden="true" /> {t("saved_link")}
      </button>
    </ScreenShell>
  );
}
