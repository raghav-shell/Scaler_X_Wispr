"""POST /api/turn router semantics (docs/03 §3.4, §12, §14) against a fake engine."""

from __future__ import annotations

import asyncio
import json
import logging

import httpx

from _api_fakes import FakeEngine, RecordingLLM, make_client, turn
from app.api import turn as turn_module
from app.contracts import State


def _start(client, **kw):
    r = client.post("/api/session", json=kw)
    assert r.status_code == 200, r.text
    return r.json()["session_id"]


def _err(resp, status, code):
    assert resp.status_code == status, resp.text
    assert resp.json()["error"]["code"] == code


def test_unknown_session_404_and_no_lock_created():
    client, app, _ = make_client()
    _err(client.post("/api/turn", json=turn("nope", 1)), 404, "session_not_found")
    assert "nope" not in app.state.store._locks


def test_turn_happy_path_stamps_turn_id_and_seq():
    client, app, engine = make_client()
    sid = _start(client)
    r = client.post("/api/turn", json=turn(sid, 1, "a1", tile_id="yes"))
    body = r.json()
    assert r.status_code == 200
    assert body["turn_id"] == "a1" and body["seq"] == 1 and body["state"] == "listen_story"
    s = app.state.store.get(sid)
    assert s.last_turn_id == "a1" and s.last_seq == 1 and s.last_response.turn_id == "a1"
    assert client.get(f"/api/session/{sid}").json() == body


def test_same_turn_id_returns_cached_response_without_rerunning_engine():
    client, _, engine = make_client()
    sid = _start(client)
    first = client.post("/api/turn", json=turn(sid, 1, "dup", tile_id="yes")).json()
    again = client.post("/api/turn", json=turn(sid, 1, "dup", tile_id="yes"))
    assert again.status_code == 200 and again.json() == first
    assert engine.step_calls == 1


def test_stale_seq_is_409():
    client, _, engine = make_client()
    sid = _start(client)
    client.post("/api/turn", json=turn(sid, 2, tile_id="yes"))
    _err(client.post("/api/turn", json=turn(sid, 2, tile_id="yes")), 409, "stale_turn")
    _err(client.post("/api/turn", json=turn(sid, 1, tile_id="yes")), 409, "stale_turn")
    _err(client.post("/api/turn", json=turn(sid, 0, tile_id="yes")), 409, "stale_turn")
    assert client.post("/api/turn", json=turn(sid, 3, tile_id="yes")).status_code == 200
    assert engine.step_calls == 2


def test_engine_error_is_500_and_session_untouched():
    client, app, _ = make_client()
    sid = _start(client)
    before = app.state.store.get(sid).model_dump()
    _err(client.post("/api/turn", json=turn(sid, 1, tile_id="boom")), 500, "internal")
    assert app.state.store.get(sid).model_dump() == before  # engine mutated a copy only


def test_invalid_turn_is_422():
    client, _, _ = make_client()
    sid = _start(client)
    _err(client.post("/api/turn", json={"session_id": sid, "turn_id": "x", "seq": 1, "kind": "nope"}),
         422, "invalid_request")
    _err(client.post("/api/turn", json={**turn(sid, 1), "extra": 1}), 422, "invalid_request")


def test_concurrent_duplicate_turns_run_engine_once():
    """Two copies of the same turn racing (flaky network): lock + idempotency → one step."""
    provider = RecordingLLM(delay=0.05)
    client, app, engine = make_client(llm_provider=provider)
    sid = _start(client)

    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as ac:
            body = turn(sid, 1, "race", kind="speech", text="pension nahi aayi", stt_source="webspeech")
            return await asyncio.gather(ac.post("/api/turn", json=body), ac.post("/api/turn", json=body))

    # The session is in CONSENT; put it in LISTEN_STORY so the LLM (slow) is called.
    s = app.state.store.get(sid)
    app.state.store.put(s.model_copy(update={"state": State.LISTEN_STORY}))
    r1, r2 = asyncio.run(go())
    assert r1.status_code == r2.status_code == 200
    assert r1.json() == r2.json()
    assert engine.step_calls == 1 and len(provider.requests) == 1


def test_concurrent_different_turns_are_serialised():
    provider = RecordingLLM(delay=0.05)
    client, app, engine = make_client(llm_provider=provider)
    sid = _start(client)
    s = app.state.store.get(sid)
    app.state.store.put(s.model_copy(update={"state": State.LISTEN_STORY}))

    async def go():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as ac:
            a = turn(sid, 1, kind="speech", text="pehli baat", stt_source="webspeech")
            b = turn(sid, 2, kind="speech", text="doosri baat", stt_source="webspeech")
            return await asyncio.gather(ac.post("/api/turn", json=a), ac.post("/api/turn", json=b))

    r1, r2 = asyncio.run(go())
    codes = sorted([r1.status_code, r2.status_code])
    # Either order is valid: seq 1 then 2 (both 200), or 2 first and then 1 is stale (409).
    assert codes in ([200, 200], [200, 409])
    assert app.state.store.get(sid).last_seq == 2


# ───────────────────────────── LLM path ─────────────────────────────

def _story_session(client, app, **kw):
    sid = _start(client, **kw)
    s = app.state.store.get(sid)
    app.state.store.put(s.model_copy(update={"state": State.LISTEN_STORY}))
    return sid


def test_llm_gets_redacted_text_only_and_slots_reach_engine():
    provider = RecordingLLM(reply={"scheme": "pension_oldage"})
    client, app, engine = make_client(llm_provider=provider)
    sid = _story_session(client, app)
    r = client.post("/api/turn", json=turn(sid, 1, kind="speech", stt_source="webspeech",
                                           text="mera number 123456789012 pension nahi aayi"))
    assert r.status_code == 200
    assert len(provider.requests) == 1
    sent = provider.requests[0].user
    assert "123456789012" not in sent and "[REDACTED]" in sent
    assert engine.llm_slots_seen[-1] == {"scheme": "pension_oldage"}


def test_no_llm_for_tiles_demo_or_keyless():
    provider = RecordingLLM()
    client, app, engine = make_client(llm_provider=provider)
    sid = _story_session(client, app)
    client.post("/api/turn", json=turn(sid, 1, tile_id="yes"))
    sid2 = _story_session(client, app, demo_script_id="G1")
    client.post("/api/turn", json=turn(sid2, 1, kind="speech", text="pension", stt_source="demo"))
    assert provider.requests == []
    client2, app2, engine2 = make_client()  # no provider at all
    sid3 = _story_session(client2, app2)
    assert client2.post("/api/turn", json=turn(sid3, 1, kind="speech", text="pension")).status_code == 200
    assert engine2.llm_slots_seen == [None]


def test_llm_timeout_falls_back_and_breaker_trips_after_three():
    provider = RecordingLLM(delay=0.2)
    client, app, engine = make_client(llm_provider=provider, timeout_s=0.02)
    sid = _story_session(client, app)
    for seq in (1, 2, 3):
        app.state.store.put(app.state.store.get(sid).model_copy(update={"state": State.LISTEN_STORY}))
        r = client.post("/api/turn", json=turn(sid, seq, kind="speech", text="pension nahi aayi"))
        assert r.status_code == 200
    assert engine.llm_slots_seen == [None, None, None]
    prov = client.get("/api/providers").json()
    assert "sarvam_llm" in prov["degraded"]
    # Degraded: the next eligible turn makes no provider call at all.
    app.state.store.put(app.state.store.get(sid).model_copy(update={"state": State.LISTEN_STORY}))
    client.post("/api/turn", json=turn(sid, 4, kind="speech", text="pension nahi aayi"))
    assert len(provider.requests) == 3
    fb = client.get("/api/stats").json()["fallback_counts"]
    assert fb.get("llm_timeout") == 3 and fb.get("llm_degraded") == 1


def test_llm_error_falls_back():
    client, app, engine = make_client(llm_provider=RecordingLLM(fail=True))
    sid = _story_session(client, app)
    assert client.post("/api/turn", json=turn(sid, 1, kind="speech", text="pension")).status_code == 200
    assert engine.llm_slots_seen == [None]


# ───────────────────────────── side effects ─────────────────────────────

def test_decision_triggers_background_prerender_once(monkeypatch):
    calls = []
    monkeypatch.setattr(turn_module, "_find_prerender", lambda: lambda s, kn: calls.append(s.id))
    client, app, _ = make_client()
    sid = _start(client)
    r = client.post("/api/turn", json=turn(sid, 1, tile_id="decide")).json()
    assert r["decision"]["cause_id"] == "CAUSE_A"
    assert app.state.store.get(sid).ref.startswith("HS-")
    assert calls == [sid]
    client.post("/api/turn", json=turn(sid, 2, tile_id="yes"))  # decision unchanged → no re-render
    assert calls == [sid]


def test_prerender_failure_does_not_break_the_turn(monkeypatch):
    def boom(session, kn):
        raise RuntimeError("weasyprint")

    monkeypatch.setattr(turn_module, "_find_prerender", lambda: boom)
    client, _, _ = make_client()
    sid = _start(client)
    # TestClient runs background tasks inline; a failing task must not crash the app.
    try:
        r = client.post("/api/turn", json=turn(sid, 1, tile_id="decide"))
        assert r.status_code == 200
    except RuntimeError:
        raise AssertionError("background prerender error leaked")


def test_turn_log_line_has_fields_and_no_text(caplog):
    client, app, _ = make_client()
    sid = _start(client)
    logger = logging.getLogger("app.request")
    logger.addHandler(caplog.handler)
    try:
        client.post("/api/turn", json=turn(sid, 1, kind="speech", text="mera aadhaar 123456789012 hai",
                                           stt_source="webspeech"))
        client.post("/api/turn", json=turn(sid, 2, tile_id="decide"))
    finally:
        logger.removeHandler(caplog.handler)
    lines = [r.getMessage() for r in caplog.records if r.name == "app.request"]
    assert not any("123456789012" in ln or "aadhaar" in ln for ln in lines)
    events = [json.loads(ln) for ln in lines]
    turns = [e for e in events if e["event"] == "turn"]
    assert len(turns) == 2
    for key in ("session_id", "seq", "state_from", "state_to", "event_kind", "stt_source",
                "providers_used", "latency_ms", "cause_id", "sensitive"):
        assert key in turns[0]
    assert turns[0]["sensitive"] is True and turns[0]["providers_used"] == ["lexicon"]
    assert turns[1]["cause_id"] == "CAUSE_A" and turns[1]["state_to"] == "explain"


def test_stats_count_turns_and_completion():
    client, _, _ = make_client()
    sid = _start(client, tester_tag="T3")
    client.post("/api/turn", json=turn(sid, 1, kind="speech", text="pension"))
    client.post("/api/turn", json=turn(sid, 2, tile_id="decide"))
    st = client.get("/api/stats").json()
    assert st["sessions_started"] == 1 and st["sessions_completed"] == 1
    assert st["completion_rate"] == 1.0
    assert st["cause_distribution"] == {"CAUSE_A": 1}
    assert st["input_mode_share"] == {"tiles": 0.5, "voice": 0.5}
    assert st["median_turns"] == 2.0 and st["median_seconds_to_slip"] == 0.0
    assert st["by_tester_tag"]["T3"]["sessions_completed"] == 1


def test_rate_limit_60_per_minute():
    client, app, _ = make_client()
    sid = _start(client)
    clock = [0.0]
    app.state.turn_limiter._clock = lambda: clock[0]
    codes = [client.post("/api/turn", json=turn(sid, i, tile_id="yes")).status_code for i in range(1, 62)]
    assert codes[:60] == [200] * 60
    assert codes[60] == 429
    _err(client.post("/api/turn", json=turn(sid, 99, tile_id="yes")), 429, "rate_limited")
    clock[0] += 5.0  # refills 1 token/s
    assert client.post("/api/turn", json=turn(sid, 100, tile_id="yes")).status_code == 200


def test_body_over_64kb_rejected():
    client, _, _ = make_client()
    sid = _start(client)
    big = {"session_id": sid, "turn_id": "x", "seq": 1, "kind": "text", "text": "a" * 70_000}
    _err(client.post("/api/turn", json=big), 413, "invalid_request")
    # Streamed body without Content-Length is counted too.
    def gen():
        yield b'{"session_id": "' + sid.encode() + b'", "pad": "'
        for _ in range(80):
            yield b"x" * 1024
        yield b'"}'
    r = client.post("/api/turn", content=gen(), headers={"content-type": "application/json"})
    _err(r, 413, "invalid_request")


def test_fake_engine_marks_copy():
    """Sanity: the router hands the engine a deep copy (FakeEngine mutates `retries`)."""
    client, app, engine = make_client()
    sid = _start(client)
    client.post("/api/turn", json=turn(sid, 1, tile_id="yes"))
    assert isinstance(engine, FakeEngine) and app.state.store.get(sid).retries == 1


def _last4_redact(text):
    import re as _re
    return _re.sub(r"\d{12}", lambda m: f"[REDACTED_LAST4:{m.group()[-4:]}]", text), True


def _client_with(build, provider):
    from app.api.deps import EnginePort
    from app.config import Settings
    from app.main import create_app
    from app.providers.base import BreakerRegistry, LLMRouter
    from _api_fakes import T0, fake_knowledge
    from fastapi.testclient import TestClient

    eng = FakeEngine()
    port = EnginePort(start=eng.start, step=eng.step, redact=_last4_redact, build_llm_request=build)
    app = create_app(settings=Settings(), knowledge=fake_knowledge(), engine=port,
                     llm=LLMRouter([provider], BreakerRegistry()), clock=lambda: T0)
    return TestClient(app), app, eng


def test_failing_llm_request_builder_skips_llm():
    def broken(clean, session, kn):
        raise RuntimeError("builder bug")

    provider = RecordingLLM()
    client, app, eng = _client_with(broken, provider)
    sid = _story_session(client, app)
    r = client.post("/api/turn", json=turn(sid, 1, kind="speech", text="aadhaar 123456789012 pension band"))
    assert r.status_code == 200 and provider.requests == [] and eng.llm_slots_seen == [None]
    assert client.get("/api/stats").json()["fallback_counts"].get("llm_request_failed") == 1


def test_llm_never_receives_last4_digits():
    from app.providers.base import LLMRequest, default_llm_request

    seen = []

    def builder(clean, session, kn):
        seen.append(clean)
        return LLMRequest(system="s", user=clean)

    provider = RecordingLLM()
    client, app, _ = _client_with(builder, provider)
    sid = _story_session(client, app)
    assert client.post("/api/turn", json=turn(sid, 1, kind="speech",
                                              text="aadhaar 123456789012 pension band")).status_code == 200
    sent = provider.requests[0].user
    assert "9012" not in sent and "REDACTED_LAST4" not in sent and "[REDACTED]" in sent
    assert "9012" not in seen[0]
    # The default request strips markers itself too (defence in depth).
    d = default_llm_request("aadhaar [REDACTED_LAST4:9012] aur 5678").user
    assert "9012" not in d and "5678" not in d and "REDACTED_LAST4" not in d


def test_lang_switch_on_decided_session_rerenders(monkeypatch):
    calls = []
    monkeypatch.setattr(turn_module, "_find_prerender", lambda: lambda s, kn: calls.append(s.lang))
    client, app, engine = make_client()
    sid = _start(client)
    client.post("/api/turn", json=turn(sid, 1, tile_id="decide"))
    assert calls == ["hi"]
    orig = engine.step

    def switching(session, req, kn, now, new_ref, llm_slots=None):
        s, r = orig(session, req, kn, now, new_ref, llm_slots)
        s.lang = "en"
        return s, r

    app.state.engine = app.state.engine.__class__(start=engine.start, step=switching, redact=None)
    client.post("/api/turn", json=turn(sid, 2, kind="control", control="switch_lang"))
    assert calls == ["hi", "en"]
