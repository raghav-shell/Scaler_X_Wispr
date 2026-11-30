"""POST /api/stt — browser recording → Sarvam Saaras v4 → redacted text (docs/03 §3.1, §12).

Without SARVAM_API_KEY this returns 404 ErrorResponse(invalid_request) and the header
`X-Provider-Note: SARVAM_API_KEY not set`; the client then uses Web Speech or tiles
(it never speaks this error). The transcript is redacted before it leaves this function
and is never logged.
"""

from __future__ import annotations

import re
import time

from app.api.limits import voice_rate_limit
from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse

from app.api.deps import get_settings
from app.config import Settings
from app.contracts import SttResult
from app.errors import ERROR_RESPONSES, error_json
from app.observability import log_event
from app.providers.stt_base import STT_MAX_BYTES, STTError, STTProvider, build_stt

router = APIRouter()

KEY_NOTE = {"X-Provider-Note": "SARVAM_API_KEY not set"}
STT_LANGS = ("hi", "en", "kn")   # contracts.Lang (DECISIONS #66); anything else → hi

# Fallback redaction, used only until app.engine.redact exists (CLAUDE.md §4). Masks
# 9+ digit runs (Aadhaar/account-like, spaces/hyphens allowed) and OTP/PIN + digits.
_LONG_DIGITS = re.compile(r"(?<!\d)(?:\d[\s-]?){8,}\d(?!\d)")
_OTP = re.compile(r"\b(otp|pin|ओटीपी|पिन)\b\W{0,3}\d{3,8}", re.IGNORECASE)


def _fallback_redact(text: str) -> tuple[str, bool]:
    found = False

    def _mask(m: re.Match[str]) -> str:
        nonlocal found
        found = True
        digits = re.sub(r"\D", "", m.group(0))
        return "XXXX" + digits[-4:] if len(digits) >= 4 else "XXXX"

    out = _LONG_DIGITS.sub(_mask, text)

    def _mask_otp(m: re.Match[str]) -> str:
        nonlocal found
        found = True
        return m.group(1) + " XXXX"

    out = _OTP.sub(_mask_otp, out)
    return out, found


def redact_text(text: str) -> tuple[str, bool]:
    try:
        from app.engine.redact import redact  # dialogue-engineer
    except ImportError:
        return _fallback_redact(text)
    clean, found = redact(text)
    # Belt and braces: never return a long digit run even if the engine misses one.
    clean2, found2 = _fallback_redact(clean)
    return clean2, bool(found or found2)


def get_stt(request: Request, settings: Settings = Depends(get_settings)) -> STTProvider:
    """Built from env once and cached on app.state (tests may pre-set app.state.stt)."""
    prov = getattr(request.app.state, "stt", None)
    if prov is None:
        prov = build_stt(settings)
        request.app.state.stt = prov
    return prov


def _breaker(request: Request, name: str):
    reg = getattr(request.app.state, "breakers", None)
    return reg.get(name) if reg is not None else None


@router.post("/stt", response_model=SttResult, responses=ERROR_RESPONSES, dependencies=[Depends(voice_rate_limit)])
async def stt(request: Request, file: UploadFile = File(...), lang: str = Form("hi"),
              prov: STTProvider = Depends(get_stt)) -> JSONResponse:
    if not prov.available:
        return _with_headers(error_json(404, "invalid_request"), KEY_NOTE)
    breaker = _breaker(request, prov.breaker_name)
    if breaker is not None and not breaker.available():
        return error_json(503, "internal", retryable=True)
    audio = await file.read(STT_MAX_BYTES + 1)
    await file.close()
    if not audio or len(audio) > STT_MAX_BYTES:
        return error_json(422, "invalid_request")
    started = time.perf_counter()
    try:
        raw = await prov.transcribe(audio, file.content_type or "", lang if lang in STT_LANGS else "hi")
    except STTError as exc:
        if breaker is not None:
            breaker.record_failure()
        log_event("stt_failed", provider=prov.name, reason=str(exc)[:60],
                  ms=round((time.perf_counter() - started) * 1000))
        return error_json(503, "internal", retryable=True)
    finally:
        del audio  # raw audio is never kept
    if breaker is not None:
        breaker.record_success()
    text, sensitive = redact_text(raw.text)
    log_event("stt_ok", provider=prov.name, chars=len(text), sensitive=sensitive,
              ms=round((time.perf_counter() - started) * 1000))
    body = SttResult(text=text, confidence=raw.confidence, sensitive_found=sensitive)
    return JSONResponse(body.model_dump())


def _with_headers(resp: JSONResponse, headers: dict[str, str]) -> JSONResponse:
    for k, v in headers.items():
        resp.headers[k] = v
    return resp
