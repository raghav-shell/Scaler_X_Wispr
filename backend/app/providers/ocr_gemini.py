"""Gemini image → text (F18). REST generateContent with an inline image part.

Request: `POST /v1beta/models/{model}:generateContent`, key in the `x-goog-api-key`
header; `contents[0].parts` = [{text: instruction}, {inlineData: {mimeType, data: base64}}]
(Part.inlineData is a Blob of mimeType + data per the API reference; total request ≤ 20 MB).
Reply text from `candidates[0].content.parts[].text`. The model only transcribes;
it never interprets the status (the deterministic decoder does that).
"""

from __future__ import annotations

import base64
from typing import Any

import httpx

from app.providers.base import ProviderError
from app.providers.llm_gemini import GEMINI_BASE, GEMINI_DEFAULT_MODEL
from app.providers.ocr_base import OCR_TIMEOUT_S, OCRProvider

INSTRUCTION = (
    "Transcribe all readable text in this image exactly as written (Hindi, Kannada, English or a mix), "
    "line by line. It is an SMS, a bank passbook or a government portal status screen. "
    "Return plain text only. Do not translate, summarise, explain or add anything. "
    "If there is no readable text, return an empty reply."
)
MAX_CHARS = 2000


class GeminiOCR(OCRProvider):
    name = "gemini"
    breaker_name = "gemini_ocr"

    def __init__(self, api_key: str, model: str = GEMINI_DEFAULT_MODEL,
                 transport: httpx.AsyncBaseTransport | None = None,
                 timeout_s: float = OCR_TIMEOUT_S, base_url: str = GEMINI_BASE) -> None:
        self._key = api_key
        self._model = model
        self._transport = transport
        self._timeout = timeout_s
        self._base = base_url

    @property
    def url(self) -> str:
        return f"{self._base}/{self._model}:generateContent"

    def payload(self, image: bytes, mime_type: str) -> dict[str, Any]:
        return {
            "contents": [{"role": "user", "parts": [
                {"text": INSTRUCTION},
                {"inlineData": {"mimeType": mime_type, "data": base64.b64encode(image).decode("ascii")}},
            ]}],
            "generationConfig": {"temperature": 0, "maxOutputTokens": 1024},
        }

    async def read_text(self, image: bytes, mime_type: str, lang: str) -> str:
        headers = {"x-goog-api-key": self._key, "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as client:
            resp = await client.post(self.url, json=self.payload(image, mime_type), headers=headers)
        if resp.status_code != 200:
            raise ProviderError(f"gemini ocr http {resp.status_code}")
        try:
            cands = resp.json()["candidates"]
            if not cands:
                return ""
            parts = cands[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ProviderError("gemini ocr reply shape") from exc
        return text.strip()[:MAX_CHARS]
