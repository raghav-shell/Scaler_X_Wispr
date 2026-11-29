"""Loads backend/app/data/prompts.yaml and fills brand placeholders.

# PHASE-0 helper: knowledge/loader.py (knowledge-curator) supersedes this in Phase 1.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from app.brand import load_brand

PROMPTS_PATH = Path(__file__).resolve().parent / "data" / "prompts.yaml"


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:  # leave unknown {placeholders} intact
        return "{" + key + "}"


@lru_cache(maxsize=1)
def load_prompts() -> dict[str, dict[str, str]]:
    raw = yaml.safe_load(PROMPTS_PATH.read_text(encoding="utf-8")) or {}
    fill = _SafeDict(load_brand())
    return {
        key: {lang: str(text).format_map(fill) for lang, text in (val or {}).items()}
        for key, val in raw.items()
    }
