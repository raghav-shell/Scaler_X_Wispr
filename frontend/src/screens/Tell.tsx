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

/** S2 Tell your problem: mic + the tap path (scheme tiles → symptom tiles), always visible. */
export function Tell() {
  const { conv } = useApp();
  const tiles = useTiles();
  const t = useT();
  const r = conv.response!;
  return (
    <ScreenShell>
      <BigText prompt={r.prompt} />
      <p className="text-xl text-ink/75">{t("example_story")}</p>
      {(r.options ?? []).length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl font-bold">{t("or_tap")}</h2>
          <TileGrid tiles={r.options} {...tiles} />
        </section>
      )}
      {r.allow_voice && <MicButton />}
      <Transcript />
      <MicHints />
      {r.allow_typing && <TypeBox onSend={(text) => void conv.sendTyped(text, "text")} disabled={conv.pending} />}
    </ScreenShell>
  );
}
