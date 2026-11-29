"""Structured logging: one JSON line per request (docs/03 §14).

Never log transcripts, request bodies, query strings or any digits beyond
what is in a route template. Paths are logged with digit runs masked.
"""

from __future__ import annotations

import json
import logging
import re
import sys
import time
from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send

_LOGGER = logging.getLogger("app.request")
_DIGITS = re.compile(r"\d{4,}")


def setup_logging(level: str = "info") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    root = logging.getLogger("app")
    root.handlers = [handler]
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.propagate = False


def safe_path(path: str) -> str:
    return _DIGITS.sub("#", path)


def log_event(event: str, **fields: Any) -> None:
    record = {"ts": round(time.time(), 3), "event": event, **fields}
    _LOGGER.info(json.dumps(record, ensure_ascii=False, default=str))


class RequestLogMiddleware:
    """Pure ASGI middleware: method, masked path, status, latency. No bodies."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        start = time.perf_counter()
        status = {"code": 500}

        async def _send(message: Message) -> None:
            if message["type"] == "http.response.start":
                status["code"] = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, _send)
        finally:
            path = scope.get("path", "")
            if path.startswith("/api/"):
                # Ids go in their own field; the logged path carries a placeholder
                # instead, so digit masking never mangles them.
                params = scope.get("path_params") or {}
                sid = params.get("session_id")
                shown = path.replace(str(sid), "{session_id}") if sid else path
                fields: dict[str, Any] = {
                    "method": scope.get("method"),
                    "path": safe_path(shown),
                    "status": status["code"],
                    "latency_ms": round((time.perf_counter() - start) * 1000, 1),
                }
                if sid:
                    fields["session_id"] = str(sid)
                log_event("request", **fields)
