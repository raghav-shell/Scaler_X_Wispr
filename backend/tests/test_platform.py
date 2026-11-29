"""Phase-0 platform tests: health, providers, session, errors, SPA serving."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings
from app.main import create_app

KEYS = ("SARVAM_API_KEY", "GEMINI_API_KEY")
BRAND = json.loads((Path(__file__).resolve().parents[2] / "shared" / "brand.json").read_text())


@pytest.fixture
def no_keys(monkeypatch):
    for k in KEYS:
        monkeypatch.delenv(k, raising=False)


@pytest.fixture
def client(no_keys, tmp_path):
    static = tmp_path / "static"
    (static / "assets").mkdir(parents=True)
    (static / "index.html").write_text(f'<html><title>{BRAND["productName"]}</title><div id="root"></div></html>')
    (static / "assets" / "app.js").write_text("console.log(1)")
    return TestClient(create_app(settings=load_settings(), static_dir=static))


def assert_error(resp, status, code):
    assert resp.status_code == status
    body = resp.json()
    assert set(body) == {"error"}
    assert body["error"]["code"] == code
    assert isinstance(body["error"]["prompt_key"], str) and body["error"]["prompt_key"]
    assert isinstance(body["error"]["retryable"], bool)


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True and body["version"]
    assert body["knowledge_version"] != ""


def test_providers_without_keys(client):
    body = client.get("/api/providers").json()
    assert body["stt"] == "browser" and body["tts"] == "prerendered"
    assert body["llm"] == "lexicon" and body["ocr"] == "off"
    assert any("SARVAM_API_KEY not set" in n for n in body["notes"])
    assert any("GEMINI_API_KEY not set" in n for n in body["notes"])


def test_empty_string_key_is_not_set(monkeypatch, tmp_path):
    monkeypatch.setenv("SARVAM_API_KEY", "")
    monkeypatch.setenv("GEMINI_API_KEY", "   ")
    c = TestClient(create_app(settings=load_settings(), static_dir=tmp_path))
    assert c.get("/api/providers").json()["llm"] == "lexicon"


def test_providers_with_sarvam_key(monkeypatch, tmp_path):
    monkeypatch.setenv("SARVAM_API_KEY", "placeholder")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    c = TestClient(create_app(settings=load_settings(), static_dir=tmp_path))
    assert c.get("/api/providers").json()["stt"] == "sarvam"


def test_session_create_and_get(client):
    r = client.post("/api/session", json={"lang": "hi"})
    assert r.status_code == 200
    body = r.json()
    assert body["state"] == "consent" and body["screen"] == "consent"
    assert [t["id"] for t in body["options"]] == ["yes", "no"]
    assert body["controls"] == ["switch_lang"]
    assert body["prompt"]["key"] == "consent"
    assert "Aadhaar" in body["prompt"]["text_hi"]
    assert "{" not in body["prompt"]["text_hi"]
    again = client.get(f"/api/session/{body['session_id']}")
    assert again.status_code == 200 and again.json() == body


def test_greet_prompt_has_brand():
    from app.prompts import load_prompts

    assert BRAND["productNameHi"] in load_prompts()["greet"]["hi"]


def test_unknown_session_404(client):
    assert_error(client.get("/api/session/doesnotexist"), 404, "session_not_found")


def test_invalid_request_422(client):
    assert_error(client.post("/api/session", json={"lang": "xx"}), 422, "invalid_request")
    assert_error(client.post("/api/session", json={"unknown_field": 1}), 422, "invalid_request")


def test_unknown_api_route_is_json_not_spa(client):
    r = client.get("/api/nope")
    assert r.status_code == 404 and "error" in r.json()


def test_spa_fallback_and_assets(client):
    r = client.get("/")
    assert r.status_code == 200 and 'id="root"' in r.text
    r = client.get("/some/client/route")
    assert r.status_code == 200 and 'id="root"' in r.text
    assert client.get("/assets/app.js").text == "console.log(1)"
    assert client.get("/assets/missing.js").status_code == 404
    assert client.get("/../../etc/passwd").status_code in (200, 404)
    assert "root:" not in client.get("/..%2F..%2Fetc%2Fpasswd").text


def test_missing_static_build_is_friendly(no_keys, tmp_path):
    c = TestClient(create_app(settings=load_settings(), static_dir=tmp_path / "nothing"))
    r = c.get("/")
    assert r.status_code == 200 and BRAND["productName"] in r.text


def test_openapi_has_full_contract(client):
    schemas = client.get("/api/openapi.json").json()["components"]["schemas"]
    for name in ("TurnRequest", "TurnResponse", "Stats", "ErrorResponse", "Providers", "Health"):
        assert name in schemas
    assert "HTTPValidationError" not in schemas


def test_store_ttl_expiry():
    from datetime import datetime, timedelta, timezone

    from app.contracts import Session
    from app.store.sessions import MemorySessionStore

    now = [datetime(2026, 11, 29, tzinfo=timezone.utc)]
    store = MemorySessionStore(ttl_hours=24, clock=lambda: now[0])
    store.put(Session(id="s1", created_at=now[0], updated_at=now[0]))
    assert store.get("s1") is not None
    now[0] += timedelta(hours=25)
    assert store.get("s1") is None


def test_consent_tile_labels_come_from_prompts(client):
    from app.prompts import load_prompts

    p = load_prompts()
    tiles = {t["id"]: t for t in client.post("/api/session", json={}).json()["options"]}
    assert tiles["yes"]["label_hi"] == p["consent_yes"]["hi"] and tiles["yes"]["label_en"] == p["consent_yes"]["en"]
    assert tiles["no"]["label_hi"] == p["consent_no"]["hi"] and tiles["no"]["label_en"] == p["consent_no"]["en"]


def test_request_log_has_session_id_field(client, caplog):
    import json as _json
    import logging

    sid = client.post("/api/session", json={}).json()["session_id"]
    logger = logging.getLogger("app.request")
    logger.addHandler(caplog.handler)
    try:
        client.get(f"/api/session/{sid}")
    finally:
        logger.removeHandler(caplog.handler)
    events = [_json.loads(r.getMessage()) for r in caplog.records if r.name == "app.request"]
    ev = [e for e in events if e.get("session_id") == sid]
    assert ev and ev[-1]["path"] == "/api/session/{session_id}"
