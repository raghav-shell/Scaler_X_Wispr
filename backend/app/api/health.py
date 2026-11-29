from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Depends

from app.api.deps import get_knowledge
from app.contracts import Health
from app.knowledge import knowledge_version as _kn_version

VERSION = "0.2.0"

router = APIRouter()


@lru_cache(maxsize=1)
def knowledge_version(data_dir: Path) -> str:
    """Kept for tests/test_knowledge.py; /api/health reports the loaded Knowledge.version."""
    return _kn_version(data_dir)


@router.get("/health", response_model=Health)
def health(kn=Depends(get_knowledge)) -> Health:
    return Health(ok=True, version=VERSION, knowledge_version=kn.version)
