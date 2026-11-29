// The ONLY place a conversation screen is chosen: by `response.screen` (DECISIONS #25).
import type { Screen } from "../api/client";
import { useApp } from "./AppContext";
import { Consent } from "../screens/Consent";
import { Tell } from "../screens/Tell";
import { Choose } from "../screens/Choose";
import { Confirm } from "../screens/Confirm";
import { Question } from "../screens/Question";
import { StatusText } from "../screens/StatusText";
import { Explanation } from "../screens/Explanation";
import { Slip } from "../screens/Slip";
import { Info } from "../screens/Info";
import { Done } from "../screens/Done";

const SCREENS: Record<Screen, () => React.JSX.Element> = {
  consent: Consent,
  tell: Tell,
  choose: Choose,
  confirm: Confirm,
  question: Question,
  status_text: StatusText,
  explanation: Explanation,
  slip: Slip,
  info: Info,
  done: Done,
};

export function ScreenRouter() {
  const { conv } = useApp();
  const r = conv.response;
  if (!r) return <Consent />; // booting or server unreachable: consent shows loading / retry
  const C = SCREENS[r.screen] ?? Info;
  return <C key={`${r.screen}`} />;
}
