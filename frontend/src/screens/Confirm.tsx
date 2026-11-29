import { Prompted } from "./Prompted";

/** S3 Confirm: the summary sentence in a box + big Haan / Nahi. */
export function Confirm() {
  return <Prompted promptBox columns={1} big />;
}
