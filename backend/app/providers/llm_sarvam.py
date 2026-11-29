"""sarvam-105b slot extraction (docs/reference/sarvam_api.md §c, DECISIONS #37).

OpenAI-compatible chat completions with a strict json_schema. Reasoning is on
by default for sarvam-105b and eats max_tokens, so we send an explicit
`reasoning_effort: null`. The reply is validated; anything odd → ProviderError
and the turn uses the lexicon result.
"""

from __future__ import annotations

from typing import Any

import httpx

from app.providers.base import LLM_TIMEOUT_S, LLMProvider, LLMRequest, ProviderError, parse_json_reply

SARVAM_CHAT_URL = "https://api.sarvam.ai/v1/chat/completions"
SARVAM_LLM_MODEL = "sarvam-105b"


class SarvamLLM(LLMProvider):
    name = "sarvam"
    breaker_name = "sarvam_llm"

    def __init__(self, api_key: str, transport: httpx.AsyncBaseTransport | None = None,
                 timeout_s: float = LLM_TIMEOUT_S, url: str = SARVAM_CHAT_URL,
                 model: str = SARVAM_LLM_MODEL) -> None:
        self._key = api_key
        self._transport = transport
        self._timeout = timeout_s
        self._url = url
        self._model = model

    def payload(self, req: LLMRequest) -> dict[str, Any]:
        return {
            "model": self._model,
            "messages": [
                {"role": "system", "content": req.system},
                {"role": "user", "content": req.user},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": req.schema_name, "schema": req.schema, "strict": True},
            },
            "reasoning_effort": None,   # must serialise as JSON null
            "temperature": 0,
            "max_tokens": req.max_tokens,
            "n": 1,
        }

    async def extract(self, req: LLMRequest) -> dict[str, Any] | None:
        headers = {"api-subscription-key": self._key, "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=self._timeout, transport=self._transport) as client:
            resp = await client.post(self._url, json=self.payload(req), headers=headers)
        if resp.status_code != 200:
            raise ProviderError(f"sarvam llm http {resp.status_code}")
        try:
            content = resp.json()["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ProviderError("sarvam llm reply shape") from exc
        return parse_json_reply(content)
