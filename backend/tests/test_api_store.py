"""SessionStore (memory | SQLite) and StatsStore (docs/03 §3.4, §14)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.contracts import Decision, Prompt, Screen, Session, Slots, State, TurnResponse
from app.store.sessions import MemorySessionStore, SQLiteSessionStore, make_store, open_sqlite
from app.store.stats import StatsStore

T0 = datetime(2026, 11, 29, tzinfo=timezone.utc)


def _rich_session(sid="s1", at=T0) -> Session:
    slots = Slots(scheme="pension_oldage", symptom="stopped", since_months=3, bank_said=["kyc"],
                  confidence={"scheme": 0.9})
    resp = TurnResponse(session_id=sid, seq=2, state=State.CONFIRM, screen=Screen.confirm,
                        prompt=Prompt(key="confirm", text_hi="ह", text_en="e"))
    return Session(id=sid, created_at=at, updated_at=at, state=State.CONFIRM, slots=slots, asked=["scheme"],
                   undo_stack=[(State.LISTEN_STORY, Slots(), []), (State.ASK_SCHEME, slots, ["scheme"])],
                   decision=Decision(cause_id="X", confidence=0.7, low_confidence=False, verified=True),
                   ref="HS-AB234", last_turn_id="t2", last_seq=2, last_response=resp, tester_tag="T1")


def test_sqlite_round_trip_and_persistence(tmp_path):
    db = str(tmp_path / "sub" / "app.db")
    store = SQLiteSessionStore(db, clock=lambda: T0)
    s = _rich_session()
    store.put(s)
    got = store.get("s1")
    assert got == s
    assert got.undo_stack[0][0] is State.LISTEN_STORY and isinstance(got.undo_stack[1][1], Slots)
    # A new store on the same file (server restart) still has it.
    again = SQLiteSessionStore(db, clock=lambda: T0)
    assert again.get("s1") == s and len(again) == 1


def test_sqlite_ttl_and_purge(tmp_path):
    now = [T0]
    store = SQLiteSessionStore(str(tmp_path / "a.db"), ttl_hours=24, clock=lambda: now[0])
    store.put(_rich_session("old", T0))
    store.put(_rich_session("new", T0 + timedelta(hours=20)))
    now[0] = T0 + timedelta(hours=25)
    assert store.get("old") is None
    assert store.purge_expired() == 0 and store.get("new") is not None


def test_memory_purge_and_lock():
    now = [T0]
    store = MemorySessionStore(ttl_hours=1, clock=lambda: now[0])
    store.put(_rich_session("a"))
    lk = store.lock("a")
    assert store.lock("a") is lk
    now[0] += timedelta(hours=2)
    assert store.purge_expired() == 1 and len(store) == 0 and "a" not in store._locks


def test_make_store_unusable_path_falls_back_to_memory(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    store = make_store(24, str(blocker / "nested" / "x.db"))
    assert isinstance(store, MemorySessionStore)


def test_stats_memory_and_sqlite_agree(tmp_path):
    conn = open_sqlite(str(tmp_path / "s.db"))
    for st in (StatsStore(), StatsStore(conn)):
        st.session_started("T1")
        st.session_started(None)
        st.turn("speech", "T1")
        st.turn("tile", "T1")
        st.turn("control", "T1")
        st.turn("status_text", None)
        st.session_completed("CAUSE_A", 100.0, 5, "T1")
        st.session_completed("CAUSE_B", 50.0, 3, None)
        st.fallback("llm_timeout")
        st.outcome("resolved")
        snap = st.snapshot()
        assert snap.sessions_started == 2 and snap.sessions_completed == 2 and snap.completion_rate == 1.0
        assert snap.median_seconds_to_slip == 75.0 and snap.median_turns == 4.0
        assert snap.input_mode_share == {"tiles": 0.333, "typed": 0.333, "voice": 0.333}
        assert snap.cause_distribution == {"CAUSE_A": 1, "CAUSE_B": 1}
        assert snap.fallback_counts == {"llm_timeout": 1} and snap.outcomes == {"resolved": 1}
        assert set(snap.by_tester_tag) == {"T1"}
        t1 = snap.by_tester_tag["T1"]
        assert t1.sessions_started == 1 and t1.median_turns == 5.0 and t1.input_mode_share == {"tiles": 0.5, "voice": 0.5}
    # SQLite stats survive a restart.
    assert StatsStore(conn).snapshot().sessions_started == 2


def test_app_uses_sqlite_when_session_db_set(tmp_path):
    from _api_fakes import FakeEngine, fake_knowledge
    from fastapi.testclient import TestClient

    from app.api.deps import EnginePort
    from app.config import Settings
    from app.main import create_app

    db = str(tmp_path / "app.db")
    eng = FakeEngine()

    def build():
        return TestClient(create_app(settings=Settings(session_db=db), knowledge=fake_knowledge(),
                                     engine=EnginePort(start=eng.start, step=eng.step)))

    c = build()
    sid = c.post("/api/session", json={}).json()["session_id"]
    c2 = build()  # "restart"
    assert c2.get(f"/api/session/{sid}").status_code == 200
    assert c2.get("/api/stats").json()["sessions_started"] == 1
