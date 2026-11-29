#!/usr/bin/env python3
"""Pre-render every fixed spoken line to MP3 with Sarvam Bulbul (docs/03 §11, DECISIONS #28, #35).

Dev-time only. Needs SARVAM_API_KEY to render; `--dry-run` and `--check` work without one.
Nothing here runs at build or startup: the committed MP3s + manifest are plain static files.

What it renders (one female voice per language; Hindi always, Kannada for F19 / DECISIONS #65–#66):
  prompts.yaml key K              → frontend/public/audio/prompts/K.mp3
  frontend i18n hi.json say_K     → frontend/public/audio/prompts/K.mp3   (lines the client speaks)
  prompts.yaml key tile.X         → frontend/public/audio/tiles/X.mp3
  prompts.yaml key frag.KIND.X    → frontend/public/audio/frag/KIND/X.mp3   (confirm fragments)
  prompts.yaml key helper.frag.K.X → frontend/public/audio/frag/K/helper.X.mp3
  (the rule is app.engine.audio.clip_path_for_key, imported, so engine and clips always agree)
  causes.yaml cause C             → frontend/public/audio/causes/C/{explain,office,ask,ask_slow}.mp3
Lines that still contain a {placeholder} are dynamic and are skipped (TTS fallback at runtime).
Kannada: prompts.yaml `kn:` values, i18n kn.json `say_*`, causes `<field>_kn` (or `<field>.kn`),
rendered with the Kannada speaker to the language-segmented path the engine gives for lang="kn"
(clip_path_for_key(key, lang="kn")). If the engine has no language parameter yet, Kannada lines
are listed as skipped, never written to a Hindi path.

The manifest (frontend/public/audio/manifest.json) lists ONLY clips that exist on disk:
  {"version": 1, "voice": {...}, "clips": {"prompts/greet.mp3": {"key": "greet", "text_hash": "…",
   "slow": false, "bytes": 12345}}}
`text_hash` = sha256 of (text, lang, model, speaker, pace), so a changed text or voice marks the
clip stale. app.knowledge.loader reads the keys of "clips" into Knowledge.audio_clips.

Usage:
  python scripts/render_prompts.py --dry-run           # list what would be rendered (no key needed)
  python scripts/render_prompts.py --check             # exit 1 if any clip is missing or stale
  SARVAM_API_KEY=… python scripts/render_prompts.py    # render new/stale clips only
  … --only causes/ --force --limit 5 --lang kn
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
import time
import inspect
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
DATA_DIR = BACKEND / "app" / "data"
DEFAULT_OUT = ROOT / "frontend" / "public" / "audio"
BRAND = ROOT / "shared" / "brand.json"
I18N_HI = ROOT / "frontend" / "src" / "i18n" / "hi.json"   # client-side lines: say_<key> → prompts/<key>.mp3
I18N_KN = ROOT / "frontend" / "src" / "i18n" / "kn.json"   # same for Kannada sessions (may not exist yet)
LANGS = ("hi", "kn")                                        # languages with pre-rendered clips
LANG_CODES = {"hi": "hi-IN", "kn": "kn-IN"}
MANIFEST_VERSION = 1
PRICE_INR_PER_1K_CHARS = 2.0          # Bulbul v4 Flash, docs/reference/sarvam_api.md §d
REQUEST_GAP_S = 1.1                   # stay under 60 req/min
_PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_]*\}")
_SAFE_SEGMENT = re.compile(r"^[A-Za-z0-9_.-]+$")
CAUSE_FIELDS = ("explain", "office", "ask")

sys.path.insert(0, str(BACKEND))
from app.providers.tts_base import PACE_NORMAL, PACE_SLOW  # noqa: E402
from app.providers.tts_sarvam import SARVAM_TTS_MODEL, SARVAM_TTS_SPEAKER, speaker_for  # noqa: E402


@dataclass(frozen=True)
class Job:
    rel: str            # path under audio/, e.g. "prompts/greet.mp3"
    key: str            # where the text came from, e.g. "greet" or "cause.X.ask_slow"
    text: str
    slow: bool = False
    lang: str = "hi"

    @property
    def pace(self) -> float:
        return PACE_SLOW if self.slow else PACE_NORMAL

    def text_hash(self, model: str = SARVAM_TTS_MODEL, speaker: str | None = None) -> str:
        speaker = speaker or speaker_for(self.lang)
        blob = json.dumps({"text": self.text, "lang": self.lang, "model": model,
                           "speaker": speaker, "pace": self.pace}, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── reading the texts ─────────────────────────────

def _brand() -> dict[str, str]:
    try:
        return json.loads(BRAND.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _fill_brand(text: str, brand: dict[str, str]) -> str:
    for k in ("productNameHi", "productName", "taglineHi", "tagline"):
        if k in brand:
            text = text.replace("{" + k + "}", str(brand[k]))
    return text


def _flatten(raw: Any, prefix: str = "", lang: str = "hi") -> dict[str, str]:
    """prompts.yaml leaves are {hi, en[, kn]}; nested mappings become dotted keys (same rule as the loader)."""
    out: dict[str, str] = {}
    if not isinstance(raw, dict):
        return out
    for key, val in raw.items():
        if isinstance(key, bool):
            # YAML 1.1 reads an unquoted yes/no/on/off key as a boolean: quote it in prompts.yaml.
            print(f"  warn  prompts.yaml key under '{prefix}' parsed as {key}: quote it ('yes'/'no')",
                  file=sys.stderr)
            continue
        full = f"{prefix}{key}"
        if isinstance(val, dict) and ("hi" in val or "en" in val or "kn" in val):
            if isinstance(val.get(lang), str) and val[lang].strip():
                out[full] = val[lang]
        elif isinstance(val, dict):
            out.update(_flatten(val, prefix=f"{full}.", lang=lang))
    return out


def read_prompts(data_dir: Path, lang: str = "hi") -> dict[str, str]:
    import yaml
    path = data_dir / "prompts.yaml"
    if not path.exists():
        return {}
    brand = _brand()
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {k: _fill_brand(v, brand) for k, v in _flatten(raw, lang=lang).items()}


def read_client_lines(path: Path = I18N_HI) -> dict[str, str]:
    """Lines the frontend speaks itself (frontend/src/conversation/localPrompts.ts): `say_<key>`."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    brand = _brand()
    return {k[len("say_"):]: _fill_brand(v, brand) for k, v in data.items()
            if isinstance(k, str) and k.startswith("say_") and isinstance(v, str) and v.strip()}


def _cause_text(c: dict, field: str, lang: str = "hi") -> str | None:
    val = c.get(f"{field}_{lang}")
    if val is None and isinstance(c.get(field), dict):
        val = c[field].get(lang)
    return val.strip() if isinstance(val, str) and val.strip() else None


def read_causes(data_dir: Path) -> list[dict]:
    import yaml
    path = data_dir / "causes.yaml"
    if not path.exists():
        return []
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    causes = raw.get("causes") if isinstance(raw, dict) else None
    return [c for c in (causes or []) if isinstance(c, dict) and isinstance(c.get("id"), str)]


def _engine_has_lang() -> bool:
    try:
        from app.engine.audio import clip_path_for_key
        return "lang" in inspect.signature(clip_path_for_key).parameters
    except (ImportError, TypeError, ValueError):
        return False


def clip_path_for_prompt(key: str, lang: str = "hi") -> str | None:
    """Same rule as the engine (app.engine.audio.clip_path_for_key), so every rendered clip is
    one the engine can reference. None if the key is unsafe as a file name, or if lang is not
    Hindi and the engine has no language-segmented paths (never guess a path here)."""
    parts = key.split(".")
    if not all(_SAFE_SEGMENT.match(p) for p in parts):
        return None
    try:
        from app.engine.audio import clip_path_for_key
    except ImportError:  # engine not present: same convention, kept in sync by test
        return _clip_path_fallback(key) if lang == "hi" else None
    if _engine_has_lang():
        return clip_path_for_key(key, lang=lang)
    return clip_path_for_key(key) if lang == "hi" else None


def _clip_path_fallback(key: str) -> str:
    parts = key.split(".")
    if parts[0] == "frag" and len(parts) >= 3:
        return f"frag/{parts[1]}/" + ".".join(parts[2:]) + ".mp3"
    if parts[0] == "helper" and len(parts) >= 4 and parts[1] == "frag":
        return f"frag/{parts[2]}/helper." + ".".join(parts[3:]) + ".mp3"
    if parts[0] == "tile" and len(parts) >= 2:
        return "tiles/" + ".".join(parts[1:]) + ".mp3"
    if parts[0] == "cause" and len(parts) == 3:
        return f"causes/{parts[1]}/{parts[2]}.mp3"
    return f"prompts/{key}.mp3"


def build_jobs(data_dir: Path = DATA_DIR, i18n_hi: Path | None = I18N_HI,
               langs: tuple[str, ...] = LANGS, i18n_kn: Path | None = I18N_KN,
               ) -> tuple[list[Job], list[tuple[str, str]]]:
    """Returns (jobs, skipped[(key, reason)]). Deterministic order (Hindi first, then Kannada).
    prompts.yaml wins over a client line with the same key (same clip path).
    Passing i18n_hi=None skips the client lines of every language."""
    jobs: list[Job] = []
    skipped: list[tuple[str, str]] = []
    causes = read_causes(data_dir)
    for lang in langs:
        tag = "" if lang == "hi" else f"[{lang}] "
        client = i18n_hi if lang == "hi" else (i18n_kn if i18n_hi is not None else None)
        texts = dict(sorted(read_client_lines(client).items())) if client else {}
        texts.update(read_prompts(data_dir, lang))
        for key, text in sorted(texts.items()):
            if _PLACEHOLDER.search(text):
                skipped.append((tag + key, "dynamic placeholder"))
                continue
            rel = clip_path_for_prompt(key, lang)
            if rel is None:
                skipped.append((tag + key, "unsafe key for a file name" if lang == "hi"
                                else "engine has no language-segmented clip path yet"))
                continue
            jobs.append(Job(rel=rel, key=key, text=text.strip(), lang=lang))
        for c in causes:
            cid = c["id"]
            if not _SAFE_SEGMENT.match(cid) or "." in cid:
                if lang == "hi":
                    skipped.append((cid, "unsafe cause id"))
                continue
            for field in CAUSE_FIELDS:
                text = _cause_text(c, field, lang)
                key = f"cause.{cid}.{field}"
                if not text:
                    skipped.append((tag + key, f"no {'Hindi' if lang == 'hi' else lang} text"))
                    continue
                variants = [(key, False)] + ([(f"cause.{cid}.ask_slow", True)] if field == "ask" else [])
                for k, slow in variants:
                    rel = clip_path_for_prompt(k, lang)
                    if rel is None:
                        skipped.append((tag + k, "engine has no language-segmented clip path yet"))
                        continue
                    jobs.append(Job(rel=rel, key=k, text=text, slow=slow, lang=lang))
    seen: set[str] = set()
    unique: list[Job] = []
    for j in jobs:
        if j.rel in seen:
            skipped.append((j.key, f"duplicate path {j.rel}"))
            continue
        seen.add(j.rel)
        unique.append(j)
    return unique, skipped


# ───────────────────────────── manifest ─────────────────────────────

def load_manifest(out_dir: Path) -> dict[str, Any]:
    path = out_dir / "manifest.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("clips"), dict):
            return data
    except (OSError, ValueError):
        pass
    return {"version": MANIFEST_VERSION, "clips": {}}


def write_manifest(out_dir: Path, clips: dict[str, dict]) -> Path:
    """Only clips whose file exists are listed (otherwise the engine would emit 404 URLs)."""
    existing = {rel: meta for rel, meta in sorted(clips.items()) if (out_dir / rel).is_file()}
    data = {
        "version": MANIFEST_VERSION,
        "voice": {"model": SARVAM_TTS_MODEL, "speaker": SARVAM_TTS_SPEAKER,
                  "pace": PACE_NORMAL, "pace_slow": PACE_SLOW, "lang": "hi-IN",
                  "speakers": {LANG_CODES[lg]: speaker_for(lg) for lg in LANGS}},
        "clips": existing,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "manifest.json"
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path


def classify(jobs: list[Job], out_dir: Path, manifest: dict[str, Any], force: bool = False) -> dict[str, list[Job]]:
    clips = manifest.get("clips", {})
    groups: dict[str, list[Job]] = {"new": [], "stale": [], "ok": []}
    for j in jobs:
        meta = clips.get(j.rel)
        on_disk = (out_dir / j.rel).is_file()
        if not on_disk or meta is None:
            groups["new"].append(j)
        elif force or meta.get("text_hash") != j.text_hash():
            groups["stale"].append(j)
        else:
            groups["ok"].append(j)
    return groups


# ───────────────────────────── rendering ─────────────────────────────

async def render(jobs: list[Job], out_dir: Path, manifest: dict[str, Any], tts: Any,
                 gap_s: float = REQUEST_GAP_S) -> tuple[int, list[str]]:
    clips: dict[str, dict] = dict(manifest.get("clips", {}))
    done, failed = 0, []
    for i, j in enumerate(jobs):
        if i:
            await asyncio.sleep(gap_s)
        try:
            audio = await tts.synthesize(j.text, j.lang, j.slow)
        except Exception as exc:  # one bad line must not stop the batch
            failed.append(f"{j.rel}: {type(exc).__name__}: {str(exc)[:80]}")
            continue
        dst = out_dir / j.rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(audio)
        clips[j.rel] = {"key": j.key, "lang": j.lang, "text_hash": j.text_hash(), "slow": j.slow,
                        "bytes": len(audio)}
        write_manifest(out_dir, clips)          # durable after every clip
        done += 1
        print(f"  [{i + 1}/{len(jobs)}] {j.rel} ({len(audio)} B)")
    write_manifest(out_dir, clips)
    return done, failed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="list what would be rendered; write nothing")
    ap.add_argument("--check", action="store_true", help="exit 1 if any clip is missing or stale")
    ap.add_argument("--force", action="store_true", help="re-render even up-to-date clips")
    ap.add_argument("--only", default="", help="only paths starting with this prefix, e.g. causes/")
    ap.add_argument("--limit", type=int, default=0, help="render at most N clips")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--data", type=Path, default=DATA_DIR)
    ap.add_argument("--i18n", type=Path, default=I18N_HI, help="frontend hi.json (say_* client lines)")
    ap.add_argument("--i18n-kn", type=Path, default=I18N_KN, help="frontend kn.json (Kannada say_* lines)")
    ap.add_argument("--no-client-lines", action="store_true", help="skip the frontend say_* lines")
    ap.add_argument("--lang", choices=("all",) + LANGS, default="all", help="render one language only")
    args = ap.parse_args(argv)

    langs = LANGS if args.lang == "all" else (args.lang,)
    jobs, skipped = build_jobs(args.data, None if args.no_client_lines else args.i18n, langs, args.i18n_kn)
    if args.only:
        jobs = [j for j in jobs if j.rel.startswith(args.only)]
    manifest = load_manifest(args.out)
    groups = classify(jobs, args.out, manifest, args.force)
    todo = groups["new"] + groups["stale"]
    if args.limit:
        todo = todo[: args.limit]
    chars = sum(len(j.text) for j in todo)

    print(f"clips: {len(jobs)} total · {len(groups['ok'])} up to date · {len(groups['new'])} new · "
          f"{len(groups['stale'])} stale · {len(skipped)} skipped")
    print(f"to render: {len(todo)} clips, {chars} chars ≈ ₹{chars / 1000 * PRICE_INR_PER_1K_CHARS:.2f} "
          f"({SARVAM_TTS_MODEL}; " + ", ".join(f"{lg}: {speaker_for(lg)}" for lg in langs) + ")")
    by_lang = {lg: sum(1 for j in jobs if j.lang == lg) for lg in langs}
    print("per language: " + " · ".join(f"{lg} {n}" for lg, n in by_lang.items()))

    if args.dry_run or args.check:
        for j in todo:
            state = "stale" if j in groups["stale"] else "new"
            print(f"  {state:5} {j.lang} {j.rel:55} {j.key}  [{j.text_hash()}]" + ("  slow" if j.slow else ""))
        for key, reason in skipped:
            print(f"  skip  {key:55} {reason}")
        if args.check:
            return 1 if todo else 0
        return 0

    if not todo:
        write_manifest(args.out, manifest.get("clips", {}))
        print("nothing to render")
        return 0
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        print("SARVAM_API_KEY not set — nothing rendered (use --dry-run to preview).", file=sys.stderr)
        return 2
    from app.providers.tts_sarvam import SarvamTTS
    started = time.time()
    done, failed = asyncio.run(render(todo, args.out, manifest, SarvamTTS(key, timeout_s=15.0)))
    print(f"rendered {done}/{len(todo)} in {time.time() - started:.0f}s → {args.out / 'manifest.json'}")
    for f in failed:
        print(f"  FAILED {f}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
