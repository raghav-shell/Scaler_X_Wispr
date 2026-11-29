import { useApp } from "../conversation/AppContext";
import { ProgressDots } from "../components/ProgressDots";
import { Prompted } from "./Prompted";

/** S4 Question n/3: progress, one question, 2–4 tiles ("Pata nahi" comes from the server). */
export function Question() {
  const { conv } = useApp();
  const p = conv.response?.progress;
  return <Prompted top={p ? <ProgressDots index={p.question_index} max={p.question_max} /> : null} />;
}
