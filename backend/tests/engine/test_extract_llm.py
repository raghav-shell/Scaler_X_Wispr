"""extract_llm.py: prompt build (redacted only), reply validation, merge policy (docs/03 §4.3)."""
from app.contracts import Session, State
from app.engine.extract_llm import build_llm_request, merge, parse_llm_reply, system_prompt
from app.engine.redact import redact

from .helpers import NOW

AAD = "1029" + "3847" + "5610"


def _session():
    return Session(id="x", created_at=NOW, updated_at=NOW, state=State.LISTEN_STORY)


def test_request_never_carries_digits():
    clean, _ = redact(f"mera aadhaar {AAD} hai, pension nahi aayi")
    req = build_llm_request(clean, _session())
    assert "[REDACTED]" in req.user and "5610" not in req.user and AAD not in req.user
    req = build_llm_request(f"raw {AAD}", _session())          # even if a caller forgot to redact
    assert AAD not in req.user and "5610" not in req.user


def test_system_prompt_has_six_examples_and_no_causes(kn):
    sp = system_prompt()
    assert sp.count("Utterance:") == 6 and "Do not infer causes" in sp
    for c in kn.causes:
        assert c.id not in sp


def test_parse_drops_unknown_fields_and_bad_values():
    out = parse_llm_reply({"scheme": "lpg", "cause_id": "BANK_KYC_FROZEN", "office": "x", "symptom": "nonsense",
                           "since_months": 3, "bank_said": ["KYC", "hack"], "confidence": {"scheme": 0.9}})
    assert out == {"scheme": "lpg", "since_months": 3, "bank_said": ["kyc"], "confidence": {"scheme": 0.9}}
    assert parse_llm_reply("not json") == {} and parse_llm_reply(["x"]) == {}
    assert parse_llm_reply('{"scheme": "pm_kisan"}') == {"scheme": "pm_kisan"}


def test_merge_lexicon_wins_unless_weak():
    lex = {"_schemes": [("pension_unknown", 0.9)], "symptom": ("stopped", 0.9), "life_cert_done": ("no", 0.6)}
    llm = {"scheme": "lpg", "symptom": "never_started", "life_cert_done": "yes", "others_affected": "yes",
           "confidence": {"scheme": 0.95, "symptom": 0.95, "life_cert_done": 0.9, "others_affected": 0.8}}
    out = merge(lex, llm)
    assert out["_schemes"][0][0] == "pension_unknown"        # strong lexicon wins
    assert out["symptom"] == ("stopped", 0.9)
    assert out["life_cert_done"] == ("yes", 0.9)             # weak lexicon (<0.7) loses to a surer LLM
    assert out["others_affected"] == ("yes", 0.75)           # LLM fills gaps; override facts capped below 0.8 → read back (#77)
    assert "cause_id" not in out


def test_llm_slots_feed_the_story_but_never_a_cause(kn):
    from app.contracts import SessionCreateRequest, TurnRequest
    from app.engine.state_machine import start, step
    s, _ = start(SessionCreateRequest(), kn, NOW, "l")
    s, _ = step(s, TurnRequest(session_id="l", turn_id="1", seq=1, kind="tile", tile_id="yes"), kn, NOW, lambda: "HS-L")
    llm = {"scheme": "lpg", "symptom": "lpg_full_price", "cause_id": "PMK_EKYC_PENDING"}
    s, r = step(s, TurnRequest(session_id="l", turn_id="2", seq=2, kind="speech", text="woh wala dikkat", confidence=0.9),
                kn, NOW, lambda: "HS-L", llm)
    assert s.slots.scheme == "lpg" and r.state.value == "confirm" and s.decision is None
