import type { Tile } from "../api/client";
import { useApp } from "./AppContext";
import { textPrompt } from "./localPrompts";

/** Tile handlers: tap = answer; hold = hear the label (its clip if the server sent one). */
export function useTiles() {
  const { tapTile, voice, conv } = useApp();
  return {
    onSelect: tapTile,
    onHear: (tile: Tile) => void voice.say(textPrompt(`tile.${tile.id}`, tile.label_hi, tile.label_en, tile.audio_url, tile.label_kn)),
    disabled: conv.pending,
  };
}
