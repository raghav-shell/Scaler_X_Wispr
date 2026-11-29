// Public entry of the voice layer. Import from "../voice" (this file), not from the modules.
import type { CreateVoiceControllerOptions, VoiceControllerExt } from "./types";
import { createVoiceControllerImpl } from "./VoiceController";

export * from "./types";
export { chooseInputMode } from "./capabilities";
export { VOICE } from "./config";

/** createVoiceController({ lang, demo? }) → VoiceControllerExt (a superset of the binding VoiceController). */
export function createVoiceController(opts: CreateVoiceControllerOptions): VoiceControllerExt {
  return createVoiceControllerImpl(opts);
}
