"""demo_scripts.yaml: shape (DemoScriptInfo/DemoTurn) and replay through the real engine."""
from datetime import timedelta

import pytest

from app.contracts import DemoScriptInfo, SessionCreateRequest, TurnRequest
from app.engine.state_machine import start, step

from .helpers import NOW, with_outage


def scripts(kn):
    return [DemoScriptInfo.model_validate(d) for d in kn.demo_scripts]


def replay(kn, turns):
    s, r = start(SessionCreateRequest(), kn, NOW, "demo")
    s, r = step(s, TurnRequest(session_id="demo", turn_id="c", seq=1, kind="tile", tile_id="yes"), kn, NOW,
                lambda: "HS-DEMO1")
    user_turns, to_decision, decision = 0, None, None
    for i, t in enumerate(turns):
        req = TurnRequest(session_id="demo", turn_id=f"d{i}", seq=i + 2,
                          **t.model_dump(exclude={"caption_en"}, exclude_none=True))
        s, r = step(s, req, kn, NOW + timedelta(seconds=i), lambda: "HS-DEMO1")
        if t.kind != "control":
            user_turns += 1
        if r.decision and to_decision is None:
            to_decision, decision = user_turns, r.decision.cause_id
    return decision, to_decision, r


def test_g1_to_g7_present(kn):
    assert [d.id for d in scripts(kn)] == [f"G{i}" for i in range(1, 8)]
    for d in scripts(kn):
        assert d.turns and d.turns_misheard and d.title_hi and d.title_en


@pytest.mark.parametrize("variant", ["turns", "turns_misheard"])
@pytest.mark.parametrize("gid", [f"G{i}" for i in range(1, 8)])
@pytest.mark.parametrize("outage", [False, True])
def test_script_replays_to_expected_cause(kn, gid, variant, outage):
    k = with_outage(kn) if outage else kn
    d = next(x for x in scripts(k) if x.id == gid)
    cause, n, last = replay(k, getattr(d, variant))
    assert cause == d.expected_cause_id
    assert last.screen.value == "slip"
    if variant == "turns" and not outage:
        assert n <= 6
