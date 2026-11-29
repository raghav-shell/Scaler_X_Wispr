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
    from app.knowledge import load_knowledge

    assert body["stt"] == "browser"
    assert body["tts"] == ("prerendered" if load_knowledge().audio_clips else "browser")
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
    assert body["options"] and "switch_lang" in body["controls"]
    assert body["prompt"]["key"] == "consent"
    assert "{" not in body["prompt"]["text_hi"] and "{" not in body["prompt"]["text_en"]
    again = client.get(f"/api/session/{body['session_id']}")
    assert again.status_code == 200 and again.json() == body


def test_real_engine_first_turns(client):
    """Consent "yes" through the real engine and knowledge; seq/turn_id stamped by the router."""
    start = client.post("/api/session", json={}).json()
    yes = next(t for t in start["options"] if t["id"] in ("yes", "tile.yes", "consent.yes"))
    r = client.post("/api/turn", json={"session_id": start["session_id"], "turn_id": "u1", "seq": 1,
                                       "kind": "tile", "tile_id": yes["id"]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["turn_id"] == "u1" and body["seq"] == 1 and body["state"] != "consent"
    assert client.post("/api/turn", json={"session_id": start["session_id"], "turn_id": "u1", "seq": 1,
                                          "kind": "tile", "tile_id": yes["id"]}).json() == body


def test_greet_prompt_has_brand():
    from app.knowledge import load_knowledge

    assert BRAND["productNameHi"] in load_knowledge().prompts["greet"].hi


def test_health_matches_loaded_knowledge(client):
    from app.knowledge import load_knowledge

    assert client.get("/api/health").json()["knowledge_version"] == load_knowledge().version


def test_invalid_knowledge_fails_startup_loudly(monkeypatch, no_keys):
    import app.knowledge as knowledge_pkg

    def broken(*a, **k):
        raise knowledge_pkg.KnowledgeError("causes.yaml: bad")

    monkeypatch.setattr(knowledge_pkg, "load_knowledge", broken)
    with pytest.raises(knowledge_pkg.KnowledgeError):
        create_app(settings=load_settings())


def test_startup_needs_no_network(monkeypatch, no_keys, tmp_path):
    import socket

    def no_net(*a, **k):
        raise AssertionError("network access at startup")

    monkeypatch.setattr(socket.socket, "connect", no_net)
    monkeypatch.setenv("SARVAM_API_KEY", "placeholder")
    monkeypatch.setenv("GEMINI_API_KEY", "placeholder")
    c = TestClient(create_app(settings=load_settings(), static_dir=tmp_path))
    assert c.get("/api/health").status_code == 200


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
    from app.knowledge import load_knowledge

    kn = load_knowledge()
    texts = {(v.hi, v.en) for v in kn.prompts.values()}
    for t in client.post("/api/session", json={}).json()["options"]:
        assert (t["label_hi"], t["label_en"]) in texts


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


def test_real_engine_uses_llm_slots_from_provider(no_keys, tmp_path):
    """Story turn through the real engine with a mocked LLM: redacted text out, slots merged in."""
    from _api_fakes import RecordingLLM

    from app.providers.base import BreakerRegistry, LLMRouter

    provider = RecordingLLM(reply={"scheme": "pension_widow", "symptom": "stopped",
                                   "confidence": {"scheme": 0.95, "symptom": 0.95}})
    app = create_app(settings=load_settings(), static_dir=tmp_path,
                     llm=LLMRouter([provider], BreakerRegistry()))
    c = TestClient(app)
    start = c.post("/api/session", json={}).json()
    sid = start["session_id"]
    yes = start["options"][0]["id"]
    r1 = c.post("/api/turn", json={"session_id": sid, "turn_id": "a", "seq": 1, "kind": "tile", "tile_id": yes})
    assert r1.json()["state"] == "listen_story", r1.text
    r2 = c.post("/api/turn", json={"session_id": sid, "turn_id": "b", "seq": 2, "kind": "speech",
                                   "stt_source": "webspeech", "text": "kuch samajh nahi aata, paisa ruk gaya"})
    assert r2.status_code == 200, r2.text
    assert len(provider.requests) == 1
    req = provider.requests[0]
    assert "Examples:" in req.system  # the engine's build_llm_request was used
    body = r2.json()
    assert body["confirm"] and body["confirm"]["scheme"] == "pension_widow", body
