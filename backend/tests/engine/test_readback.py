"""DECISIONS #62: unsure hard overrides are read back; status matches 70–85 are read back."""
from app.contracts import Slots
from app.engine.decide import decide, decode_status

from .helpers import NOW, Conv


def test_decide_ignores_unsure_override(kn):
    s = Slots(scheme="pension_oldage", symptom="stopped", others_affected="yes", confidence={"others_affected": 0.6})
    d = decide(s, kn, NOW, False)
    assert d is None or d.hits[0].kind != "override"
    s = s.model_copy(update={"confidence": {"others_affected": 0.9}})
    assert decide(s, kn, NOW, False).cause_id == "STATE_SIDE_BLOCK"


def _q(kn):
    c = Conv(kn)
    c.say("Meri budhapa pension teen mahine se nahi aayi")
    c.tap("yes")
    return c


def test_hedged_others_yes_is_read_back_then_applied(kn):
    c = _q(kn)
    r = c.say("shayad sabki")                      # hedged → 0.6
    assert c.state == "ask_q" and r.prompt.key == "check.others_affected" and c.s.decision is None
    assert [o.id for o in r.options] == ["yes", "no"]
    c.say("haan ji")
    assert c.cause == "STATE_SIDE_BLOCK"


def test_read_back_no_clears_the_fact(kn):
    c = _q(kn)
    c.say("shayad sabki")
    c.tap("no")
    assert c.s.slots.others_affected == "unknown" and c.state == "ask_q" and c.question == "life_cert_done"


def test_low_asr_marked_dead_read_back(kn):
    c = Conv(kn)
    c.say("record mein mujhe mrit likh diya, pension band hai", conf=0.7)
    c.tap("yes")
    assert c.r.prompt.key == "check.marked_dead_or_moved"
    c.tap("yes")
    assert c.cause == "PEN_MARKED_DEAD_OR_MIGRATED"


def test_read_back_back_control(kn):
    c = _q(kn)
    c.say("shayad sabki")
    c.ctrl("back")
    assert c.question == "others_affected" and c.s.slots.others_affected == "unknown"


def test_confident_override_needs_no_read_back(kn):
    c = _q(kn)
    c.say("Haan, poore gaon ki")
    assert c.cause == "STATE_SIDE_BLOCK" and not any(a.startswith("x:check") for a in c.s.asked)


def test_status_bands(kn):
    assert decode_status("e KYC ka status No dikha raha", kn) == []
    weak = decode_status("e KYC ka status No dikha raha", kn, 70)
    assert weak and weak[0].cause_id == "PMK_EKYC_PENDING" and 70 <= weak[0].score < 85
    assert decode_status("hello world payment", kn, 70) == []


def _status_step(kn):
    c = Conv(kn, helper_mode=True)
    c.say("Inka PM kisan ka paisa nahi aaya")
    c.tap("yes")
    assert c.state == "status_text"
    return c


def test_status_70_85_read_back_yes(kn):
    c = _status_step(kn)
    r = c.status("e KYC ka status No dikha raha")
    assert c.state == "ask_q" and r.prompt.key == "check.status" and "e-KYC Status: No" in r.prompt.text_en
    c.tap("yes")
    assert c.cause == "PMK_EKYC_PENDING"


def test_status_70_85_read_back_no(kn):
    c = _status_step(kn)
    c.status("e KYC ka status No dikha raha")
    c.tap("no")
    assert c.s.slots.status_text_tags == [] and c.state in ("ask_q", "explain")


def test_status_85_applies_directly(kn):
    c = _status_step(kn)
    c.status("e-KYC Status: No")
    assert c.cause == "PMK_EKYC_PENDING"


def test_misspelt_polarity_word_reaches_read_back(kn):
    m = decode_status("account inoprative", kn, 70)
    assert m and m[0].cause_id == "BANK_KYC_FROZEN"
