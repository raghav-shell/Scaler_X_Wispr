"""No server TTS (no SARVAM_API_KEY): pre-rendered clips → speechSynthesis → text only."""

from __future__ import annotations

from app.providers.tts_base import TTSError, TTSProvider


class NoTTS(TTSProvider):
    name = "none"
    breaker_name = "none_tts"
    note = "SARVAM_API_KEY not set — using pre-rendered audio / browser voice"

    @property
    def available(self) -> bool:
        return False

    async def synthesize(self, text: str, lang: str = "hi", slow: bool = False) -> bytes:
        raise TTSError("tts not configured")
