"""POST /api/tts and GET /api/case/{session_id}/practice.mp3 (docs/03 §3.1, §11, §12; F25).

- /tts: Sarvam Bulbul v4 Flash → audio/mpeg. Without a key: 404 ErrorResponse(invalid_request)
  + `X-Provider-Note: SARVAM_API_KEY not set` (client falls back to speechSynthesis / text).
- practice.mp3: the pre-rendered slow clip of the session's decided cause
  (`audio/causes/{CAUSE}/ask_slow.mp3`) → Sarvam slow TTS of the cause's Hindi ask → 404.
"""

from __future__ import annotations

import re
import time
from collections import OrderedDict
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse, Response

from app.api.deps import get_settings, get_store
from app.api.stt import KEY_NOTE, _breaker, redact_text
from app.config import Settings
from app.contracts import TtsRequest
from app.errors import ERROR_RESPONSES, error_json
from app.observability import log_event
from app.providers.tts_base import TTSError, TTSProvider, build_tts

router = APIRouter()

APP_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_DIR.parents[1]
AUDIO_DIRS = (APP_DIR / "static" / "audio", REPO_ROOT / "frontend" / "public" / "audio")
_CAUSE_ID = re.compile(r"^[A-Z][A-Z0-9_]{1,63}$")
_MP3 = {"Cache-Control": "public, max-age=86400"}

_PRACTICE_CACHE_MAX = 32


def _practice_cache(request: Request) -> OrderedDict[str, bytes]:
    st = request.app.state
    cache = getattr(st, "practice_cache", None)
    if cache is None:
        cache = OrderedDict()
        st.practice_cache = cache
    return cache


def get_tts(request: Request, settings: Settings = Depends(get_settings)) -> TTSProvider:
    """Built from env once and cached on app.state (tests may pre-set app.state.tts)."""
    prov = getattr(request.app.state, "tts", None)
    if prov is None:
        prov = build_tts(settings)
        request.app.state.tts = prov
    return prov


def find_clip(rel: str, dirs: tuple[Path, ...] | None = None) -> Path | None:
    for base in dirs if dirs is not None else AUDIO_DIRS:
        root = base.resolve()
        cand = (root / rel).resolve()
        if cand.is_relative_to(root) and cand.is_file():
            return cand
    return None


async def _synth(request: Request, prov: TTSProvider, text: str, lang: str, slow: bool) -> bytes | None:
    breaker = _breaker(request, prov.breaker_name)
    if breaker is not None and not breaker.available():
        return None
    started = time.perf_counter()
    try:
        audio = await prov.synthesize(text, lang, slow)
    except TTSError as exc:
        if breaker is not None:
            breaker.record_failure()
        log_event("tts_failed", provider=prov.name, reason=str(exc)[:60],
                  ms=round((time.perf_counter() - started) * 1000))
        return None
    if breaker is not None:
        breaker.record_success()
    log_event("tts_ok", provider=prov.name, chars=len(text), slow=slow,
              ms=round((time.perf_counter() - started) * 1000))
    return audio


@router.post("/tts", responses={200: {"content": {"audio/mpeg": {}}}, **ERROR_RESPONSES})
async def tts(req: TtsRequest, request: Request, prov: TTSProvider = Depends(get_tts)) -> Response:
    if not prov.available:
        resp = error_json(404, "invalid_request")
        resp.headers.update(KEY_NOTE)
        return resp
    text, _ = redact_text(req.text.strip())   # never send a long number to a provider
    if not text:
        return error_json(422, "invalid_request")
    audio = await _synth(request, prov, text, req.lang, req.slow)
    if audio is None:
        return error_json(503, "internal", retryable=True)
    return Response(content=audio, media_type="audio/mpeg", headers=_MP3)


def _cause_ask_hi(request: Request, cause_id: str) -> str | None:
    kn = getattr(request.app.state, "knowledge", None)
    if kn is None:
        return None
    try:
        return kn.cause(cause_id).ask.hi
    except Exception:  # unknown cause / knowledge not loaded yet
        return None


@router.get("/case/{session_id}/practice.mp3",
            responses={200: {"content": {"audio/mpeg": {}}}, **ERROR_RESPONSES})
async def practice(session_id: str, request: Request, store=Depends(get_store),
                   prov: TTSProvider = Depends(get_tts)) -> Response:
    session = store.get(session_id)
    if session is None or session.decision is None:
        return error_json(404, "session_not_found")
    cause_id = session.decision.cause_id
    if not _CAUSE_ID.match(cause_id):
        return error_json(404, "invalid_request")
    clip = find_clip(f"causes/{cause_id}/ask_slow.mp3")
    if clip is not None:
        return FileResponse(clip, media_type="audio/mpeg", headers=_MP3)
    cache = _practice_cache(request)
    if cause_id in cache:
        cache.move_to_end(cause_id)
        return Response(content=cache[cause_id], media_type="audio/mpeg", headers=_MP3)
    text = _cause_ask_hi(request, cause_id) if prov.available else None
    if text:
        audio = await _synth(request, prov, text, "hi", True)
        if audio is not None:
            cache[cause_id] = audio
            while len(cache) > _PRACTICE_CACHE_MAX:
                cache.popitem(last=False)
            return Response(content=audio, media_type="audio/mpeg", headers=_MP3)
    resp = error_json(404, "invalid_request")   # client → speechSynthesis / text
    if not prov.available:
        resp.headers.update(KEY_NOTE)
    return resp
