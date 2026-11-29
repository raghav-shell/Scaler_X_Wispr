"""Fakes for the platform router tests (owner: platform-engineer).

A tiny deterministic engine + knowledge with the PHASE1_INTERFACES §2 signatures,
so router behaviour (locking, idempotency, seq, LLM, stats, logs) is tested
independently of the real engine.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient

from app.api.deps import EnginePort
from app.config import Settings
from app.contracts import (
    Decision, Prompt, Screen, Session, SessionCreateRequest, State, Tile, TurnRequest, TurnResponse,
)
from app.main import create_app
from app.providers.base import BreakerRegistry, LLMProvider, LLMRequest, LLMRouter

T0 = datetime(2026, 11, 29, 10, 0, tzinfo=timezone.utc)
_DIGITS = re.compile(r"\d{9,}")


def fake_redact(text: str) -> tuple[str, bool]:
    clean, n = _DIGITS.subn("[REDACTED]", text)
    return clean, n > 0


class FakeEngine:
    """consent → listen_story → (tile "decide") explain with a decision; tile "boom" raises."""

    def __init__(self) -> None:
        self.start_calls = 0
        self.step_calls = 0
        self.llm_slots_seen: list[Any] = []
        self.texts_seen: list[str | None] = []

    def _resp(self, session: Session, state: State, screen: Screen, key: str, **kw: Any) -> TurnResponse:
        return TurnResponse(session_id=session.id, seq=session.last_seq, state=state, screen=screen,
                            prompt=Prompt(key=key, text_hi=key, text_en=key), **kw)

    def start(self, req: SessionCreateRequest, kn: Any, now: datetime, session_id: str):
        self.start_calls += 1
        s = Session(id=session_id, created_at=now, updated_at=now, lang=req.lang, helper_mode=req.helper_mode,
                    channel=req.channel, tester_tag=req.tester_tag, demo_script_id=req.demo_script_id)
        r = self._resp(s, State.CONSENT, Screen.consent, "consent",
                       options=[Tile(id="yes", label_hi="h", label_en="y", icon="check")])
        return s, r

    def step(self, session: Session, req: TurnRequest, kn: Any, now: datetime, new_ref, llm_slots=None):
        self.step_calls += 1
        self.llm_slots_seen.append(llm_slots)
        self.texts_seen.append(req.text)
        session.retries += 1  # mutate in place: the router must have passed a copy
        if req.tile_id == "boom":
            raise RuntimeError("engine bug")
        sensitive = bool(req.text and _DIGITS.search(req.text))
        if req.tile_id == "decide":
            session.state = State.EXPLAIN
            session.ref = new_ref()
            session.decision = Decision(cause_id="CAUSE_A", confidence=0.9, low_confidence=False, verified=True)
            r = self._resp(session, State.EXPLAIN, Screen.explanation, "explain_ready",
                           decision=session.decision, slip_url=f"/api/case/{session.id}/slip.pdf")
            return session, r
        session.state = State.LISTEN_STORY
        return session, self._resp(session, State.LISTEN_STORY, Screen.tell, "ask_story",
                                   sensitive_interrupt=sensitive)


def fake_knowledge() -> SimpleNamespace:
    def cause(cid: str):
        if cid not in {"CAUSE_A", "UNKNOWN_GENERAL_CHECK"}:
            raise KeyError(cid)
        return SimpleNamespace(id=cid)

    return SimpleNamespace(
        version="fakekn123456",
        demo_scripts=[{"id": "G1", "title_hi": "पेंशन", "title_en": "Pension", "description_en": "d",
                       "expected_cause_id": "CAUSE_A",
                       "turns": [{"kind": "tile", "tile_id": "yes"},
                                 {"kind": "speech", "text": "pension band", "caption_en": "Pension stopped"}],
                       "extra_key_ignored": 1}],
        cause=cause,
    )


class RecordingLLM(LLMProvider):
    name = "sarvam"
    breaker_name = "sarvam_llm"

    def __init__(self, reply: dict | None = None, fail: bool = False, delay: float = 0.0) -> None:
        self.reply = reply if reply is not None else {"scheme": "pension_oldage"}
        self.fail = fail
        self.delay = delay
        self.requests: list[LLMRequest] = []

    async def extract(self, req: LLMRequest):
        import asyncio

        self.requests.append(req)
        if self.delay:
            await asyncio.sleep(self.delay)
        if self.fail:
            raise RuntimeError("provider down")
        return dict(self.reply)


def make_client(engine: FakeEngine | None = None, llm_provider: LLMProvider | None = None,
                settings: Settings | None = None, timeout_s: float = 4.0, clock=None, tmp_static=None):
    engine = engine or FakeEngine()
    breakers = BreakerRegistry()
    llm = LLMRouter([llm_provider] if llm_provider else [], breakers, timeout_s=timeout_s)
    port = EnginePort(start=engine.start, step=engine.step, redact=fake_redact)
    app = create_app(settings=settings or Settings(), static_dir=tmp_static, knowledge=fake_knowledge(),
                     engine=port, llm=llm, clock=clock or (lambda: T0))
    app.state.breakers = breakers
    return TestClient(app), app, engine


_counter = {"n": 0}


def turn(sid: str, seq: int, turn_id: str | None = None, **kw: Any) -> dict:
    _counter["n"] += 1
    body = {"session_id": sid, "turn_id": turn_id or f"t{_counter['n']}", "seq": seq, "kind": "tile"}
    body.update(kw)
    return body
