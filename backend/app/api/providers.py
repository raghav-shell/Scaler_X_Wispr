from __future__ import annotations

from fastapi import APIRouter, Request

from app.config import Settings
from app.contracts import Providers

router = APIRouter()


def build_providers(settings: Settings, degraded: list[str] | None = None) -> Providers:
    """Which providers are active, from env only (docs/03 §2). Never probes them."""
    notes: list[str] = []
    if settings.has_sarvam:
        stt, tts, llm, ocr = "sarvam", "sarvam", "sarvam", "sarvam"
    else:
        stt, tts = "browser", "prerendered"
        notes.append("SARVAM_API_KEY not set — using browser speech")
        if settings.has_gemini:
            llm, ocr = "gemini", "gemini"
        else:
            llm, ocr = "lexicon", "off"
    if not settings.has_gemini:
        notes.append("GEMINI_API_KEY not set — using lexicon extractor" if not settings.has_sarvam
                     else "GEMINI_API_KEY not set — no LLM fallback")
    return Providers(stt=stt, tts=tts, llm=llm, ocr=ocr, degraded=degraded or [], notes=notes)


@router.get("/providers", response_model=Providers)
def providers(request: Request) -> Providers:
    return build_providers(request.app.state.settings)
