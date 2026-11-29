"""No server STT (no SARVAM_API_KEY): the browser's Web Speech or the tiles are used."""

from __future__ import annotations

from app.providers.stt_base import STTError, STTProvider, SttRaw


class NoSTT(STTProvider):
    name = "none"
    breaker_name = "none_stt"
    note = "SARVAM_API_KEY not set — using browser speech"

    @property
    def available(self) -> bool:
        return False

    async def transcribe(self, audio: bytes, content_type: str, lang: str = "hi") -> SttRaw:
        raise STTError("stt not configured")
