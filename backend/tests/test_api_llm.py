"""LLM adapters + circuit breaker with mocked HTTP (no real calls; docs/03 §12)."""

from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from app.config import Settings
from app.providers import build_llm_router
from app.providers.base import (
    BreakerRegistry, CircuitBreaker, LLMRouter, ProviderError, default_llm_request, parse_json_reply,
    slot_json_schema,
)
from app.providers.llm_gemini import GeminiLLM
from app.providers.llm_none import NoLLM
from app.providers.llm_sarvam import SarvamLLM

GOOD = {"scheme": "pension_widow", "symptom": "stopped", "since_months": 3, "bank_said": ["KYC"],
        "life_cert_done": "unknown", "confidence": {"scheme": 0.9, "symptom": 0.8, "since_months": 1.7}}


def _mock(handler):
    return httpx.MockTransport(handler)


def test_sarvam_request_shape_and_parse():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["headers"] = request.headers
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(GOOD)}}]})

    llm = SarvamLLM("test-key", transport=_mock(handler))
    out = asyncio.run(llm.extract(default_llm_request("pati ke jaane ke baad pension band")))
    body = seen["body"]
    assert seen["url"] == "https://api.sarvam.ai/v1/chat/completions"
    assert seen["headers"]["api-subscription-key"] == "test-key"
    assert body["model"] == "sarvam-105b"
    assert "reasoning_effort" in body and body["reasoning_effort"] is None
    rf = body["response_format"]
    assert rf["type"] == "json_schema" and rf["json_schema"]["strict"] is True
    assert rf["json_schema"]["schema"] == slot_json_schema()
    assert body["messages"][0]["role"] == "system" and body["temperature"] == 0
    assert out == {"scheme": "pension_widow", "symptom": "stopped", "since_months": 3, "bank_said": ["kyc"],
                   "confidence": {"scheme": 0.9, "symptom": 0.8, "since_months": 1.0}}


@pytest.mark.parametrize("resp", [
    httpx.Response(500, json={}),
    httpx.Response(402, json={"error": "insufficient_quota_error"}),
    httpx.Response(200, json={"choices": [{"message": {"content": ""}}]}),
    httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]}),
    httpx.Response(200, json={"oops": 1}),
])
def test_sarvam_failures_raise(resp):
    llm = SarvamLLM("k", transport=_mock(lambda r: resp))
    with pytest.raises(ProviderError):
        asyncio.run(llm.extract(default_llm_request("x")))


def test_gemini_request_shape_key_in_header_not_url():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["headers"] = request.headers
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": json.dumps(GOOD)}]}}]})

    llm = GeminiLLM("gem-key", transport=_mock(handler))
    out = asyncio.run(llm.extract(default_llm_request("gas subsidy nahi aa rahi")))
    assert seen["url"].endswith("/v1beta/models/gemini-2.5-flash-lite:generateContent")
    assert "gem-key" not in seen["url"] and seen["headers"]["x-goog-api-key"] == "gem-key"
    gc = seen["body"]["generationConfig"]
    assert gc["responseMimeType"] == "application/json" and gc["temperature"] == 0
    assert seen["body"]["contents"][0]["parts"][0]["text"].endswith("gas subsidy nahi aa rahi")
    assert out["scheme"] == "pension_widow"


def test_gemini_bad_reply_raises():
    llm = GeminiLLM("k", transport=_mock(lambda r: httpx.Response(200, json={"candidates": []})))
    with pytest.raises(ProviderError):
        asyncio.run(llm.extract(default_llm_request("x")))


def test_parse_drops_unknown_and_invalid_slots():
    out = parse_json_reply(json.dumps({
        "scheme": "made_up", "symptom": "unknown", "since_months": -4, "cause_id": "BANK_KYC_FROZEN",
        "office": "x", "others_affected": "yes", "bank_said": [], "confidence": {"others_affected": 0.6, "cause_id": 1},
    }))
    assert out == {"others_affected": "yes", "confidence": {"others_affected": 0.6}}
    assert parse_json_reply('```json\n{"scheme": "lpg"}\n```') == {"scheme": "lpg"}


def test_breaker_trips_cools_down_and_resets():
    now = [0.0]
    b = CircuitBreaker("x", threshold=3, cooldown_s=300, clock=lambda: now[0])
    b.record_failure(); b.record_failure()
    assert b.available()
    b.record_success()
    b.record_failure(); b.record_failure()
    assert b.available()  # success reset the count
    b.record_failure()
    assert not b.available() and b.degraded
    now[0] = 299.0
    assert not b.available()
    now[0] = 301.0
    assert b.available()       # half-open
    b.record_failure()
    assert not b.available()   # one more failure re-opens


def test_router_uses_fallback_provider_when_first_is_degraded():
    calls = []

    def sarvam(r):
        calls.append("sarvam")
        return httpx.Response(500)

    def gemini(r):
        calls.append("gemini")
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": '{"scheme":"lpg"}'}]}}]})

    breakers = BreakerRegistry(clock=lambda: 0.0)
    router = LLMRouter([SarvamLLM("k", transport=_mock(sarvam)), GeminiLLM("k", transport=_mock(gemini))], breakers)
    req = default_llm_request("x")
    results = [asyncio.run(router.extract(req)) for _ in range(4)]
    assert [r.outcome for r in results] == ["error", "error", "error", "ok"]
    assert calls == ["sarvam", "sarvam", "sarvam", "gemini"]  # never two providers in one turn
    assert results[3].slots == {"scheme": "lpg"} and results[3].provider == "gemini"
    assert breakers.degraded() == ["sarvam_llm"]


def test_build_router_from_env_never_probes():
    assert build_llm_router(Settings(), BreakerRegistry()).providers == []
    r = build_llm_router(Settings(sarvam_api_key="a", gemini_api_key="b"), BreakerRegistry())
    assert [p.name for p in r.providers] == ["sarvam", "gemini"]
    assert asyncio.run(NoLLM().extract(default_llm_request("x"))) is None
