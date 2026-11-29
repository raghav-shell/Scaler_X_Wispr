"""FastAPI dependencies shared by every router (docs/PHASE1_INTERFACES §3).

Routers stay thin: they read the store, knowledge and settings from `app.state`
through these functions, so tests can build an app with fakes.

    from fastapi import Depends
    from app.api.deps import get_knowledge, get_settings, get_store

    @router.get("/case/{session_id}/slip.pdf")
    def slip(session_id: str, store=Depends(get_store), kn=Depends(get_knowledge)): ...
"""

from __future__ import annotations

import importlib
import importlib.util
from dataclasses import dataclass
from typing import Any, Callable

from fastapi import Request

from app.config import Settings
from app.errors import ApiError
from app.store.sessions import SessionStore


def get_store(request: Request) -> SessionStore:
    return request.app.state.store


def get_knowledge(request: Request) -> Any:
    """The validated `app.knowledge.Knowledge` loaded once at startup."""
    kn = getattr(request.app.state, "knowledge", None)
    if kn is None:
        raise ApiError(500, "internal", retryable=False)
    return kn


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_stats(request: Request) -> Any:
    """The aggregate `app.store.stats.StatsStore`."""
    return request.app.state.stats


def get_llm(request: Request) -> Any:
    """The `app.providers.base.LLMRouter` (selected from env; never probed at startup)."""
    return request.app.state.llm


# ───────────────────────────── engine port ─────────────────────────────

@dataclass(frozen=True)
class EnginePort:
    """The engine functions the routers call (PHASE1_INTERFACES §2).

    Real ones come from `app.engine`; tests inject fakes via create_app(engine=...).
    """

    start: Callable[..., Any]
    step: Callable[..., Any]
    redact: Callable[[str], tuple[str, bool]] | None = None
    build_llm_request: Callable[..., Any] | None = None   # optional engine/extract_llm.py hook


def load_engine() -> EnginePort | None:
    """Import the engine if it exists. A module that exists but fails to import raises."""
    if importlib.util.find_spec("app.engine.state_machine") is None:
        return None
    sm = importlib.import_module("app.engine.state_machine")
    redact = None
    if importlib.util.find_spec("app.engine.redact") is not None:
        redact = getattr(importlib.import_module("app.engine.redact"), "redact", None)
    build = None
    if importlib.util.find_spec("app.engine.extract_llm") is not None:
        build = getattr(importlib.import_module("app.engine.extract_llm"), "build_llm_request", None)
    return EnginePort(start=sm.start, step=sm.step, redact=redact, build_llm_request=build)


def get_engine(request: Request) -> EnginePort:
    engine = getattr(request.app.state, "engine", None)
    if engine is None:
        raise ApiError(500, "internal", retryable=False)
    return engine
