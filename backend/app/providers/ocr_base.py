"""OCR provider interface (F18, P2, keyed only; docs/03 §2, §12).

An OCR provider turns a photo of an SMS / passbook / status screen into plain
text. The router (app/api/ocr.py) redacts that text before it is returned or
logged; the image is never stored. 8 s timeout, circuit breaker per provider.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

OCR_TIMEOUT_S = 8.0
OCR_MAX_BYTES = 2 * 1024 * 1024
IMAGE_TYPES = ("image/png", "image/jpeg", "image/webp", "image/heic", "image/heif")


def sniff_image_type(data: bytes, declared: str | None) -> str | None:
    """Trust magic bytes for PNG/JPEG/WEBP; HEIC/HEIF only by declared type. None = not an image."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    declared = (declared or "").split(";")[0].strip().lower()
    if declared in ("image/heic", "image/heif") and data[4:8] == b"ftyp":
        return declared
    return None


class OCRProvider(ABC):
    name: str = "off"                 # matches Providers.ocr
    breaker_name: str = "off_ocr"

    @abstractmethod
    async def read_text(self, image: bytes, mime_type: str, lang: str) -> str:
        """Plain text in the image (may be empty). Raise on any provider failure."""
