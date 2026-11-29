// Pure state machine for the VoiceController (docs/03 §6): idle → speaking → listening → processing → idle.
import type { VoiceState } from "./types";

export type VoiceEvent =
  | "play" // start speaking a prompt
  | "play_end" // playback finished or was stopped
  | "listen" // open the mic
  | "barge_in" // speech detected while speaking → playback stops, mic opens
  | "speech_end" // utterance ended; transcribing / handing over
  | "result" // a non-null result was delivered (stay in processing until the next action)
  | "nothing" // no speech / error → idle
  | "stop"; // user pressed stop / new screen

const TABLE: Record<VoiceState, Partial<Record<VoiceEvent, VoiceState>>> = {
  idle: { play: "speaking", listen: "listening", stop: "idle" },
  speaking: { play_end: "idle", barge_in: "listening", play: "speaking", listen: "listening", stop: "idle" },
  listening: { speech_end: "processing", nothing: "idle", stop: "idle", play: "speaking", listen: "listening" },
  processing: { result: "processing", nothing: "idle", play: "speaking", listen: "listening", stop: "idle", play_end: "idle" },
};

/** Returns the next state, or the same state if the event does not apply (ignored, never throws). */
export function nextVoiceState(state: VoiceState, event: VoiceEvent): VoiceState {
  return TABLE[state][event] ?? state;
}
