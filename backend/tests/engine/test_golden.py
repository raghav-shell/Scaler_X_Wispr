"""G1–G7 (docs/02 §7.4) by voice and by tiles only: correct cause in ≤ 6 user turns after
consent up to the decision (DECISIONS #53); the slip is one more tap."""
import pytest

from .helpers import Conv, with_outage

VOICE = {
    "G1": ([], ["Meri budhapa pension teen mahine se nahi aayi.", "Haan ji, sahi hai", "Sirf meri",
                "Nahi pata, shayad nahi", "Angootha nahi laga tha e-Mitra pe"], "PEN_BIOMETRIC_FAIL_VERIFICATION"),
    "G2": ([], ["Pension band hai", "Haan", "Haan, poore gaon ki"], "STATE_SIDE_BLOCK"),
    "G3": ([], ["Gas cylinder ab poore paise mein mil raha hai, subsidy nahi", "Haan", "Nahi"], "LPG_NOT_AUTHENTICATED"),
    "G4": ([], ["Pension aati hai passbook mein, par bank wale nikalne nahi dete, KYC bolte hain", "Haan"],
           "BANK_KYC_FROZEN"),
    "G5": ([], ["Pension sanction hui thi par ek baar bhi paisa nahi aaya, bank wale bole Aadhaar link karo", "Haan"],
           "AADHAAR_NOT_SEEDED_NPCI"),
    "G6": (["helper"], ["Inka kisan samman nidhi ka paisa nahi aaya", "Haan", ("status", "e-KYC Status: No")],
           "PMK_EKYC_PENDING"),
    "G7": (["outage"], ["Main Odisha se hoon, teen mahine se pension nahi aayi", "Haan"], "STATE_SIDE_BLOCK"),
}
TILES = {
    "G1": ([], ["scheme.pension", "symptom.stopped", "yes", "others_affected.no", "unknown",
                "biometric_failed.finger"], "PEN_BIOMETRIC_FAIL_VERIFICATION"),
    "G2": ([], ["scheme.pension", "symptom.stopped", "yes", "others_affected.yes"], "STATE_SIDE_BLOCK"),
    "G3": ([], ["scheme.lpg", "symptom.lpg_full_price", "yes", "lpg_auth_done.no"], "LPG_NOT_AUTHENTICATED"),
    "G4": ([], ["scheme.pension", "symptom.credited_cant_withdraw", "yes"], "BANK_KYC_FROZEN"),
    "G5": ([], ["scheme.pension", "symptom.never_started", "yes", "bank_said.aadhaar"], "AADHAAR_NOT_SEEDED_NPCI"),
    "G6": (["helper"], ["scheme.pm_kisan", "symptom.stopped", "yes", "status.no", "no"], "PMK_EKYC_PENDING"),
    "G7": (["helper", "outage"], ["state.odisha", "scheme.pension", "symptom.stopped", "yes"], "STATE_SIDE_BLOCK"),
}


def _conv(kn, flags):
    k = with_outage(kn) if "outage" in flags else kn
    return Conv(k, helper_mode="helper" in flags)


@pytest.mark.parametrize("gid", sorted(VOICE))
def test_golden_voice(kn, gid):
    flags, turns, cause = VOICE[gid]
    c = _conv(kn, flags)
    for t in turns:
        if isinstance(t, tuple):
            c.status(t[1])
        else:
            c.say(t)
    assert c.cause == cause and c.state == "explain" and c.user_turns <= 6
    c.tap("make_slip")
    assert c.state == "slip" and c.r.slip_url


@pytest.mark.parametrize("gid", sorted(TILES))
def test_golden_tiles_only(kn, gid):
    flags, taps, cause = TILES[gid]
    c = _conv(kn, flags)
    for t in taps:
        c.tap(t)
    assert c.cause == cause and c.state == "explain" and c.user_turns <= 6
    assert all(h.prompt.text_hi for h in c.history)
    c.tap("make_slip")
    assert c.state == "slip"


def test_g1_question_order(kn):
    c = Conv(kn)
    c.say("Meri budhapa pension teen mahine se nahi aayi.")
    c.say("Haan")
    seen = [c.question]
    c.say("Sirf meri")
    seen.append(c.question)
    c.say("Nahi pata, shayad nahi")
    seen.append(c.question)
    assert seen == ["others_affected", "life_cert_done", "biometric_failed"]


def test_g5_has_form_and_g2_escalation(kn):
    c = _conv(kn, [])
    for t in VOICE["G5"][1]:
        c.say(t)
    assert c.r.form_url and not c.r.escalation_url
    c = _conv(kn, [])
    for t in VOICE["G2"][1]:
        c.say(t)
    assert c.r.escalation_url and c.r.explanation.no_bank_visit


def test_g7_without_active_outage_asks_others(kn):
    c = Conv(kn.model_copy(update={"outages": []}))
    c.say("Main Odisha se hoon, teen mahine se pension nahi aayi")
    c.say("Haan")
    assert c.question == "others_affected"
    c.say("Haan, gaon mein sabki ruki hai")
    assert c.cause == "STATE_SIDE_BLOCK"
