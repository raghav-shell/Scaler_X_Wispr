"""Sarvam Bulbul v4 Flash text-to-speech (docs/reference/sarvam_api.md §b, DECISIONS #35).

- Always send `model` (omitting it silently uses bulbul:v3) with a speaker of THAT model.
- The reply is JSON `{request_id, audios: [base64]}`; we ask for mp3 and decode.
- Female Hindi voice everywhere (docs/02 §7.2). 4 s timeout, one attempt.
"""

from __future__ import annotations

import asyncio
import base64
import binascii

import httpx

from app.providers.tts_base import PACE_NORMAL, PACE_SLOW, TTS_TIMEOUT_S, TTSError, TTSProvider

SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"
SARVAM_TTS_MODEL = "bulbul:v4-flash"
SARVAM_TTS_SPEAKER = "aparna_hi_customer"      # ranked female Hindi pick for v4-flash
SARVAM_TTS_SAMPLE_RATE = 22050
MAX_CHARS = 2500


def _lang_code(lang: str) -> str:
    return "en-IN" if lang == "en" else "hi-IN"


def tts_payload(text: str, lang: str = "hi", slow: bool = False, model: str = SARVAM_TTS_MODEL,
                speaker: str = SARVAM_TTS_SPEAKER) -> dict:
    return {
        "text": text[:MAX_CHARS],
        "language_code": _lang_code(lang),
        "model": model,
        "speaker": speaker,
        "pace": PACE_SLOW if slow else PACE_NORMAL,
        "speech_sample_rate": SARVAM_TTS_SAMPLE_RATE,
        "output_audio_codec": "mp3",
        "enable_preprocessing": True,
    }


def decode_tts_reply(body: object) -> bytes:
    try:
        audios = body["audios"]  # type: ignore[index]
        audio = base64.b64decode(audios[0], validate=True)
    except (KeyError, IndexError, TypeError, binascii.Error, ValueError) as exc:
        raise TTSError("sarvam tts reply shape") from exc
    if not audio:
        raise TTSError("sarvam tts empty audio")
    return audio


class SarvamTTS(TTSProvider):
    name = "sarvam"
    breaker_name = "sarvam_tts"

    def __init__(self, api_key: str, transport: httpx.AsyncBaseTransport | None = None,
                 timeout_s: float = TTS_TIMEOUT_S, url: str = SARVAM_TTS_URL,
                 model: str = SARVAM_TTS_MODEL, speaker: str = SARVAM_TTS_SPEAKER) -> None:
        self._key = api_key
        self._transport = transport
        self._timeout = timeout_s
        self._url = url
        self._model = model
        self._speaker = speaker

    async def synthesize(self, text: str, lang: str = "hi", slow: bool = False) -> bytes:
        text = (text or "").strip()
        if not text:
            raise TTSError("empty text")
        headers = {"api-subscription-key": self._key, "Content-Type": "application/json"}
        payload = tts_payload(text, lang, slow, self._model, self._speaker)

        async def _post() -> httpx.Response:
            async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as client:
                return await client.post(self._url, json=payload, headers=headers)

        try:
            resp = await asyncio.wait_for(_post(), timeout=self._timeout)   # total cap (docs/03 §12: 4 s)
        except (httpx.HTTPError, asyncio.TimeoutError) as exc:
            raise TTSError(f"sarvam tts {type(exc).__name__}") from exc
        if resp.status_code != 200:
            raise TTSError(f"sarvam tts http {resp.status_code}")
        try:
            body = resp.json()
        except ValueError as exc:
            raise TTSError("sarvam tts reply shape") from exc
        return decode_tts_reply(body)
