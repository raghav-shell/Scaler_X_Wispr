import { useApp } from "../conversation/AppContext";
import { useTiles } from "../conversation/useTiles";
import { useT } from "../i18n";
import { BigText } from "../components/BigText";
import { MicButton } from "../components/MicButton";
import { MicHints } from "../components/MicHints";
import { ScreenShell } from "../components/ScreenShell";
import { TileGrid } from "../components/TileGrid";
import { TypeBox } from "../components/TypeBox";
import { Transcript } from "../components/Transcript";

/** S4b Status text: read the SMS/passbook/screen aloud, or (helpers) type it; "Nahi" skips. */
export function StatusText() {
  const { conv } = useApp();
  const tiles = useTiles();
  const t = useT();
  const r = conv.response!;
  return (
    <ScreenShell>
      <BigText prompt={r.prompt} />
      {r.allow_voice && <MicButton />}
      <Transcript />
      <MicHints />
      {r.allow_typing && (
        <TypeBox multiline label={t("status_text_label")} onSend={(text) => void conv.sendTyped(text, "status_text")} disabled={conv.pending} />
      )}
      <TileGrid tiles={r.options} {...tiles} />
    </ScreenShell>
  );
}
