"""Pre-rendered clip sequences for prompts (docs/03 §11, PHASE1_INTERFACES §2). Pure.

Key → clip path convention (voice-engineer's render_prompts.py uses the same rule;
import `clip_path_for_key`):
    frag.<group>.<id>          → frag/<group>/<id>.mp3          (scheme | since | tail)
    helper.frag.<group>.<id>   → frag/<group>/helper.<id>.mp3
    tile.<id>                  → tiles/<id>.mp3
    cause.<CAUSE_ID>.<field>   → causes/<CAUSE_ID>/<field>.mp3  (explain | office | ask | ask_slow)
    anything else <key>        → prompts/<key>.mp3              (e.g. prompts/q.others_affected.mp3)
A sequence is returned only if EVERY clip exists in `kn.audio_clips`; otherwise [] so the
client speaks the whole line with TTS. Clips are Hindi, so English sessions get [].
"""

from __future__ import annotations


def clip_path_for_key(key: str) -> str:
    parts = key.split(".")
    if parts[0] == "frag" and len(parts) >= 3:
        return f"frag/{parts[1]}/{'.'.join(parts[2:])}.mp3"
    if parts[0] == "helper" and len(parts) >= 4 and parts[1] == "frag":
        return f"frag/{parts[2]}/helper.{'.'.join(parts[3:])}.mp3"
    if parts[0] == "tile" and len(parts) >= 2:
        return f"tiles/{'.'.join(parts[1:])}.mp3"
    if parts[0] == "cause" and len(parts) == 3:
        return f"causes/{parts[1]}/{parts[2]}.mp3"
    return f"prompts/{key}.mp3"


def sequence(keys: list[str], kn, lang: str = "hi") -> list[str]:
    if lang != "hi" or not keys:
        return []
    clips = kn.audio_clips
    paths = [clip_path_for_key(k) for k in keys]
    if not clips or any(p not in clips for p in paths):
        return []
    return [f"/audio/{p}" for p in paths]


def tile_audio(tile_id: str, kn) -> str | None:
    p = clip_path_for_key(f"tile.{tile_id}")
    return f"/audio/{p}" if p in kn.audio_clips else None
