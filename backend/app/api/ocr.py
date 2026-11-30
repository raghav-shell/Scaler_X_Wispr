"""POST /api/ocr — photo of an SMS / passbook / status screen → redacted text (F18, P2, keyed).

Multipart: `file` (PNG/JPEG/WEBP/HEIC, ≤ 2 MB), `lang` ("hi"|"en"|"kn").
Response (200): a plain JSON object with the SttResult fields
    {"text": <redacted>, "confidence": null, "source": "gemini", "sensitive_found": bool}
It is not typed as SttResult because SttResult.source is Literal["sarvam"]; the frontend
can treat it as SttResult with a wider `source`. The text then goes to /api/turn as
`kind: "status_text"`, so the deterministic status decoder (not the OCR model) interprets it.

Rules: the image is never stored or logged; the text is ALWAYS redacted with
engine.redact before it is returned or logged; 8 s timeout + circuit breaker;
no provider (no GEMINI_API_KEY) → 404 invalid_request and the client offers
"read it aloud" instead (docs/03 §12).
"""

from __future__ import annotations

import asyncio
import time

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse

from app.api.deps import EnginePort, get_engine, get_stats
from app.api.limits import turn_rate_limit
from app.config import Settings
from app.errors import ApiError
from app.observability import log_event
from app.providers.ocr_base import OCR_MAX_BYTES, OCR_TIMEOUT_S, OCRProvider, sniff_image_type
from app.store.stats import StatsStore

router = APIRouter()


def build_ocr(settings: Settings) -> OCRProvider | None:
    """Gemini only: Sarvam documents no vision/document-OCR endpoint we use (docs/reference/sarvam_api.md)."""
    if settings.has_gemini:
        from app.providers.ocr_gemini import GeminiOCR

        return GeminiOCR(settings.gemini_api_key or "", model=settings.gemini_model)
    return None


def get_ocr(request: Request) -> OCRProvider | None:
    st = request.app.state
    if not hasattr(st, "ocr"):
        st.ocr = build_ocr(st.settings)
    return st.ocr


@router.post("/ocr", dependencies=[Depends(turn_rate_limit)],
             responses={200: {"description": "SttResult-shaped object; source = OCR provider (e.g. gemini)"}})
async def ocr(
    request: Request,
    file: UploadFile = File(...),
    lang: str = Form("hi"),
    engine: EnginePort = Depends(get_engine),
    stats: StatsStore = Depends(get_stats),
) -> JSONResponse:
    provider = get_ocr(request)
    if provider is None:
        raise ApiError(404, "invalid_request")
    if lang not in ("hi", "en", "kn") or engine.redact is None:
        raise ApiError(422, "invalid_request")
    breaker = request.app.state.breakers.get(provider.breaker_name)
    if not breaker.available():
        stats.fallback("ocr_degraded")
        raise ApiError(500, "internal", retryable=True)
    image = await file.read(OCR_MAX_BYTES + 1)
    declared = file.content_type
    await file.close()
    mime = sniff_image_type(image, declared) if image and len(image) <= OCR_MAX_BYTES else None
    if mime is None:
        raise ApiError(422, "invalid_request")

    t0 = time.perf_counter()
    try:
        raw = await asyncio.wait_for(provider.read_text(image, mime, lang), timeout=OCR_TIMEOUT_S)
        outcome = "ok"
    except asyncio.TimeoutError:
        raw, outcome = None, "timeout"
    except Exception:  # noqa: BLE001 — any provider failure → keyless path
        raw, outcome = None, "error"
    finally:
        del image  # never kept beyond this request
    if raw is None:
        breaker.record_failure()
        stats.fallback(f"ocr_{outcome}")
        log_event("ocr", provider=provider.name, outcome=outcome,
                  latency_ms=round((time.perf_counter() - t0) * 1000, 1))
        raise ApiError(500, "internal", retryable=True)
    breaker.record_success()
    text, sensitive = engine.redact(raw)
    log_event("ocr", provider=provider.name, outcome=outcome, chars=len(text), sensitive=bool(sensitive),
              latency_ms=round((time.perf_counter() - t0) * 1000, 1))
    return JSONResponse({"text": text, "confidence": None, "source": provider.name,
                         "sensitive_found": bool(sensitive)})
