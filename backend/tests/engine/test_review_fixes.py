"""Regression tests for the bugs found in the 30 Nov full-code review."""

from app.engine.redact import redact

from .helpers import Conv


# 1. A widow mentioning her husband's death must not be sent to "wrongly marked dead".
def test_husband_death_is_not_marked_dead(kn):
    c = Conv(kn)
    c.say("Pati ki death ke baad vidhwa pension mili thi, ab teen mahine se nahi aayi")
    assert c.s.slots.marked_dead_or_moved != "yes"
    assert "dead" not in (c.s.slots.bank_said or [])


def test_husband_death_devanagari_is_not_marked_dead(kn):
    c = Conv(kn)
    c.say("पति की मृत्यु के बाद विधवा पेंशन मिलती थी, पति मर गए, अब नहीं आ रही")
    assert c.s.slots.marked_dead_or_moved != "yes"
    assert "dead" not in (c.s.slots.bank_said or [])


def test_record_shows_me_dead_still_detected(kn):
    c = Conv(kn)
    c.say("Meri budhapa pension band ho gayi, bank wale bole record mein mujhe mrit dikha diya")
    assert c.s.slots.marked_dead_or_moved == "yes" or "dead" in (c.s.slots.bank_said or [])


# 2. Skip on a confirm-fix or read-back step must not crash.
def test_skip_on_fix_since_does_not_crash(kn):
    c = Conv(kn)
    c.say("Meri budhapa pension teen mahine se nahi aayi")
    assert c.state == "confirm"
    c.tap("no")
    if "fix.since" in [o.id for o in c.r.options]:
        c.tap("fix.since")
    if "skip" in [x.value for x in c.r.controls]:
        r = c.ctrl("skip")
        assert r.state is not None


def test_skip_on_readback_does_not_crash(kn):
    c = Conv(kn)
    c.say("Meri budhapa pension teen mahine se nahi aayi, shayad sabki", conf=0.6)
    for _ in range(3):
        if c.state == "confirm":
            c.tap("yes")
    for _ in range(4):
        if c.state != "ask_q" or "skip" not in [x.value for x in c.r.controls]:
            break
        r = c.ctrl("skip")
        assert r.state is not None


# 3. Back right after "another problem? → yes" must not leave an empty slip screen.
def test_back_after_another_problem_is_not_empty_slip(kn):
    c = Conv(kn)
    c.say("Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi")
    c.tap("yes")
    c.tap("others_affected.yes")
    c.tap("make_slip")
    c.tap("another.no")
    c.tap("another.yes")
    assert c.state == "listen_story"
    c.ctrl("back")
    assert not (c.state == "slip" and c.s.decision is None), "back landed on a slip with no decision"
    if c.state == "slip":
        assert c.r.slip_url and c.s.ref


# 4. An Aadhaar spoken with filler words between the digit groups is redacted.
def test_aadhaar_with_words_between_groups_is_redacted():
    for text in ("mera aadhaar 1234 aur 5678 aur 9012 hai", "number 1234 phir 5678 phir 9012",
                 "aadhaar 1234 और 5678 और 9012"):
        out, found = redact(text)
        assert "5678" not in out and "1234" not in out, (text, out)
        assert found


def test_back_after_another_yes_on_slip_is_not_empty_slip(kn):
    c = Conv(kn)
    c.say("Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi")
    c.tap("yes")
    c.tap("others_affected.yes")
    c.tap("make_slip")
    assert c.state == "slip"
    c.tap("another.yes")
    c.ctrl("back")
    assert not (c.state == "slip" and c.s.decision is None), "back landed on a slip with no decision"
    if c.state == "slip":
        assert c.r.slip_url and c.s.ref


# The sensitive-number warning is spoken even when the same turn also carried story facts.
def test_sensitive_warning_spoken_with_facts(kn):
    c = Conv(kn)
    r = c.say("Meri budhapa pension nahi aayi, mera aadhaar 2345 6789 0123 hai")
    assert r.sensitive_interrupt
    assert "पूरा नंबर मत बोलिए" in r.prompt.text_hi
    assert c.state == "confirm"
    assert "6789" not in r.model_dump_json()


# An LLM-only "whole village" or "marked dead" is read back, never applied directly.
def test_llm_override_slots_are_capped():
    from app.engine.extract_llm import LLM_OVERRIDE_CAP, merge
    out = merge({}, {"others_affected": "yes", "marked_dead_or_moved": "yes",
                     "confidence": {"others_affected": 0.99, "marked_dead_or_moved": 0.95}})
    assert out["others_affected"][1] <= LLM_OVERRIDE_CAP < 0.8
    assert out["marked_dead_or_moved"][1] <= LLM_OVERRIDE_CAP


def test_back_after_another_yes_returns_to_previous_slip(kn):
    c = Conv(kn)
    c.say("Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi")
    c.tap("yes")
    c.tap("others_affected.yes")
    c.tap("make_slip")
    ref, cause = c.s.ref, c.cause
    c.tap("another.yes")
    assert c.state == "listen_story" and c.s.decision is None
    c.ctrl("back")
    assert c.state == "slip" and c.s.ref == ref and c.s.decision.cause_id == cause
    assert c.r.slip_url
    c.tap("another.yes")                      # and forward again works
    assert c.state == "listen_story" and c.s.decision is None


def test_since_this_month_is_one_month():
    from datetime import datetime, timezone
    from app.engine.numbers import parse_since_months
    now = datetime(2026, 11, 30, tzinfo=timezone.utc)
    assert parse_since_months("november se pension nahi aayi".split(), now) == 1
    assert parse_since_months("august se pension nahi aayi".split(), now) == 3
