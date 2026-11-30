import { useEffect, useRef, useState } from "react";
import { Camera, Check, Copy, Download, FileText, Printer, Save, ScrollText, Share2 } from "lucide-react";
import { getBlob, getText } from "../api/client";
import { useApp } from "../conversation/AppContext";
import { localPrompt } from "../conversation/localPrompts";
import { useTiles } from "../conversation/useTiles";
import { pick, useLang, useT } from "../i18n";
import { BigText } from "../components/BigText";
import { EnLine } from "../components/EnLine";
import { MicButton } from "../components/MicButton";
import { MicHints } from "../components/MicHints";
import { ScreenShell } from "../components/ScreenShell";
import { SlipPreview } from "../components/SlipPreview";
import { TileGrid } from "../components/TileGrid";
import { WhyPanel } from "../components/WhyPanel";
import { saveSlip } from "../storage/savedSlips";
import { Honesty } from "./Explanation";

/** slip.pdf → slip.html / slip.png (same route family, docs/03 §3.1). */
export function slipVariant(url: string, ext: "html" | "pdf" | "png"): string {
  return url.replace(/\.(pdf|html|png)(\?.*)?$/, `.${ext}$2`);
}

function downloadBlob(blob: Blob, name: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
}

/** S7 Slip: preview, Print · PDF · Photo · Share · Save, bank form, escalation, another problem. */
export function Slip() {
  const { conv, voice, demo } = useApp();
  const tiles = useTiles();
  const t = useT();
  const lang = useLang();
  const r = conv.response!;
  const ex = r.explanation ?? null;
  const frame = useRef<HTMLIFrameElement>(null);
  const [html, setHtml] = useState<string | null>(null);
  const [previewOk, setPreviewOk] = useState<boolean | null>(null);
  const [escalation, setEscalation] = useState<string | null>(null);
  const [showEsc, setShowEsc] = useState(false);
  const [saved, setSaved] = useState(false);
  const [copied, setCopied] = useState(false);
  const [failedMsg, setFailedMsg] = useState(false);

  const htmlUrl = r.slip_url ? slipVariant(r.slip_url, "html") : null;

  useEffect(() => {
    let live = true;
    setPreviewOk(null);
    if (htmlUrl)
      getText(htmlUrl)
        .then((h) => live && (setHtml(h), setPreviewOk(true)))
        .catch(() => live && setPreviewOk(false));
    else setPreviewOk(false);
    if (r.escalation_url)
      getText(r.escalation_url)
        .then((txt) => live && setEscalation(txt))
        .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [htmlUrl, r.escalation_url]);

  const confirmAloud = (key: string) => void voice.say(localPrompt(key));
  const fail = () => {
    setFailedMsg(true);
    setTimeout(() => setFailedMsg(false), 4000);
  };

  const ref = r.ref ?? null;
  const fileBase = ref ?? "slip";

  const doPrint = () => {
    confirmAloud("slip_printing");
    try {
      const w = frame.current?.contentWindow;
      if (w && previewOk) w.print();
      else window.print();
    } catch {
      window.print();
    }
  };

  const doPdf = async () => {
    if (!r.slip_url) return doPrint();
    try {
      downloadBlob(await getBlob(r.slip_url), `${fileBase}.pdf`);
      confirmAloud("slip_downloaded");
    } catch {
      doPrint(); // PDF render failed → print the HTML (docs/08 §6)
    }
  };

  const doPhoto = async () => {
    if (!r.slip_url) return fail();
    try {
      downloadBlob(await getBlob(slipVariant(r.slip_url, "png")), `${fileBase}.png`);
      confirmAloud("slip_downloaded");
    } catch {
      fail();
    }
  };

  const shareText = ex
    ? t("slip_share_text", { office: pick(lang, ex.office_hi, ex.office_en, ex.office_kn), ask: pick(lang, ex.ask.text_hi, ex.ask.text_en, ex.ask.text_kn) })
    : pick(lang, r.prompt.text_hi, r.prompt.text_en, r.prompt.text_kn);

  // Fetch the PDF before the tap: awaiting a download inside the tap lets the user activation
  // expire on mobile Safari/Chrome, and navigator.share() then fails with NotAllowedError.
  const pdfBlob = useRef<Blob | null>(null);
  useEffect(() => {
    pdfBlob.current = null;
    if (!r.slip_url || !navigator.canShare) return;
    let live = true;
    getBlob(r.slip_url).then((b) => { if (live) pdfBlob.current = b; }).catch(() => undefined);
    return () => { live = false; };
  }, [r.slip_url]);

  const doShare = async () => {
    try {
      if (pdfBlob.current && navigator.canShare) {
        const blob = pdfBlob.current;
        const file = new File([blob], `${fileBase}.pdf`, { type: "application/pdf" });
        if (navigator.canShare({ files: [file] })) {
          await navigator.share({ files: [file], text: shareText });
          confirmAloud("slip_shared");
          return;
        }
      }
      if (navigator.share) {
        await navigator.share({ text: shareText });
        confirmAloud("slip_shared");
        return;
      }
      window.open(`https://wa.me/?text=${encodeURIComponent(shareText)}`, "_blank", "noopener");
      confirmAloud("slip_shared");
    } catch (e) {
      if (!(e instanceof DOMException && e.name === "AbortError")) fail();
    }
  };

  const doSave = async () => {
    if (!ex) return fail();
    const id = `${r.session_id}:${r.decision?.cause_id ?? "x"}`;
    const ok = await saveSlip({
      id,
      ref,
      causeId: r.decision?.cause_id ?? "UNKNOWN",
      titleHi: ex.title_hi,
      titleEn: ex.title_en,
      titleKn: ex.title_kn ?? null,
      savedAt: new Date().toISOString(),
      explanation: ex,
      slipHtml: html,
      escalationText: escalation,
      alternatives: r.decision?.alternatives ?? [],
      outcome: null,
    });
    if (!ok) return fail(); // storage unavailable: don't say "saved" when it is only in memory
    setSaved(true);
    confirmAloud("slip_saved");
  };

  const doForm = () => {
    if (!r.form_url) return;
    confirmAloud("form_ready");
    window.open(r.form_url, "_blank", "noopener");
  };

  const act =
    "flex min-h-20 min-w-0 flex-col items-center justify-center gap-1 rounded-2xl border-2 border-brand bg-white px-1 text-xl font-bold text-brand active:bg-brand/10";

  return (
    <ScreenShell>
      <h1 className="text-[1.6rem] font-bold text-brand">{t("slip_title")}</h1>
      {ex && <Honesty ex={ex} decision={r.decision} />}

      {previewOk === null && <p className="text-xl">{t("slip_loading")}</p>}
      {previewOk && htmlUrl && <SlipPreview ref={frame} src={htmlUrl} title={t("slip_title")} />}
      {previewOk === false && (
        <div className="rounded-2xl border-2 border-brand/25 bg-white p-4 text-xl" data-testid="slip-fallback">
          <p className="mb-2">{t("slip_preview_missing")}</p>
          {ex && (
            <>
              <p className="font-bold">{pick(lang, ex.title_hi, ex.title_en, ex.title_kn)}</p>
              <EnLine text={ex.title_en} />
              <p className="mt-2">
                <b>{t("ex_where")}:</b> {pick(lang, ex.office_hi, ex.office_en, ex.office_kn)}
              </p>
              <EnLine text={ex.office_en} />
              <p className="mt-2">
                <b>{t("ex_say")}:</b> “{pick(lang, ex.ask.text_hi, ex.ask.text_en, ex.ask.text_kn)}”
              </p>
              <p lang="en" className="mt-1 text-ink/80">“{ex.ask_en}”</p>
              <p className="mt-2">
                <b>{t("ex_carry")}:</b> {(ex.documents ?? []).map((d) => pick(lang, d.label_hi, d.label_en, d.label_kn)).join(", ")}
              </p>
              <p lang="en" className="mt-1 text-ink/80">
                {lang === "kn" && (ex.documents ?? []).map((d) => d.label_en).join(", ")}
              </p>
            </>
          )}
        </div>
      )}

      <div className="grid grid-cols-3 gap-2">
        <button type="button" data-action="print" className={act} onClick={doPrint}>
          <Printer size={28} aria-hidden="true" /> {t("slip_print")}
        </button>
        <button type="button" data-action="pdf" className={act} onClick={() => void doPdf()}>
          <Download size={28} aria-hidden="true" /> {t("slip_pdf")}
        </button>
        <button type="button" data-action="photo" className={act} onClick={() => void doPhoto()}>
          <Camera size={28} aria-hidden="true" /> {t("slip_photo")}
        </button>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <button type="button" data-action="share" className={act} onClick={() => void doShare()}>
          <Share2 size={28} aria-hidden="true" /> {t("slip_share")}
        </button>
        <button
          type="button"
          data-testid="slip-save"
          data-action="save"
          className={`${act} ${saved ? "!bg-brand !text-white" : ""}`}
          onClick={() => void doSave()}
        >
          {saved ? <Check size={28} aria-hidden="true" /> : <Save size={28} aria-hidden="true" />}
          {saved ? t("slip_saved") : t("slip_save")}
        </button>
      </div>
      {failedMsg && (
        <p role="alert" className="rounded-xl bg-accent/10 p-3 text-xl font-bold">
          {t("slip_action_failed")}
        </p>
      )}

      {r.form_url && (
        <button
          type="button"
          data-testid="bank-form"
          data-action="form"
          onClick={doForm}
          className="flex min-h-16 items-center justify-center gap-3 rounded-2xl bg-brand px-4 text-[1.4rem] font-bold text-white shadow"
        >
          <FileText size={30} aria-hidden="true" /> {t("slip_form")}
        </button>
      )}

      {r.escalation_url && (
        <section className="rounded-2xl border-2 border-accent bg-white p-3">
          <button
            type="button"
            aria-expanded={showEsc}
            data-action="escalation"
            onClick={() => setShowEsc(!showEsc)}
            className="flex min-h-14 w-full items-center gap-2 text-xl font-bold text-ink"
          >
            <ScrollText size={28} aria-hidden="true" /> {t("slip_escalation")}
          </button>
          {showEsc && (
            <>
              <pre className="mt-2 max-h-80 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-paper p-2 font-sans text-xl">
                {escalation ?? t("slip_loading")}
              </pre>
              <div className="mt-2 grid grid-cols-2 gap-2">
                <button
                  type="button"
                  className={act}
                  disabled={!escalation}
                  onClick={() => {
                    if (!escalation) return;
                    navigator.clipboard?.writeText(escalation).then(() => setCopied(true), fail);
                  }}
                >
                  <Copy size={26} aria-hidden="true" /> {copied ? t("slip_copied") : t("slip_copy")}
                </button>
                <button
                  type="button"
                  className={act}
                  disabled={!escalation}
                  onClick={() => escalation && downloadBlob(new Blob([escalation], { type: "text/plain" }), `${fileBase}-letter.txt`)}
                >
                  <Download size={26} aria-hidden="true" /> {t("slip_download")}
                </button>
              </div>
            </>
          )}
        </section>
      )}

      <WhyPanel decision={r.decision} defaultOpen={conv.helper || demo.finished || conv.mode === "demo"} />

      <BigText prompt={r.prompt} />
      <TileGrid tiles={r.options} {...tiles} />
      {r.allow_voice && <MicButton />}
      <MicHints />
    </ScreenShell>
  );
}
