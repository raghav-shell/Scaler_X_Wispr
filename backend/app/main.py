"""FastAPI app: /api/* routers + the built frontend (SPA) on one port (docs/03 §1, §7)."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, Response

from app.api import health, providers, session
from app.brand import load_brand
from app.config import Settings, load_settings
from app.errors import ERROR_RESPONSES, error_json, install_error_handlers
from app.observability import RequestLogMiddleware, setup_logging
from app.store.sessions import SessionStore, make_store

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


def create_app(
    settings: Settings | None = None,
    static_dir: Path | None = None,
    store: SessionStore | None = None,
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
    app.state.store = store or make_store(settings.session_ttl_hours, settings.session_db)

    install_error_handlers(app)
    app.add_middleware(RequestLogMiddleware)

    api = APIRouter(prefix="/api", responses=ERROR_RESPONSES)
    api.include_router(health.router)
    api.include_router(providers.router)
    api.include_router(session.router)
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
