"""Shared drivers for engine tests (pure engine, fixed clock, deterministic refs)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.contracts import SessionCreateRequest, TurnRequest
from app.engine.state_machine import start, step
from app.knowledge import Outage

NOW = datetime(2026, 11, 29, 5, 0, tzinfo=timezone.utc)


def with_outage(kn, status="active", last_verified="2026-11-28", state="odisha"):
    o = Outage(id="TEST_OD_OUTAGE", state=state, schemes=["pension_*"], since="2026-04",
               summary_hi="परीक्षण", summary_en="test entry", source=kn.outages[0].source if kn.outages else "S_101_ODISHA",
               status=status, last_verified=last_verified)
    return kn.model_copy(update={"outages": [o]})


class Conv:
    def __init__(self, kn, consent=True, **session):
        self.kn, self.seq, self.refs = kn, 0, 0
        self.s, self.r = start(SessionCreateRequest(**session), kn, NOW, "sid-test")
        self.history = [self.r]
        self.user_turns = 0
        if consent:
            self.tap("yes", count=False)

    def new_ref(self):
        self.refs += 1
        return f"HS-T{self.refs:04d}"

    def send(self, count=True, **kw):
        self.seq += 1
        req = TurnRequest(session_id="sid-test", turn_id=f"t{self.seq}", seq=self.seq, **kw)
        before = self.s.model_copy(deep=True)
        self.s, self.r = step(self.s, req, self.kn, NOW + timedelta(seconds=10 * self.seq), self.new_ref)
        assert self.s.model_dump() != {} and before is not None
        if count:
            self.user_turns += 1
        self.history.append(self.r)
        return self.r

    def say(self, text, conf=0.92, **kw):
        return self.send(kind="speech", text=text, confidence=conf, stt_source="demo", **kw)

    def type(self, text):
        return self.send(kind="text", text=text, stt_source="typed")

    def status(self, text):
        return self.send(kind="status_text", text=text)

    def tap(self, tile_id, count=True):
        ids = [o.id for o in self.r.options]
        assert tile_id in ids, f"{tile_id} not in {ids} (state {self.r.state.value})"
        return self.send(count=count, kind="tile", tile_id=tile_id)

    def ctrl(self, control):
        return self.send(count=False, kind="control", control=control)

    @property
    def state(self):
        return self.r.state.value

    @property
    def question(self):
        return self.r.prompt.key[2:] if self.r.prompt.key.startswith("q.") else None

    @property
    def cause(self):
        return self.s.decision.cause_id if self.s.decision else None
