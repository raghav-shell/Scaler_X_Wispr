"""Session create, demo scripts, outcome, stats, health, debug (docs/03 §3.1, §14; DECISIONS #46)."""

from __future__ import annotations

from _api_fakes import make_client, turn
from app.config import Settings


def _err(resp, status, code):
    assert resp.status_code == status, resp.text
    assert resp.json()["error"]["code"] == code


def test_session_create_uses_engine_start():
    client, app, engine = make_client()
    r = client.post("/api/session", json={"lang": "en", "helper_mode": True})
    assert r.status_code == 200 and r.json()["state"] == "consent"
    assert engine.start_calls == 1
    s = app.state.store.get(r.json()["session_id"])
    assert s.lang == "en" and s.helper_mode and s.last_response is not None and s.last_seq == 0


def test_unknown_demo_script_rejected_known_accepted():
    client, app, _ = make_client()
    _err(client.post("/api/session", json={"demo_script_id": "NOPE"}), 422, "invalid_request")
    r = client.post("/api/session", json={"demo_script_id": "G1"})
    assert r.status_code == 200
    assert app.state.store.get(r.json()["session_id"]).demo_script_id == "G1"


def test_tester_tag_must_be_a_code():
    client, _, _ = make_client()
    _err(client.post("/api/session", json={"tester_tag": "Ram Kumar"}), 422, "invalid_request")
    assert client.post("/api/session", json={"tester_tag": "T3"}).status_code == 200


def test_demo_scripts_list():
    client, _, _ = make_client()
    r = client.get("/api/demo-scripts")
    assert r.status_code == 200
    [g1] = r.json()
    assert g1["id"] == "G1" and g1["expected_cause_id"] == "CAUSE_A" and g1["turns_misheard"] == []
    assert g1["turns"][0] == {"kind": "tile", "text": None, "confidence": None, "stt_source": "demo",
                              "tile_id": "yes", "control": None, "dtmf": None, "caption_en": None}
    assert g1["turns"][1]["caption_en"] == "Pension stopped"


def test_malformed_demo_script_fails_startup():
    import pytest
    from pydantic import ValidationError

    from _api_fakes import fake_knowledge
    from app.main import create_app

    kn = fake_knowledge()
    kn.demo_scripts = [{"id": "G9", "title_hi": "x", "title_en": "x", "expected_cause_id": "A",
                        "turns": [{"kind": "teleport"}]}]
    with pytest.raises(ValidationError):
        create_app(settings=Settings(), knowledge=kn)


def test_session_without_engine_is_json_error():
    from fastapi.testclient import TestClient

    from _api_fakes import fake_knowledge
    from app.main import create_app

    app = create_app(settings=Settings(), knowledge=fake_knowledge())
    app.state.engine = None
    _err(TestClient(app).post("/api/session", json={}), 500, "internal")


def test_outcome_counts_and_validates():
    client, _, _ = make_client()
    r = client.post("/api/outcome", json={"ref": "HS-7K3Q9", "cause_id": "CAUSE_A", "outcome": "resolved"})
    assert r.status_code == 204 and r.content == b""
    _err(client.post("/api/outcome", json={"ref": "HS-7K3Q9", "cause_id": "NOPE", "outcome": "resolved"}),
         422, "invalid_request")
    _err(client.post("/api/outcome", json={"ref": "123456789012", "cause_id": "CAUSE_A", "outcome": "resolved"}),
         422, "invalid_request")
    _err(client.post("/api/outcome", json={"ref": "HS-7K3Q9", "cause_id": "CAUSE_A", "outcome": "maybe"}),
         422, "invalid_request")
    assert client.get("/api/stats").json()["outcomes"] == {"resolved": 1}


def test_stats_empty_shape():
    client, _, _ = make_client()
    st = client.get("/api/stats").json()
    assert st["sessions_started"] == 0 and st["completion_rate"] == 0.0
    assert st["median_seconds_to_slip"] is None and st["by_tester_tag"] == {}


def test_health_reports_knowledge_version():
    client, _, _ = make_client()
    assert client.get("/api/health").json()["knowledge_version"] == "fakekn123456"


def test_debug_route_only_with_debug():
    client, _, _ = make_client()
    sid = client.post("/api/session", json={}).json()["session_id"]
    assert client.get(f"/api/debug/session/{sid}").status_code == 404
    dclient, _, _ = make_client(settings=Settings(debug=True))
    sid = dclient.post("/api/session", json={}).json()["session_id"]
    r = dclient.get(f"/api/debug/session/{sid}")
    assert r.status_code == 200 and r.json()["id"] == sid
    paths = dclient.get("/api/openapi.json").json()["paths"]
    assert not any("debug" in p for p in paths)


def test_providers_reports_degraded_and_fallback():
    from app.api.providers import build_providers

    s = Settings(sarvam_api_key="placeholder", gemini_api_key="placeholder")
    p = build_providers(s, ["sarvam_llm"])
    assert p.llm == "gemini" and p.degraded == ["sarvam_llm"] and p.stt == "sarvam"
    p = build_providers(s, ["sarvam_llm", "gemini_llm", "sarvam_tts"], has_clips=True)
    assert p.llm == "lexicon" and p.tts == "prerendered"
    p = build_providers(s, ["sarvam_tts"], has_clips=False)
    assert p.tts == "browser"


def test_providers_tts_depends_on_audio_manifest():
    from app.api.providers import NO_CLIPS_NOTE

    client, app, _ = make_client()  # fake knowledge has no audio_clips
    body = client.get("/api/providers").json()
    assert body["tts"] == "browser" and NO_CLIPS_NOTE in body["notes"]
    app.state.knowledge.audio_clips = frozenset({"prompts/greet.mp3"})
    body = client.get("/api/providers").json()
    assert body["tts"] == "prerendered" and NO_CLIPS_NOTE not in body["notes"]
    kclient, _, _ = make_client(settings=Settings(sarvam_api_key="placeholder"))
    body = kclient.get("/api/providers").json()
    assert body["tts"] == "sarvam" and NO_CLIPS_NOTE in body["notes"]


def test_session_lost_after_restart_is_404_for_turn():
    client, app, _ = make_client()
    sid = client.post("/api/session", json={}).json()["session_id"]
    app.state.store.delete(sid)
    _err(client.post("/api/turn", json=turn(sid, 1, tile_id="yes")), 404, "session_not_found")
    _err(client.get(f"/api/session/{sid}"), 404, "session_not_found")


def test_injected_clock_drives_session_ttl():
    """Sessions follow the app clock, not wall time (no test time bomb)."""
    from datetime import timedelta

    from _api_fakes import T0

    now = [T0 - timedelta(days=30)]
    client, app, _ = make_client(clock=lambda: now[0])
    sid = client.post("/api/session", json={}).json()["session_id"]
    assert client.post("/api/turn", json=turn(sid, 1, tile_id="yes")).status_code == 200
    now[0] += timedelta(hours=25)
    _err(client.post("/api/turn", json=turn(sid, 2, tile_id="yes")), 404, "session_not_found")


def test_stats_scenario_results(tmp_path):
    client, app, _ = make_client()
    app.state.scenario_results_path = tmp_path / "missing.json"
    assert client.get("/api/stats").json()["scenario_results"] == {}
    p = tmp_path / "scenario_results.json"
    p.write_text('{"passed": 40, "total": 42, "cause_accuracy": 0.952, "golden_accuracy": 1.0,'
                 ' "run_at": "2026-11-30T10:00:00Z", "transcript": "never shown", "x": null}')
    app.state.scenario_results_path = p
    assert client.get("/api/stats").json()["scenario_results"] == {
        "passed": 40, "total": 42, "cause_accuracy": 0.952, "golden_accuracy": 1.0, "run_at": "2026-11-30T10:00:00Z"}
    p.write_text("not json")
    assert client.get("/api/stats").json()["scenario_results"] == {}


def test_session_and_voice_endpoints_are_rate_limited():
    from fastapi.testclient import TestClient
    from app.api.limits import RateLimiter
    from app.main import create_app
    app = create_app()
    app.state.session_limiter = RateLimiter(2)
    app.state.voice_limiter = RateLimiter(1)
    c = TestClient(app)
    codes = [c.post("/api/session", json={}).status_code for _ in range(3)]
    assert codes[:2] == [200, 200] and codes[2] == 429
    v = [c.post("/api/tts", json={"text": "नमस्ते"}).status_code for _ in range(2)]
    assert v[1] == 429
