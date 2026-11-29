import { useState } from "react";
import { Keyboard, Send } from "lucide-react";
import { useT } from "../i18n";

/** Typing for helpers only (allow_typing). The beneficiary path never requires it. */
export function TypeBox({
  onSend,
  label,
  multiline,
  disabled,
}: {
  onSend: (text: string) => void;
  label?: string;
  multiline?: boolean;
  disabled?: boolean;
}) {
  const t = useT();
  const [text, setText] = useState("");
  const submit = () => {
    const v = text.trim();
    if (!v) return;
    onSend(v);
    setText("");
  };
  const cls = "w-full min-w-0 rounded-xl border-2 border-brand/40 bg-white p-3 text-xl text-ink";
  return (
    <form
      className="flex flex-col gap-2"
      onSubmit={(e) => {
        e.preventDefault();
        submit();
      }}
    >
      <label className="flex items-center gap-2 text-xl font-bold" htmlFor="typebox">
        <Keyboard size={26} aria-hidden="true" /> {label ?? t("type_label")}
      </label>
      {multiline ? (
        <textarea id="typebox" rows={3} className={cls} value={text} onChange={(e) => setText(e.target.value)} placeholder={t("type_placeholder")} />
      ) : (
        <input id="typebox" className={`${cls} min-h-14`} value={text} onChange={(e) => setText(e.target.value)} placeholder={t("type_placeholder")} autoComplete="off" />
      )}
      <button
        type="submit"
        disabled={disabled || !text.trim()}
        className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-brand px-4 text-xl font-bold text-white disabled:opacity-50"
      >
        <Send size={24} aria-hidden="true" /> {t("send")}
      </button>
    </form>
  );
}
