from __future__ import annotations

from fastapi import APIRouter, Request

from app.config import Settings
from app.contracts import Providers

router = APIRouter()


NO_CLIPS_NOTE = "No pre-rendered clips — run scripts/render_prompts.py with SARVAM_API_KEY"


def build_providers(settings: Settings, degraded: list[str] | None = None, has_clips: bool = False) -> Providers:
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
    # Fixed prompts are pre-rendered clips only if the audio manifest lists some; otherwise
    # the browser's speechSynthesis speaks everything.
    if sarvam and "sarvam_tts" not in down:
        tts = "sarvam"
    else:
        tts = "prerendered" if has_clips else "browser"
    if not has_clips:
        notes.append(NO_CLIPS_NOTE)

    if sarvam and "sarvam_llm" not in down:
        llm = "sarvam"
    elif gemini and "gemini_llm" not in down:
        llm = "gemini"
    else:
        llm = "lexicon"
    if not gemini:
        notes.append("GEMINI_API_KEY not set — using lexicon extractor" if not sarvam
                     else "GEMINI_API_KEY not set — no LLM fallback")
    # OCR is wired for Gemini only (Sarvam documents no OCR endpoint we use).
    ocr = "gemini" if gemini and "gemini_ocr" not in down else "off"
    for name in degraded:
        notes.append(f"{name} degraded — using the keyless path for 5 minutes")
    return Providers(stt=stt, tts=tts, llm=llm, ocr=ocr, degraded=degraded, notes=notes)


@router.get("/providers", response_model=Providers)
def providers(request: Request) -> Providers:
    breakers = getattr(request.app.state, "breakers", None)
    kn = getattr(request.app.state, "knowledge", None)
    has_clips = bool(getattr(kn, "audio_clips", None))
    return build_providers(request.app.state.settings, breakers.degraded() if breakers else [], has_clips)
