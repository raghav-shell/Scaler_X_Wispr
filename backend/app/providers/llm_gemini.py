"""Gemini slot extraction, optional fallback LLM (docs/03 §2).

REST `POST /v1beta/models/{model}:generateContent`, key in the `x-goog-api-key`
header (never in the URL, so it can't leak into error strings). We request
`responseMimeType: application/json` and put the schema in the instruction,
then validate the reply ourselves. Thinking is not configured (flash-lite
does not think by default). Model id from GEMINI_MODEL, default
gemini-2.5-flash-lite.

Privacy: only redacted text is sent, never audio (the free tier may train on data).
"""

from __future__ import annotations

import json
from typing import Any

import httpx

from app.providers.base import LLM_TIMEOUT_S, LLMProvider, LLMRequest, ProviderError, parse_json_reply

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_DEFAULT_MODEL = "gemini-2.5-flash-lite"


class GeminiLLM(LLMProvider):
    name = "gemini"
    breaker_name = "gemini_llm"

    def __init__(self, api_key: str, model: str = GEMINI_DEFAULT_MODEL,
                 transport: httpx.AsyncBaseTransport | None = None,
                 timeout_s: float = LLM_TIMEOUT_S, base_url: str = GEMINI_BASE) -> None:
        self._key = api_key
        self._model = model
        self._transport = transport
        self._timeout = timeout_s
        self._base = base_url

    @property
    def url(self) -> str:
        return f"{self._base}/{self._model}:generateContent"

    def payload(self, req: LLMRequest) -> dict[str, Any]:
        schema = json.dumps(req.schema, ensure_ascii=False, separators=(",", ":"))
        return {
            "systemInstruction": {"parts": [{"text": f"{req.system}\nJSON schema: {schema}"}]},
            "contents": [{"role": "user", "parts": [{"text": req.user}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0,
                "maxOutputTokens": req.max_tokens,
            },
        }

    async def extract(self, req: LLMRequest) -> dict[str, Any] | None:
        headers = {"x-goog-api-key": self._key, "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as client:
            resp = await client.post(self.url, json=self.payload(req), headers=headers)
        if resp.status_code != 200:
            raise ProviderError(f"gemini http {resp.status_code}")
        try:
            parts = resp.json()["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ProviderError("gemini reply shape") from exc
        return parse_json_reply(text)
