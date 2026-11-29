"""Reads shared/brand.json — the ONLY place the product name lives (CLAUDE.md §3)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
BRAND_PATH = APP_DIR.parent.parent / "shared" / "brand.json"


@lru_cache(maxsize=1)
def load_brand() -> dict[str, str]:
    try:
        return json.loads(BRAND_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"productName": "App", "productNameHi": "App", "tagline": "", "taglineHi": ""}
