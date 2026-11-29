"""Pre-rendered clip sequences for prompts (docs/03 §11, PHASE1_INTERFACES §2). Pure.

Key → clip path convention (voice-engineer's render_prompts.py and /api/tts use the same rule;
import `clip_path_for_key`):
    frag.<group>.<id>          → frag/<group>/<id>.mp3          (scheme | since | tail)
    helper.frag.<group>.<id>   → frag/<group>/helper.<id>.mp3
    tile.<id>                  → tiles/<id>.mp3
    cause.<CAUSE_ID>.<field>   → causes/<CAUSE_ID>/<field>.mp3  (explain | office | ask | ask_slow)
    anything else <key>        → prompts/<key>.mp3              (e.g. prompts/q.others_affected.mp3)
Hindi paths are exactly the above. Other pre-rendered languages (Kannada, F19 / DECISIONS #66)
insert a language segment after the top folder:
    prompts/kn/<key>.mp3, tiles/kn/<id>.mp3, frag/kn/<group>/<id>.mp3, causes/kn/<ID>/<field>.mp3
A sequence is returned only if EVERY clip exists in `kn.audio_clips`; otherwise [] so the
client speaks the whole line with TTS. English sessions get [] (no English clips).
"""

from __future__ import annotations

CLIP_LANGS = ("hi", "kn")


def clip_path_for_key(key: str, lang: str = "hi") -> str:
    parts = key.split(".")
    if parts[0] == "frag" and len(parts) >= 3:
        top, rest = "frag", f"{parts[1]}/{'.'.join(parts[2:])}.mp3"
    elif parts[0] == "helper" and len(parts) >= 4 and parts[1] == "frag":
        top, rest = "frag", f"{parts[2]}/helper.{'.'.join(parts[3:])}.mp3"
    elif parts[0] == "tile" and len(parts) >= 2:
        top, rest = "tiles", f"{'.'.join(parts[1:])}.mp3"
    elif parts[0] == "cause" and len(parts) == 3:
        top, rest = "causes", f"{parts[1]}/{parts[2]}.mp3"
    else:
        top, rest = "prompts", f"{key}.mp3"
    return f"{top}/{rest}" if lang == "hi" else f"{top}/{lang}/{rest}"


def sequence(keys: list[str], kn, lang: str = "hi") -> list[str]:
    if lang not in CLIP_LANGS or not keys:
        return []
    clips = kn.audio_clips
    paths = [clip_path_for_key(k, lang=lang) for k in keys]
    if not clips or any(p not in clips for p in paths):
        return []
    return [f"/audio/{p}" for p in paths]


def tile_audio(tile_id: str, kn, lang: str = "hi") -> str | None:
    """Tile label clip; kn sessions get the Kannada clip, every other session the Hindi one."""
    p = clip_path_for_key(f"tile.{tile_id}", lang="kn" if lang == "kn" else "hi")
    return f"/audio/{p}" if p in kn.audio_clips else None
