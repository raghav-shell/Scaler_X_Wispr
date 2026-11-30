"""decide.py: each cause's minimal trigger, contradictions, overrides, outages, trace, fallback."""
import pytest

from app.contracts import Slots
from app.engine.decide import decide, decode_status, evaluate

from .helpers import NOW, with_outage


def d(kn, final=True, **kw):
    return decide(Slots(**kw), kn, NOW, final)


MINIMAL = [
    ("AADHAAR_NOT_SEEDED_NPCI", dict(scheme="pension_unknown", symptom="never_started", bank_said=["aadhaar"])),
    ("AADHAAR_MAPPED_OTHER_ACCOUNT", dict(scheme="pension_unknown", symptom="stopped", account_changed="yes")),
    ("BANK_KYC_FROZEN", dict(scheme="pension_unknown", symptom="credited_cant_withdraw")),
    ("ACCOUNT_CLOSED_OR_INVALID", dict(scheme="pension_unknown", symptom="stopped", account_closed="yes")),
    ("NAME_DOB_MISMATCH", dict(scheme="pension_unknown", symptom="stopped", name_mismatch="yes")),
    ("PEN_LIFE_CERT_NOT_RECORDED", dict(scheme="pension_oldage", symptom="stopped", life_cert_done="no", biometric_failed="no")),
    ("PEN_BIOMETRIC_FAIL_VERIFICATION", dict(scheme="pension_oldage", symptom="stopped", biometric_failed="finger")),
    ("PEN_MARKED_DEAD_OR_MIGRATED", dict(scheme="pension_oldage", symptom="stopped", marked_dead_or_moved="yes")),
    ("STATE_SIDE_BLOCK", dict(scheme="pension_oldage", symptom="stopped", others_affected="yes")),
    ("LPG_NOT_AUTHENTICATED", dict(scheme="lpg", symptom="lpg_full_price", lpg_auth_done="no")),
    ("LPG_AUTH_FAILING", dict(scheme="lpg", symptom="lpg_full_price", lpg_auth_done="tried_failed")),
    ("LPG_SUBSIDY_NOT_CREDITED", dict(scheme="lpg", symptom="lpg_subsidy_missing", lpg_auth_done="yes")),
    ("LPG_CONNECTION_LOCKED", dict(scheme="lpg", symptom="lpg_booking_blocked", lpg_auth_done="no")),
    ("PMK_EKYC_PENDING", dict(scheme="pm_kisan", symptom="stopped", ekyc_done="no")),
    ("PMK_LAND_SEEDING_PENDING", dict(scheme="pm_kisan", symptom="stopped", land_seeded="no")),
    ("SCH_LINKED_NOT_SEEDED", dict(scheme="scholarship", symptom="stopped")),
]


@pytest.mark.parametrize("cause,slots", MINIMAL, ids=[c for c, _ in MINIMAL])
def test_minimal_trigger(kn, cause, slots):
    dec = d(kn, **slots)
    assert dec.cause_id == cause and not dec.low_confidence
    assert dec.hits and dec.hits[0].cause_id == cause


def test_every_cause_covered(kn):
    assert {c for c, _ in MINIMAL} | {"UNKNOWN_GENERAL_CHECK"} == {c.id for c in kn.causes}


def test_no_facts_is_none_unless_final(kn):
    assert d(kn, final=False, scheme="pension_oldage", symptom="stopped") is None
    fb = d(kn, final=True, scheme="pension_oldage", symptom="stopped")
    assert fb.cause_id == "UNKNOWN_GENERAL_CHECK" and fb.low_confidence and len(fb.alternatives) >= 2


def test_unknown_scheme_never_decides_early(kn):
    assert d(kn, final=False, symptom="credited_cant_withdraw") is None


def test_low_confidence_fallback_lists_candidates_sorted(kn):
    dec = d(kn, scheme="pension_unknown", symptom="never_started", account_closed="yes")
    assert dec.low_confidence and dec.alternatives   # the asserts below must actually run
    if dec.low_confidence:
        assert dec.cause_id == "UNKNOWN_GENERAL_CHECK"
        confs = [a.confidence for a in dec.alternatives]
        assert confs == sorted(confs, reverse=True)
        assert all(a.check_hi == (kn.cause(a.cause_id).check or kn.cause(a.cause_id).ask).hi for a in dec.alternatives)


def test_contradicts_eliminates(kn):
    ev = evaluate(Slots(scheme="pension_unknown", symptom="stopped", account_changed="yes", account_closed="yes"), kn, NOW)
    ids = [s.cause.id for s in ev.candidates]
    assert "AADHAAR_MAPPED_OTHER_ACCOUNT" not in ids and "ACCOUNT_CLOSED_OR_INVALID" in ids
    assert any(h.kind == "contradicts" and h.cause_id == "AADHAAR_MAPPED_OTHER_ACCOUNT" for h in ev.eliminated)
    ev = evaluate(Slots(scheme="lpg", symptom="lpg_full_price", lpg_auth_done="yes"), kn, NOW)
    assert "LPG_NOT_AUTHENTICATED" not in [s.cause.id for s in ev.candidates]


def test_override_order_state_side_before_marked_dead(kn):
    dec = d(kn, scheme="pension_oldage", others_affected="yes", marked_dead_or_moved="yes")
    assert dec.cause_id == "STATE_SIDE_BLOCK" and dec.hits[0].kind == "override"


def test_marked_dead_override_beats_strong_scores(kn):
    dec = d(kn, final=False, scheme="pension_oldage", symptom="credited_cant_withdraw", bank_said=["kyc"],
            marked_dead_or_moved="yes")
    assert dec.cause_id == "PEN_MARKED_DEAD_OR_MIGRATED"


def test_marked_dead_not_for_lpg(kn):
    assert d(kn, final=False, scheme="lpg", symptom="lpg_full_price", marked_dead_or_moved="yes") is None


def test_outage_fresh_overrides(kn):
    k = with_outage(kn)
    dec = decide(Slots(scheme="pension_oldage", symptom="stopped", state_code="odisha"), k, NOW, False)
    assert dec.cause_id == "STATE_SIDE_BLOCK"
    hit = [h for h in dec.hits if h.kind == "outage"][0]
    assert hit.value == "TEST_OD_OUTAGE" and hit.source_id


@pytest.mark.parametrize("status,verified", [("active", "2026-10-01"), ("resolved", "2026-11-28")])
def test_outage_stale_or_resolved_never_overrides(kn, status, verified):
    k = with_outage(kn, status=status, last_verified=verified)
    assert decide(Slots(scheme="pension_oldage", symptom="stopped", state_code="odisha"), k, NOW, False) is None


def test_outage_other_state_or_scheme(kn):
    k = with_outage(kn)
    assert decide(Slots(scheme="pension_oldage", symptom="stopped", state_code="bihar"), k, NOW, False) is None
    assert decide(Slots(scheme="lpg", symptom="lpg_full_price", state_code="odisha"), k, NOW, False) is None


def test_outage_30_day_boundary(kn):
    assert decide(Slots(scheme="pension_oldage", state_code="odisha"), with_outage(kn, last_verified="2026-10-30"),
                  NOW, False).cause_id == "STATE_SIDE_BLOCK"
    assert decide(Slots(scheme="pension_oldage", state_code="odisha"), with_outage(kn, last_verified="2026-10-29"),
                  NOW, False) is None


def test_stale_outage_reported_in_trace(kn):
    k = with_outage(kn, last_verified="2026-09-01")
    dec = decide(Slots(scheme="pension_oldage", symptom="stopped", state_code="odisha", life_cert_done="no",
                       biometric_failed="no"), k, NOW, True)
    assert any(h.kind == "outage" and h.detail_en.startswith("Stale") for h in dec.hits)


def test_status_tag_override(kn):
    dec = d(kn, final=False, scheme="pension_unknown", symptom="stopped", status_text_tags=["BANK_KYC_FROZEN"])
    assert dec.cause_id == "BANK_KYC_FROZEN" and dec.hits[0].kind == "status"


def test_credited_prefers_kyc_without_questions(kn):
    assert d(kn, final=False, scheme="pension_unknown", symptom="credited_cant_withdraw").cause_id == "BANK_KYC_FROZEN"


def test_strong_evidence_decides_early(kn):
    assert d(kn, final=False, scheme="pension_unknown", symptom="never_started",
             bank_said=["aadhaar"]).cause_id == "AADHAAR_NOT_SEEDED_NPCI"


def test_single_weak_requires_waits_for_a_question(kn):
    assert d(kn, final=False, scheme="lpg", symptom="lpg_full_price") is None          # G3 asks lpg_auth_done
    assert d(kn, final=False, scheme="pension_unknown", symptom="never_started") is None


def test_trace_has_requires_supports_and_expect_hits(kn):
    dec = d(kn, scheme="pension_oldage", symptom="stopped", others_affected="no", biometric_failed="finger")
    kinds = {h.kind for h in dec.hits if h.cause_id == dec.cause_id}
    assert {"requires", "supports"} <= kinds
    assert all(h.detail_en for h in dec.hits)


def test_deterministic(kn):
    a = d(kn, scheme="pension_oldage", symptom="stopped", life_cert_done="no")
    b = d(kn, scheme="pension_oldage", symptom="stopped", life_cert_done="no")
    assert a == b


# ── status-text decoder (tier 2) ──
@pytest.mark.parametrize("text,cause", [
    ("Aadhaar Number is not seeded in NPCI", "AADHAAR_NOT_SEEDED_NPCI"),
    ("Payment failed: AADHAR NUMBER IS NOT SEEDED IN NPCI", "AADHAAR_NOT_SEEDED_NPCI"),
    ("UID is Disable for DBT", "AADHAAR_NOT_SEEDED_NPCI"),
    ("Account inoperative", "BANK_KYC_FROZEN"),
    ("Validation Pending Since Last 6 Month from Bank", "BANK_KYC_FROZEN"),
    ("Account status is closed", "ACCOUNT_CLOSED_OR_INVALID"),
    ("Invalid IFSC Code", "ACCOUNT_CLOSED_OR_INVALID"),
    ("e-KYC Status: No", "PMK_EKYC_PENDING"),
    ("e KYC status : NO", "PMK_EKYC_PENDING"),
    ("Land Seeding: No", "PMK_LAND_SEEDING_PENDING"),
    ("e-KYC Status: Yes, Land Seeding: No", "PMK_LAND_SEEDING_PENDING"),
    ("Aadhaar Bank Account Seeding Status: No", "AADHAAR_NOT_SEEDED_NPCI"),
])
def test_decoder(kn, text, cause):
    m = decode_status(text, kn)
    assert m and m[0].cause_id == cause and m[0].tag == cause


@pytest.mark.parametrize("text", ["failed", "No", "e-KYC Status: Yes", "Land Seeding: Yes", "payment success",
                                  "mera paisa nahi aaya", "Account active"])
def test_decoder_negatives(kn, text):
    assert decode_status(text, kn) == []


def test_decoder_longest_wins(kn):
    m = decode_status("Aadhaar Bank Account Seeding Status: No", kn)
    assert m[0].cause_id == "AADHAAR_NOT_SEEDED_NPCI"


def test_alternatives_use_cause_check_text(kn):
    dec = d(kn, scheme="pension_oldage", symptom="stopped")
    assert dec.alternatives
    for a in dec.alternatives:
        c = kn.cause(a.cause_id)
        want = c.check or c.ask
        assert (a.check_hi, a.check_en) == (want.hi, want.en)
    assert all(c.check is not None for c in kn.causes if not c.match.fallback)
