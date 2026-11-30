"""FastAPI app: /api/* routers + the built frontend (SPA) on one port (docs/03 §1, §7)."""

from __future__ import annotations

import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, Response

from app.api import demo, health, ocr, outcome, providers, session, turn
from app.api import stats as stats_api
from app.api.deps import EnginePort, load_engine
from app.api.limits import SESSIONS_PER_MIN, VOICE_PER_MIN, BodyLimitMiddleware, RateLimiter
from app.brand import load_brand
from app.config import Settings, load_settings
from app.errors import ERROR_RESPONSES, error_json, install_error_handlers
from app.observability import RequestLogMiddleware, setup_logging
from app.providers import build_llm_router
from app.providers.base import BreakerRegistry, LLMRouter
from app.store.sessions import SessionStore, SQLiteSessionStore, make_store, open_sqlite
from app.store.stats import StatsStore

APP_DIR = Path(__file__).resolve().parent
DEFAULT_STATIC_DIR = APP_DIR / "static"


def _missing_build_page() -> HTMLResponse:
    name = load_brand().get("productName", "App")
    html = (
        f"<!doctype html><html><head><meta charset='utf-8'><title>{name}</title></head>"
        f"<body><div id='root'><h1>{name}</h1><p>The frontend build is missing. "
        "Run <code>cd frontend &amp;&amp; npm run build</code> and copy <code>dist/</code> "
        "to <code>backend/app/static/</code>, or use <code>docker compose up --build</code>. "
        "The API is up at <a href='/api/health'>/api/health</a>.</p></div></body></html>"
    )
    return HTMLResponse(html, status_code=200)


def _mount_spa(app: FastAPI, static_dir: Path) -> None:
    root = static_dir.resolve()

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa(full_path: str, request: Request) -> Response:
        if full_path == "api" or full_path.startswith("api/"):
            return error_json(404, "invalid_request")
        index = root / "index.html"
        if full_path:
            candidate = (root / full_path).resolve()
            if candidate.is_relative_to(root) and candidate.is_file():
                return FileResponse(candidate)
            # A missing file with an extension (asset) is a 404, not the SPA shell.
            if "." in full_path.rsplit("/", 1)[-1]:
                return Response(status_code=404)
        if index.is_file():
            return FileResponse(index, headers={"Cache-Control": "no-cache"})
        return _missing_build_page()


# Routers other agents own (PHASE1_INTERFACES §3). Included when the module exists;
# a module that exists but fails to import is a real bug and raises.
OPTIONAL_ROUTERS = ("app.api.slip", "app.api.stt", "app.api.tts")


def _include_optional_routers(api: APIRouter) -> None:
    import importlib
    import importlib.util

    for name in OPTIONAL_ROUTERS:
        if importlib.util.find_spec(name) is None:
            continue
        module = importlib.import_module(name)
        router = getattr(module, "router", None)
        if router is not None:
            api.include_router(router)


def _load_knowledge() -> Any:
    """Load and validate data/*.yaml once. Invalid data raises, so startup fails loudly.
    No key, model or network is involved."""
    from app.knowledge import load_knowledge

    return load_knowledge()


def create_app(
    settings: Settings | None = None,
    static_dir: Path | None = None,
    store: SessionStore | None = None,
    knowledge: Any | None = None,
    engine: EnginePort | None = None,
    llm: LLMRouter | None = None,
    stats: StatsStore | None = None,
    clock: Callable[[], datetime] | None = None,
) -> FastAPI:
    settings = settings or load_settings()
    setup_logging(settings.log_level)
    app = FastAPI(
        title=load_brand().get("productName", "App") + " API",
        version=health.VERSION,
        docs_url="/api/docs" if settings.debug else None,
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.state.settings = settings
    app.state.knowledge = knowledge if knowledge is not None else _load_knowledge()
    app.state.demo_infos = demo.demo_infos(app.state.knowledge)
    app.state.engine = engine if engine is not None else load_engine()
    app.state.clock = clock or (lambda: datetime.now(timezone.utc))
    conn = stats_conn = None
    if settings.session_db and store is None:
        try:  # two connections (sessions, stats), each with its own mutex; WAL lets them share the file
            conn = open_sqlite(settings.session_db)
            stats_conn = open_sqlite(settings.session_db)
        except (sqlite3.Error, OSError) as exc:
            conn = stats_conn = None
            logging.getLogger("app.startup").warning(
                '{"event":"session_db_unusable","error":"%s"}', type(exc).__name__)
    app.state.store = store or make_store(settings.session_ttl_hours, settings.session_db if conn else None,
                                          conn, clock=app.state.clock)
    persistent = isinstance(app.state.store, SQLiteSessionStore) and stats_conn is not None
    app.state.stats = stats or StatsStore(stats_conn if persistent else None)
    app.state.breakers = BreakerRegistry()
    app.state.llm = llm or build_llm_router(settings, app.state.breakers)
    app.state.turn_limiter = RateLimiter()
    app.state.voice_limiter = RateLimiter(VOICE_PER_MIN)
    app.state.session_limiter = RateLimiter(SESSIONS_PER_MIN)

    install_error_handlers(app)
    app.add_middleware(RequestLogMiddleware)
    app.add_middleware(BodyLimitMiddleware)

    api = APIRouter(prefix="/api", responses=ERROR_RESPONSES)
    api.include_router(health.router)
    api.include_router(providers.router)
    api.include_router(session.router)
    api.include_router(turn.router)
    api.include_router(demo.router)
    api.include_router(outcome.router)
    api.include_router(stats_api.router)
    api.include_router(ocr.router)
    if settings.debug:
        api.include_router(session.debug_router)
    _include_optional_routers(api)
    app.include_router(api)

    _mount_spa(app, static_dir or DEFAULT_STATIC_DIR)
    _publish_all_contract_models(app)
    return app


# Every API model in contracts.py, published in OpenAPI even before its route exists,
# so frontend/src/api/types.gen.ts carries the full contract from Phase 0.
_EXTRA_MODELS = (
    "TurnRequest", "TtsRequest", "OutcomeRequest", "SttResult", "Stats", "StatsBucket",
    "DemoScriptInfo", "Slots", "Health", "Providers", "ErrorResponse",
)


def _publish_all_contract_models(app: FastAPI) -> None:
    from pydantic.json_schema import models_json_schema

    from app import contracts

    def custom_openapi() -> dict:
        if app.openapi_schema:
            return app.openapi_schema
        from fastapi.openapi.utils import get_openapi

        schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
        models = [(getattr(contracts, n), "validation") for n in _EXTRA_MODELS]
        _, defs = models_json_schema(models, ref_template="#/components/schemas/{model}")
        comps = schema.setdefault("components", {}).setdefault("schemas", {})
        for name, sub in defs.get("$defs", {}).items():
            comps.setdefault(name, sub)
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi  # type: ignore[method-assign]


app = create_app()
