"""Load every YAML in backend/app/data once into a validated, frozen ``Knowledge``.

OWNER: knowledge-curator (docs/PHASE1_INTERFACES.md §1, docs/03 §13).
Pure file reads; no network. Raises ``KnowledgeError`` with the file and reason on bad data.
Cross-reference checks (ids exist, slots exist, ...) live in ``validate.py``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from .models import Cause, DocItem, Form, Helpline, Knowledge, LocalText, Outage, Source

APP_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = APP_DIR / "data"
REPO_ROOT = APP_DIR.parent.parent
BRAND_PATH = REPO_ROOT / "shared" / "brand.json"
AUDIO_MANIFEST_CANDIDATES = (
    REPO_ROOT / "frontend" / "public" / "audio" / "manifest.json",
    APP_DIR / "static" / "audio" / "manifest.json",
)

_UNSET: Any = object()


class KnowledgeError(ValueError):
    """Invalid or unreadable knowledge data."""


def knowledge_version(data_dir: Path = DATA_DIR) -> str:
    """Short sha256 over all data/*.yaml. Same algorithm as app/api/health.py."""
    files = sorted(Path(data_dir).glob("*.yaml"))
    if not files:
        return "none"
    h = hashlib.sha256()
    for f in files:
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def _read_yaml(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise KnowledgeError(f"{path.name}: YAML syntax error: {e}") from e
    return default if data is None else data


def _brand(path: Path = BRAND_PATH) -> dict[str, str]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"productName": "App", "productNameHi": "App"}


def _fill_brand(text: str, brand: dict[str, str], kn: bool = False) -> str:
    # str.replace, not str.format: other {placeholders} (e.g. {scheme_hi}) stay for the engine.
    if kn:   # Kannada text uses the Kannada name/tagline (DECISIONS #68), falling back to the others
        for key, kkey in (("productNameHi", "productNameKn"), ("productName", "productNameKn"),
                          ("taglineHi", "taglineKn"), ("tagline", "taglineKn")):
            if kkey in brand:
                text = text.replace("{" + key + "}", str(brand[kkey]))
    for key in ("productNameHi", "productName", "taglineHi", "tagline"):
        if key in brand:
            text = text.replace("{" + key + "}", str(brand[key]))
    return text


def _flatten_prompts(raw: dict, brand: dict[str, str], prefix: str = "") -> dict[str, LocalText]:
    """Leaves are ``{hi, en[, kn]}`` mappings; nested mappings become dotted keys (``tile.yes``).

    ``kn`` (Kannada, F19) is optional; brand placeholders are filled in it too (brand.json has no
    Kannada name today, so ``{productNameHi}``/``{productName}`` resolve to those values)."""
    out: dict[str, LocalText] = {}
    for key, val in raw.items():
        full = f"{prefix}{key}"
        if not isinstance(val, dict):
            raise KnowledgeError(f"prompts.yaml: '{full}' must be a mapping with hi/en")
        # a leaf has string texts; a group may itself use "hi"/"en"/"kn" as sub-keys (offer_lang.hi)
        if isinstance(val.get("hi"), str) or isinstance(val.get("en"), str):
            if not val.get("hi") or not val.get("en"):
                raise KnowledgeError(f"prompts.yaml: '{full}' needs both hi and en")
            kn_raw = val.get("kn")
            out[full] = LocalText(
                hi=_fill_brand(str(val["hi"]), brand),
                en=_fill_brand(str(val["en"]), brand),
                kn=_fill_brand(str(kn_raw), brand, kn=True) if kn_raw is not None else None,
            )
        else:
            out.update(_flatten_prompts(val, brand, prefix=f"{full}."))
    return out


def _audio_clips(manifest: Path | None) -> frozenset[str]:
    """Accepts a list of paths, ``{"clips": [...]}``, or a mapping path → metadata."""
    if manifest is None or not manifest.exists():
        return frozenset()
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise KnowledgeError(f"{manifest}: unreadable audio manifest: {e}") from e
    if isinstance(data, dict):
        data = data.get("clips", data.get("files", data))
    items: list[Any] = list(data.keys()) if isinstance(data, dict) else list(data or [])
    clips: set[str] = set()
    for item in items:
        if isinstance(item, dict):
            item = item.get("path") or item.get("file") or item.get("url")
        if not isinstance(item, str) or not item:
            continue
        p = item.lstrip("/")
        if p.startswith("audio/"):
            p = p[len("audio/"):]
        clips.add(p)
    return frozenset(clips)


def _keyed(raw: Any, fname: str, model: type, inject_id: bool = True) -> dict:
    if not isinstance(raw, dict):
        raise KnowledgeError(f"{fname}: expected a mapping of id → entry")
    out = {}
    for key, val in raw.items():
        if not isinstance(val, dict):
            raise KnowledgeError(f"{fname}: entry '{key}' must be a mapping")
        try:
            out[str(key)] = model(**({"id": str(key), **val} if inject_id else val))
        except ValidationError as e:
            raise KnowledgeError(f"{fname}: entry '{key}': {e}") from e
    return out


def load_knowledge(data_dir: Path = DATA_DIR, audio_manifest: Path | None = _UNSET, strict: bool = True) -> Knowledge:
    """Load and validate all knowledge. ``strict`` raises on cross-reference errors in curator-owned files."""
    data_dir = Path(data_dir)
    if audio_manifest is _UNSET:
        audio_manifest = next((p for p in AUDIO_MANIFEST_CANDIDATES if p.exists()), None)
    brand = _brand()

    causes_raw = _read_yaml(data_dir / "causes.yaml", {})
    if not isinstance(causes_raw, dict) or "causes" not in causes_raw:
        raise KnowledgeError("causes.yaml: missing top-level 'causes' list")
    docs = _keyed(causes_raw.get("DOCS", {}), "causes.yaml DOCS", DocItem)

    causes: list[Cause] = []
    seen: set[str] = set()
    for i, c in enumerate(causes_raw["causes"] or []):
        cid = c.get("id", f"#{i}") if isinstance(c, dict) else f"#{i}"
        try:
            cause = Cause(**c)
        except (ValidationError, TypeError) as e:
            raise KnowledgeError(f"causes.yaml: cause '{cid}': {e}") from e
        if cause.id in seen:
            raise KnowledgeError(f"causes.yaml: duplicate cause id '{cause.id}'")
        seen.add(cause.id)
        causes.append(cause)
    causes.sort(key=lambda c: (c.priority, c.id))

    helplines = _keyed(_read_yaml(data_dir / "helplines.yaml", {}), "helplines.yaml", Helpline)
    sources = _keyed(_read_yaml(data_dir / "sources.yaml", {}), "sources.yaml", Source)
    forms = _keyed(_read_yaml(data_dir / "forms.yaml", {}), "forms.yaml", Form)

    outages_raw = _read_yaml(data_dir / "outages.yaml", [])
    if not isinstance(outages_raw, list):
        raise KnowledgeError("outages.yaml: expected a list")
    outages: list[Outage] = []
    for i, o in enumerate(outages_raw):
        try:
            outages.append(Outage(**o))
        except (ValidationError, TypeError) as e:
            raise KnowledgeError(f"outages.yaml: entry #{i}: {e}") from e

    prompts_raw = _read_yaml(data_dir / "prompts.yaml", {})
    if not isinstance(prompts_raw, dict):
        raise KnowledgeError("prompts.yaml: expected a mapping")
    prompts = _flatten_prompts(prompts_raw, brand)

    lexicon = _read_yaml(data_dir / "lexicon.yaml", {})
    if not isinstance(lexicon, dict):
        raise KnowledgeError("lexicon.yaml: expected a mapping")
    demo_raw = _read_yaml(data_dir / "demo_scripts.yaml", [])
    if isinstance(demo_raw, dict):  # tolerate {scripts: [...]}
        demo_raw = demo_raw.get("scripts", demo_raw.get("demo_scripts", []))
    if not isinstance(demo_raw, list):
        raise KnowledgeError("demo_scripts.yaml: expected a list")

    kn = Knowledge(
        version=knowledge_version(data_dir),
        causes=causes,
        docs=docs,
        helplines=helplines,
        sources=sources,
        forms=forms,
        outages=outages,
        prompts=prompts,
        lexicon=lexicon,
        demo_scripts=demo_raw,
        audio_clips=_audio_clips(audio_manifest),
    )
    if strict:
        from .validate import knowledge_errors, validate  # local import: validate imports contracts

        errors = knowledge_errors(validate(kn))
        if errors:
            raise KnowledgeError("invalid knowledge data:\n" + "\n".join(str(e) for e in errors))
    return kn
