"""TTS provider interface (docs/03 §2, §11–§12). Voice-engineer owns tts_*.py."""

from __future__ import annotations

from abc import ABC, abstractmethod

TTS_TIMEOUT_S = 4.0
PACE_NORMAL = 0.9   # docs/03 §11 ("slow pace ≈ 0.9")
PACE_SLOW = 0.8     # practice clip; DECISIONS #35 says ≈0.8 (docs/03 §11 says ≈0.75): reported


class TTSError(Exception):
    """Any TTS failure. The message never contains the text."""


class TTSProvider(ABC):
    name: str = "base"
    breaker_name: str = "tts"

    @property
    def available(self) -> bool:
        return True

    @abstractmethod
    async def synthesize(self, text: str, lang: str = "hi", slow: bool = False) -> bytes:
        """Return MP3 bytes."""


def build_tts(settings) -> TTSProvider:
    """From env only; never probes the network."""
    if getattr(settings, "has_sarvam", False):
        from app.providers.tts_sarvam import SarvamTTS
        return SarvamTTS(settings.sarvam_api_key)
    from app.providers.tts_none import NoTTS
    return NoTTS()
