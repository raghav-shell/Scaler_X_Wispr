"""Keyless LLM: no call at all. The lexicon extractor (engine/extract_rules.py) does the work."""

from __future__ import annotations

from typing import Any

from app.providers.base import LLMProvider, LLMRequest


class NoLLM(LLMProvider):
    name = "lexicon"
    breaker_name = "lexicon_llm"

    async def extract(self, req: LLMRequest) -> dict[str, Any] | None:
        return None
