"""questions.py: info gain, ≤3, documented order, never re-ask ≥0.8 slots."""
from app.contracts import Slots
from app.engine.questions import BY_ID, MAX_QUESTIONS, QUESTIONS, gain, next_question, ranked

from .helpers import NOW


def nq(kn, asked=(), **kw):
    q = next_question(Slots(**kw), list(asked), kn, NOW)
    return q.id if q else None


def test_pension_stopped_order(kn):
    base = dict(scheme="pension_oldage", symptom="stopped")
    assert nq(kn, **base) == "others_affected"
    assert nq(kn, ["others_affected"], others_affected="no", **base) == "life_cert_done"
    assert nq(kn, ["others_affected", "life_cert_done"], others_affected="no", **base) == "biometric_failed"


def test_pension_never_started_asks_bank_said_first(kn):
    assert nq(kn, scheme="pension_unknown", symptom="never_started") == "bank_said"


def test_lpg_asks_auth(kn):
    assert nq(kn, scheme="lpg", symptom="lpg_full_price") == "lpg_auth_done"
    assert nq(kn, scheme="lpg") == "lpg_symptom"


def test_pm_kisan_asks_ekyc(kn):
    assert nq(kn, scheme="pm_kisan", symptom="stopped") == "ekyc_done"


def test_max_three(kn):
    assert MAX_QUESTIONS == 3
    assert nq(kn, ["a", "b", "c"], scheme="pension_oldage", symptom="stopped") is None
    assert nq(kn, ["a", "b", "x:status", "x:fix:since"], scheme="pension_oldage", symptom="stopped") is not None


def test_never_reask_known_slot(kn):
    s = dict(scheme="pension_oldage", symptom="stopped", others_affected="no", confidence={"others_affected": 0.9})
    assert nq(kn, **s) != "others_affected"
    s["confidence"] = {"others_affected": 0.6}           # low-confidence slot may be re-asked
    assert "others_affected" in [q.id for _, _, q in ranked(Slots(**s), [], kn, NOW)]


def test_no_question_for_unknown_scheme(kn):
    assert nq(kn) is None


def test_lpg_never_gets_pension_questions(kn):
    ids = [q.id for _, _, q in ranked(Slots(scheme="lpg", symptom="lpg_full_price"), [], kn, NOW)]
    assert "life_cert_done" not in ids and "biometric_failed" not in ids


def test_gain_zero_without_candidates(kn):
    assert gain(BY_ID["others_affected"], []) == 0.0


def test_every_question_has_prompt_and_tiles(kn):
    for q in QUESTIONS:
        assert q.prompt_key in kn.prompts
        for tid, _ in q.tiles:
            assert f"tile.{tid}" in kn.prompts or f"tile.{tid.split('.')[-1]}" in kn.prompts, tid
