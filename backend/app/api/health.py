from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter

from app.contracts import Health

VERSION = "0.1.0"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

router = APIRouter()


@lru_cache(maxsize=1)
def knowledge_version(data_dir: Path = DATA_DIR) -> str:
    files = sorted(data_dir.glob("*.yaml"))
    if not files:
        return "none"
    h = hashlib.sha256()
    for f in files:
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


@router.get("/health", response_model=Health)
def health() -> Health:
    return Health(ok=True, version=VERSION, knowledge_version=knowledge_version())
