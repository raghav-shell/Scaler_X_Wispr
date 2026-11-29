import type { ReactNode } from "react";
import { useApp } from "../conversation/AppContext";
import { useTiles } from "../conversation/useTiles";
import { BigText } from "../components/BigText";
import { MicButton } from "../components/MicButton";
import { MicHints } from "../components/MicHints";
import { ScreenShell } from "../components/ScreenShell";
import { TileGrid } from "../components/TileGrid";
import { TypeBox } from "../components/TypeBox";
import { Transcript } from "../components/Transcript";

/** The generic "one prompt + tiles (+ mic)" layout used by Choose, Confirm, Question, Info. */
export function Prompted({
  top,
  promptBox,
  columns = 2,
  big,
  children,
}: {
  top?: ReactNode;
  promptBox?: boolean;
  columns?: 1 | 2;
  big?: boolean;
  children?: ReactNode;
}) {
  const { conv } = useApp();
  const tiles = useTiles();
  const r = conv.response!;
  return (
    <ScreenShell header={top}>
      {promptBox ? (
        <div className="rounded-2xl border-2 border-brand bg-white p-4 shadow-sm">
          <BigText prompt={r.prompt} />
        </div>
      ) : (
        <BigText prompt={r.prompt} />
      )}
      {children}
      <TileGrid tiles={r.options} columns={columns} big={big} {...tiles} />
      <Transcript />
      {r.allow_voice && <MicButton />}
      <MicHints />
      {r.allow_typing && <TypeBox onSend={(text) => void conv.sendTyped(text, "text")} disabled={conv.pending} />}
    </ScreenShell>
  );
}
