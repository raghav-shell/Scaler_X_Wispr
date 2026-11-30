"""POST /api/ocr (F18) with mocked Gemini HTTP; redaction always applied; image never kept."""

from __future__ import annotations

import asyncio
import base64
import json

import httpx
from fastapi.testclient import TestClient

from _api_fakes import FakeEngine, T0, fake_knowledge
from app.api.deps import EnginePort
from app.config import Settings
from app.main import create_app
from app.providers.ocr_base import OCRProvider, sniff_image_type
from app.providers.ocr_gemini import GeminiOCR

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


def _redact(text):
    import re
    return re.sub(r"\d{12}", lambda m: f"[REDACTED_LAST4:{m.group()[-4:]}]", text), bool(re.search(r"\d{12}", text))


class FakeOCR(OCRProvider):
    name = "gemini"
    breaker_name = "gemini_ocr"

    def __init__(self, text="Aadhaar 123456789012 not seeded", fail=False, delay=0.0):
        self.text, self.fail, self.delay, self.calls = text, fail, delay, 0

    async def read_text(self, image, mime_type, lang):
        self.calls += 1
        if self.delay:
            await asyncio.sleep(self.delay)
        if self.fail:
            raise RuntimeError("down")
        return self.text


def _client(ocr=None, keyed=True):
    eng = FakeEngine()
    app = create_app(settings=Settings(gemini_api_key="placeholder" if keyed else None),
                     knowledge=fake_knowledge(), clock=lambda: T0,
                     engine=EnginePort(start=eng.start, step=eng.step, redact=_redact))
    if ocr is not None or not keyed:
        app.state.ocr = ocr
    return TestClient(app), app


def _post(c, data=PNG, ctype="image/png", lang="hi"):
    return c.post("/api/ocr", files={"file": ("s.png", data, ctype)}, data={"lang": lang})


def test_ocr_redacts_and_reports_source(caplog):
    import logging
    caplog.set_level(logging.INFO)
    c, _ = _client(FakeOCR())
    r = _post(c)
    assert "123456789012" not in caplog.text and "5678" not in caplog.text   # never in a log line
    assert r.status_code == 200, r.text
    body = r.json()
    assert set(body) == {"text", "confidence", "source", "sensitive_found"}
    assert body["source"] == "gemini" and body["sensitive_found"] is True
    assert "123456789012" not in body["text"] and "REDACTED" in body["text"]


def test_ocr_accepts_all_three_languages():
    fake = FakeOCR()
    c, _ = _client(fake)
    for lang in ("hi", "en", "kn"):
        r = _post(c, lang=lang)
        assert r.status_code == 200, (lang, r.text)
    assert fake.calls == 3


def test_ocr_without_key_is_404_and_providers_off():
    c, _ = _client(keyed=False)
    r = _post(c)
    assert r.status_code == 404 and r.json()["error"]["code"] == "invalid_request"
    assert c.get("/api/providers").json()["ocr"] == "off"
    kc, _ = _client(FakeOCR())
    assert kc.get("/api/providers").json()["ocr"] == "gemini"


def test_ocr_rejects_non_images_and_big_files():
    c, _ = _client(FakeOCR())
    assert _post(c, data=b"hello", ctype="image/png").status_code == 422
    assert _post(c, data=PNG + b"\x00" * (2 * 1024 * 1024), ctype="image/png").status_code in (413, 422)
    assert _post(c, lang="xx").status_code == 422


def test_ocr_failures_trip_breaker():
    prov = FakeOCR(fail=True)
    c, app = _client(prov)
    for _ in range(3):
        r = _post(c)
        assert r.status_code == 500 and r.json()["error"]["retryable"] is True
    assert "gemini_ocr" in c.get("/api/providers").json()["degraded"]
    assert c.get("/api/providers").json()["ocr"] == "off"
    _post(c)
    assert prov.calls == 3  # degraded → no call
    assert c.get("/api/stats").json()["fallback_counts"]["ocr_error"] == 3


def test_ocr_timeout(monkeypatch):
    import app.api.ocr as ocr_api

    monkeypatch.setattr(ocr_api, "OCR_TIMEOUT_S", 0.01)
    c, _ = _client(FakeOCR(delay=0.2))
    assert _post(c).status_code == 500
    assert c.get("/api/stats").json()["fallback_counts"]["ocr_timeout"] == 1


def test_sniff():
    assert sniff_image_type(PNG, None) == "image/png"
    assert sniff_image_type(b"\xff\xd8\xff\xe0xx", "image/png") == "image/jpeg"
    assert sniff_image_type(b"RIFF\x00\x00\x00\x00WEBPVP8 ", None) == "image/webp"
    assert sniff_image_type(b"\x00\x00\x00\x18ftypheic", "image/heic") == "image/heic"
    assert sniff_image_type(b"<svg/>", "image/png") is None


def test_gemini_ocr_request_shape():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"], seen["headers"], seen["body"] = str(request.url), request.headers, json.loads(request.content)
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": " Status: Inactive \n"}]}}]})

    ocr = GeminiOCR("gem-key", transport=httpx.MockTransport(handler))
    text = asyncio.run(ocr.read_text(PNG, "image/png", "hi"))
    assert text == "Status: Inactive"
    assert seen["url"].endswith(":generateContent") and "gem-key" not in seen["url"]
    assert seen["headers"]["x-goog-api-key"] == "gem-key"
    parts = seen["body"]["contents"][0]["parts"]
    assert parts[1]["inlineData"]["mimeType"] == "image/png"
    assert base64.b64decode(parts[1]["inlineData"]["data"]) == PNG


def test_gemini_ocr_errors():
    import pytest

    from app.providers.base import ProviderError

    bad = GeminiOCR("k", transport=httpx.MockTransport(lambda r: httpx.Response(403, json={})))
    with pytest.raises(ProviderError):
        asyncio.run(bad.read_text(PNG, "image/png", "hi"))
    empty = GeminiOCR("k", transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"candidates": []})))
    assert asyncio.run(empty.read_text(PNG, "image/png", "hi")) == ""
