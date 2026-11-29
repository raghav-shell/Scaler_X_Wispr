"""STT provider interface (docs/03 §2, §12). Voice-engineer owns stt_*.py.

Sarvam Saaras returns no ASR confidence (DECISIONS #36), so `confidence` is
None for Sarvam; the engine derives confidence from the extractor instead.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

STT_TIMEOUT_S = 6.0
STT_MAX_SECONDS = 30          # Sarvam REST limit per request
STT_MAX_BYTES = 2 * 1024 * 1024


class STTError(Exception):
    """Any STT failure. The message never contains user audio or text."""


@dataclass(frozen=True)
class SttRaw:
    text: str                      # NOT yet redacted: the router redacts before returning/logging
    confidence: float | None = None
    language_code: str | None = None


class STTProvider(ABC):
    name: str = "base"
    breaker_name: str = "stt"

    @property
    def available(self) -> bool:
        return True

    @abstractmethod
    async def transcribe(self, audio: bytes, content_type: str, lang: str = "hi") -> SttRaw: ...


def build_stt(settings) -> STTProvider:
    """From env only; never probes the network (docs/03 §12 "startup never depends on providers")."""
    if getattr(settings, "has_sarvam", False):
        from app.providers.stt_sarvam import SarvamSTT
        return SarvamSTT(settings.sarvam_api_key)
    from app.providers.stt_none import NoSTT
    return NoSTT()
