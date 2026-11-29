from __future__ import annotations

from fastapi import APIRouter, Request

from app.config import Settings
from app.contracts import Providers

router = APIRouter()


def build_providers(settings: Settings, degraded: list[str] | None = None) -> Providers:
    """Which providers are active, from env + circuit-breaker state (docs/03 §2, §12).

    Never probes a provider. A tripped provider is listed in `degraded` and the
    capability reports the fallback that is actually used right now.
    """
    degraded = sorted(degraded or [])
    down = set(degraded)
    notes: list[str] = []
    sarvam = settings.has_sarvam
    gemini = settings.has_gemini

    if not sarvam:
        notes.append("SARVAM_API_KEY not set — using browser speech")
    stt = "sarvam" if sarvam and "sarvam_stt" not in down else "browser"
    tts = "sarvam" if sarvam and "sarvam_tts" not in down else "prerendered"

    if sarvam and "sarvam_llm" not in down:
        llm = "sarvam"
    elif gemini and "gemini_llm" not in down:
        llm = "gemini"
    else:
        llm = "lexicon"
    if not gemini:
        notes.append("GEMINI_API_KEY not set — using lexicon extractor" if not sarvam
                     else "GEMINI_API_KEY not set — no LLM fallback")
    if sarvam:
        ocr = "sarvam"
    elif gemini:
        ocr = "gemini"
    else:
        ocr = "off"
    for name in degraded:
        notes.append(f"{name} degraded — using the keyless path for 5 minutes")
    return Providers(stt=stt, tts=tts, llm=llm, ocr=ocr, degraded=degraded, notes=notes)


@router.get("/providers", response_model=Providers)
def providers(request: Request) -> Providers:
    breakers = getattr(request.app.state, "breakers", None)
    return build_providers(request.app.state.settings, breakers.degraded() if breakers else [])
