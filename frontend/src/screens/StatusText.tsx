import { useEffect, useRef, useState } from "react";
import { Camera } from "lucide-react";
import { getProviders, postOcr } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { useTiles } from "../conversation/useTiles";
import { useLang, useT } from "../i18n";
import { BigText } from "../components/BigText";
import { MicButton } from "../components/MicButton";
import { MicHints } from "../components/MicHints";
import { ScreenShell } from "../components/ScreenShell";
import { TileGrid } from "../components/TileGrid";
import { TypeBox } from "../components/TypeBox";
import { Transcript } from "../components/Transcript";

const OCR_MAX_BYTES = 2 * 1024 * 1024;

/** S4b Status text: read the SMS/passbook/screen aloud, or (helpers) type it; "Nahi" skips. */
export function StatusText() {
  const { conv } = useApp();
  const tiles = useTiles();
  const t = useT();
  const lang = useLang();
  const r = conv.response!;
  const fileRef = useRef<HTMLInputElement>(null);
  const [ocrOn, setOcrOn] = useState(false);
  const [reading, setReading] = useState(false);
  const [note, setNote] = useState<"failed" | "sensitive" | null>(null);

  // Providers once on mount; no button when OCR is off or the fetch fails.
  useEffect(() => {
    const ac = new AbortController();
    getProviders(ac.signal).then(
      (p) => setOcrOn(p.ocr !== "off"),
      () => setOcrOn(false),
    );
    return () => ac.abort();
  }, []);

  const onPhoto = async (file: File | undefined) => {
    if (fileRef.current) fileRef.current.value = "";
    if (!file) return;
    setNote(null);
    if (file.size > OCR_MAX_BYTES) {
      setNote("failed");
      return;
    }
    setReading(true);
    try {
      const res = await postOcr(file, lang === "en" ? "en" : "hi");
      if (!res.text.trim()) {
        setNote("failed");
      } else {
        if (res.sensitive_found) setNote("sensitive");
        await conv.sendTyped(res.text, "status_text");
      }
    } catch {
      setNote("failed");
    } finally {
      setReading(false);
    }
  };

  return (
    <ScreenShell>
      <BigText prompt={r.prompt} />
      {r.allow_voice && <MicButton />}
      <Transcript />
      <MicHints />
      {r.allow_typing && (
        <TypeBox multiline label={t("status_text_label")} onSend={(text) => void conv.sendTyped(text, "status_text")} disabled={conv.pending} />
      )}
      {ocrOn && (
        <>
          <input
            ref={fileRef}
            type="file"
            accept="image/*"
            className="hidden"
            data-testid="ocr-file"
            onChange={(e) => void onPhoto(e.target.files?.[0])}
          />
          <button
            type="button"
            data-action="ocr"
            disabled={reading || conv.pending}
            onClick={() => fileRef.current?.click()}
            className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-brand px-4 text-xl font-bold text-brand disabled:opacity-50"
          >
            <Camera size={26} aria-hidden="true" /> {reading ? t("ocr_reading") : t("ocr_button")}
          </button>
          {note && (
            <p role="status" className="text-xl">
              {note === "failed" ? t("ocr_failed") : t("ocr_sensitive")}
            </p>
          )}
        </>
      )}
      <TileGrid tiles={r.options} {...tiles} />
    </ScreenShell>
  );
}
