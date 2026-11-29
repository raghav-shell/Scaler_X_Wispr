"""Sarvam Saaras v4 speech-to-text (docs/reference/sarvam_api.md §a, DECISIONS #35–#36).

- POST https://api.sarvam.ai/speech-to-text, multipart: file, model=saaras:v4,
  mode=codemix (Hinglish: Hindi in Devanagari, English words in Latin; Kannada in Kannada
  script for kn), language_code hi-IN | en-IN | kn-IN.
- ≤30 s per request. Browser audio (webm/opus, Safari mp4) is converted with ffmpeg
  to 16 kHz mono WAV (the rate Sarvam works best with) and cut at 30 s. If ffmpeg is
  missing or fails, the original bytes are sent (Sarvam auto-detects WebM/OGG/MP4).
- Temp files live in a private temp dir that is always deleted. Raw audio is never persisted.
- One attempt, 6 s HTTP timeout; no retries inside a turn (docs/03 §12).
"""

from __future__ import annotations

import asyncio
import shutil
import tempfile
from pathlib import Path

import httpx

from app.providers.stt_base import STT_MAX_SECONDS, STT_TIMEOUT_S, STTError, STTProvider, SttRaw

SARVAM_STT_URL = "https://api.sarvam.ai/speech-to-text"
SARVAM_STT_MODEL = "saaras:v4"
SARVAM_STT_MODE = "codemix"
FFMPEG_TIMEOUT_S = 3.0

_EXT = {"webm": "webm", "ogg": "ogg", "mp4": "m4a", "m4a": "m4a", "aac": "aac", "mpeg": "mp3",
        "mp3": "mp3", "wav": "wav", "x-wav": "wav", "flac": "flac", "amr": "amr"}


def _ext_for(content_type: str) -> str:
    sub = (content_type or "").split(";")[0].strip().lower().split("/")[-1]
    return _EXT.get(sub, "bin")


# Saaras v4 supports kn-IN in every mode, codemix included (docs.sarvam.ai/…/models/saaras,
# accessed 2026-11-30: "All five modes work on saaras:v4"; Indic words in native script).
_LANG_CODES = {"hi": "hi-IN", "en": "en-IN", "kn": "kn-IN"}


def _lang_code(lang: str) -> str:
    return _LANG_CODES.get(lang, "hi-IN")


async def convert_to_wav(audio: bytes, content_type: str, ffmpeg: str | None = None,
                         timeout_s: float = FFMPEG_TIMEOUT_S) -> bytes | None:
    """webm/opus (or anything ffmpeg reads) → 16 kHz mono 16-bit WAV, max 30 s. None if not possible."""
    exe = ffmpeg or shutil.which("ffmpeg")
    if not exe:
        return None
    with tempfile.TemporaryDirectory(prefix="stt-") as tmp:
        src = Path(tmp) / f"in.{_ext_for(content_type)}"
        dst = Path(tmp) / "out.wav"
        src.write_bytes(audio)
        try:
            proc = await asyncio.create_subprocess_exec(
                exe, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(src), "-t", str(STT_MAX_SECONDS), "-ac", "1", "-ar", "16000",
                "-c:a", "pcm_s16le", "-f", "wav", str(dst),
                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
            )
        except OSError:
            return None
        try:
            code = await asyncio.wait_for(proc.wait(), timeout=timeout_s)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            return None
        if code != 0 or not dst.exists() or dst.stat().st_size <= 44:
            return None
        return dst.read_bytes()  # TemporaryDirectory deletes in.* and out.wav on exit, also on errors


class SarvamSTT(STTProvider):
    name = "sarvam"
    breaker_name = "sarvam_stt"

    def __init__(self, api_key: str, transport: httpx.AsyncBaseTransport | None = None,
                 timeout_s: float = STT_TIMEOUT_S, url: str = SARVAM_STT_URL,
                 ffmpeg: str | None = None, convert: bool = True) -> None:
        self._key = api_key
        self._transport = transport
        self._timeout = timeout_s
        self._url = url
        self._ffmpeg = ffmpeg
        self._convert = convert

    async def transcribe(self, audio: bytes, content_type: str, lang: str = "hi") -> SttRaw:
        if not audio:
            raise STTError("empty audio")
        wav = await convert_to_wav(audio, content_type, self._ffmpeg) if self._convert else None
        if wav is not None:
            files = {"file": ("speech.wav", wav, "audio/wav")}
        else:
            ct = (content_type or "application/octet-stream").split(";")[0]
            files = {"file": (f"speech.{_ext_for(content_type)}", audio, ct)}
        data = {"model": SARVAM_STT_MODEL, "mode": SARVAM_STT_MODE, "language_code": _lang_code(lang)}
        headers = {"api-subscription-key": self._key}

        async def _post() -> httpx.Response:
            async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as client:
                return await client.post(self._url, data=data, files=files, headers=headers)

        try:
            # httpx timeouts are per phase; wait_for caps the whole call (docs/03 §12: 6 s).
            resp = await asyncio.wait_for(_post(), timeout=self._timeout)
        except (httpx.HTTPError, asyncio.TimeoutError) as exc:
            raise STTError(f"sarvam stt {type(exc).__name__}") from exc
        if resp.status_code != 200:
            raise STTError(f"sarvam stt http {resp.status_code}")
        try:
            body = resp.json()
            text = body.get("transcript")
        except (ValueError, AttributeError) as exc:
            raise STTError("sarvam stt reply shape") from exc
        if not isinstance(text, str):
            raise STTError("sarvam stt reply shape")
        # Saaras gives no per-utterance confidence (DECISIONS #36).
        return SttRaw(text=text.strip(), confidence=None, language_code=body.get("language_code"))
