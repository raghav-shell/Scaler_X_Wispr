"""Request limits (docs/03 §12): per-IP token bucket and body-size caps.

- 60 turns/min per IP (burst 60, refill 1/s) on POST /api/turn.
- Bodies ≤ 64 KB, except POST /api/stt (audio) ≤ 2 MB. Counted on the streamed
  bytes, not only Content-Length, so a lying header can't bypass it.
Both answer with the single ErrorResponse shape (written here directly, since
exception handlers don't run inside ASGI middleware).
"""

from __future__ import annotations

import json
import threading
import time
from typing import Callable

from fastapi import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.errors import ApiError, _PROMPT_KEYS

MAX_BODY = 64 * 1024
MAX_AUDIO_BODY = 2 * 1024 * 1024 + 64 * 1024  # 2 MB audio + multipart overhead
AUDIO_PATHS = ("/api/stt", "/api/ocr")  # audio / image uploads
TURNS_PER_MIN = 60


class RateLimiter:
    def __init__(self, per_minute: int = TURNS_PER_MIN, clock: Callable[[], float] = time.monotonic) -> None:
        self.capacity = float(per_minute)
        self.rate = per_minute / 60.0
        self._clock = clock
        self._buckets: dict[str, tuple[float, float]] = {}
        self._mutex = threading.Lock()
        self._checks = 0

    def allow(self, key: str) -> bool:
        now = self._clock()
        with self._mutex:
            tokens, last = self._buckets.get(key, (self.capacity, now))
            tokens = min(self.capacity, tokens + (now - last) * self.rate)
            ok = tokens >= 1.0
            self._buckets[key] = (tokens - 1.0 if ok else tokens, now)
            self._checks += 1
            if self._checks % 500 == 0:
                self._prune(now)
            return ok

    def _prune(self, now: float) -> None:
        full_after = self.capacity / self.rate
        for k in [k for k, (_, last) in self._buckets.items() if now - last > full_after]:
            self._buckets.pop(k, None)


def client_ip(request: Request) -> str:
    settings = request.app.state.settings
    if settings.trust_proxy:
        fwd = request.headers.get("x-forwarded-for", "")
        if fwd:
            # The rightmost entry is the one our own proxy appended; earlier ones are client-supplied.
            return fwd.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


def turn_rate_limit(request: Request) -> None:
    """FastAPI dependency: 429 rate_limited when the caller's bucket is empty."""
    if not request.app.state.turn_limiter.allow(client_ip(request)):
        stats = getattr(request.app.state, "stats", None)
        if stats is not None:
            stats.fallback("rate_limited")
        raise ApiError(429, "rate_limited", retryable=True)


VOICE_PER_MIN = 30     # /api/stt, /api/tts, practice.mp3: paid Sarvam calls when keyed
SESSIONS_PER_MIN = 20  # /api/session: each one holds memory until the TTL


def _limited(attr: str) -> Callable[[Request], None]:
    """Per-IP limit using app.state.<attr> (a RateLimiter); no limiter configured = no limit."""
    def dep(request: Request) -> None:
        lim = getattr(request.app.state, attr, None)
        if lim is not None and not lim.allow(client_ip(request)):
            stats = getattr(request.app.state, "stats", None)
            if stats is not None:
                stats.fallback("rate_limited")
            raise ApiError(429, "rate_limited", retryable=True)
    return dep


voice_rate_limit = _limited("voice_limiter")
session_rate_limit = _limited("session_limiter")


def _error_body(code: str) -> bytes:
    return json.dumps({"error": {"code": code, "prompt_key": _PROMPT_KEYS[code], "retryable": False}}).encode()


class BodyLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("method") in ("GET", "HEAD", "OPTIONS"):
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        limit = MAX_AUDIO_BODY if path in AUDIO_PATHS else MAX_BODY
        for name, value in scope.get("headers", []):
            if name == b"content-length":
                try:
                    if int(value) > limit:
                        await _reject(send)
                        return
                except ValueError:
                    pass
        # Buffer the body (≤ limit) before the app sees it, then replay it.
        chunks: list[bytes] = []
        seen = 0
        while True:
            message = await receive()
            if message["type"] != "http.request":
                return  # client went away
            chunk = message.get("body", b"")
            seen += len(chunk)
            if seen > limit:
                await _reject(send)
                return
            chunks.append(chunk)
            if not message.get("more_body", False):
                break
        replayed = False

        async def _receive() -> Message:
            nonlocal replayed
            if not replayed:
                replayed = True
                return {"type": "http.request", "body": b"".join(chunks), "more_body": False}
            return await receive()

        await self.app(scope, _receive, send)


async def _reject(send: Send) -> None:
    # this middleware sits outside the request logger, so log the rejection here (no body content)
    from app.observability import log_event
    log_event("request_rejected", status=413, reason="body_too_large")
    body = _error_body("invalid_request")
    await send({"type": "http.response.start", "status": 413,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})
