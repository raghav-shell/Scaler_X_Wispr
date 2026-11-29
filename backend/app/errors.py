"""The single error shape `ErrorResponse` for every endpoint (docs/03 §3.1)."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.contracts import ErrorCode, ErrorDetail, ErrorResponse

_log = logging.getLogger("app.errors")

# Spoken message keys (prompts.yaml; dialogue-engineer adds the texts in Phase 1).
_PROMPT_KEYS: dict[str, str] = {
    "session_not_found": "session_lost",
    "stale_turn": "network_lost",
    "rate_limited": "rate_limited",
    "invalid_request": "network_lost",
    "internal": "network_lost",
}

ERROR_RESPONSES = {
    404: {"model": ErrorResponse, "description": "session_not_found"},
    409: {"model": ErrorResponse, "description": "stale_turn"},
    422: {"model": ErrorResponse, "description": "invalid_request"},
    429: {"model": ErrorResponse, "description": "rate_limited"},
    500: {"model": ErrorResponse, "description": "internal"},
}


class ApiError(Exception):
    def __init__(self, status: int, code: ErrorCode, prompt_key: str | None = None, retryable: bool = False):
        self.status = status
        self.code = code
        self.prompt_key = prompt_key or _PROMPT_KEYS[code]
        self.retryable = retryable


def error_json(status: int, code: ErrorCode, prompt_key: str | None = None, retryable: bool = False) -> JSONResponse:
    body = ErrorResponse(error=ErrorDetail(code=code, prompt_key=prompt_key or _PROMPT_KEYS[code], retryable=retryable))
    return JSONResponse(status_code=status, content=body.model_dump())


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_: Request, exc: ApiError) -> JSONResponse:
        return error_json(exc.status, exc.code, exc.prompt_key, exc.retryable)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, __: RequestValidationError) -> JSONResponse:
        # Do not echo the input back: it may contain sensitive text.
        return error_json(422, "invalid_request")

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        # Unknown /api route etc.: ErrorCode has no generic "not_found", so use invalid_request.
        if exc.status_code == 429:
            return error_json(429, "rate_limited", retryable=True)
        if exc.status_code < 500:
            return error_json(exc.status_code, "invalid_request")
        return error_json(500, "internal", retryable=True)

    @app.exception_handler(Exception)
    async def _unhandled(_: Request, exc: Exception) -> JSONResponse:
        _log.error("unhandled %s", type(exc).__name__)
        return error_json(500, "internal", retryable=True)
