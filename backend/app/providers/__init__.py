"""Provider adapters (docs/03 §2). Selected from env at runtime; never probed at startup."""

from __future__ import annotations

from app.config import Settings
from app.providers.base import BreakerRegistry, LLMProvider, LLMRouter


def build_llm_router(settings: Settings, breakers: BreakerRegistry) -> LLMRouter:
    """Sarvam first, Gemini as fallback; empty → keyless (lexicon only)."""
    providers: list[LLMProvider] = []
    if settings.has_sarvam:
        from app.providers.llm_sarvam import SarvamLLM

        providers.append(SarvamLLM(settings.sarvam_api_key or ""))
    if settings.has_gemini:
        from app.providers.llm_gemini import GeminiLLM

        providers.append(GeminiLLM(settings.gemini_api_key or "", model=settings.gemini_model))
    return LLMRouter(providers, breakers)
