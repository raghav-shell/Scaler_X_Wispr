"""state_machine.py: transitions (docs/08 §2, docs/03 §3.3), global controls from every state,
confirm-fix, contradiction, two problems, out-of-scope, sensitive numbers, retries, helper mode,
status text, purity and speed."""
import json
import time

import pytest

from app.contracts import SessionCreateRequest, State, TurnRequest
from app.engine.state_machine import start, step

from .helpers import NOW, Conv, with_outage

AAD = "1029" + "3847" + "5610"


def spaced(d):
    return " ".join(d[i:i + 4] for i in range(0, len(d), 4))


# ───────────── start / consent ─────────────

def test_start_is_consent(kn):
    s, r = start(SessionCreateRequest(), kn, NOW, "abc")
    assert r.state == State.CONSENT and r.screen.value == "consent" and r.prompt.key == "consent"
    assert [o.id for o in r.options] == ["yes", "no"] and [c.value for c in r.controls] == ["switch_lang"]
    assert s.last_response == r and r.seq == 0 and r.session_id == "abc"


def test_consent_yes_and_no(kn):
    c = Conv(kn)
    assert c.state == "listen_story" and c.r.screen.value == "tell" and c.r.prompt.key == "greet"
    c = Conv(kn, consent=False)
    c.say("haan ji")
    assert c.state == "listen_story"
    c = Conv(kn, consent=False)
    c.tap("no")
    assert c.state == "exit" and c.r.screen.value == "done"


def test_consent_unclear_reprompts(kn):
    c = Conv(kn, consent=False)
    c.say("kya bolun")
    assert c.state == "consent"


# ───────────── story ─────────────

def test_story_to_confirm(kn):
    c = Conv(kn)
    r = c.say("Meri budhapa pension teen mahine se nahi aayi")
    assert c.state == "confirm" and r.confirm.scheme == "pension_oldage" and r.confirm.since_months == 3
    assert r.prompt.text_hi == "आपकी बुढ़ापे की पेंशन तीन महीने से नहीं आई। सही है?"
    assert r.prompt.text_en == "Your old-age pension has not come for 3 months. Is that right?"
    assert r.confirm.low_confidence_slots == []


def test_low_confidence_slot_read_back(kn):
    c = Conv(kn)
    r = c.say("Meri pension teen mahine se nahi aayi", conf=0.7)
    assert set(r.confirm.low_confidence_slots) >= {"scheme", "symptom"}


def test_symptom_only_asks_scheme(kn):
    c = Conv(kn)
    c.say("paisa nahi aaya")
    assert c.state == "ask_scheme" and c.r.screen.value == "choose"
    c.tap("scheme.pension_widow")
    assert c.state == "confirm" and c.s.slots.scheme == "pension_widow" and c.s.slots.symptom == "stopped"


def test_tap_path_scheme_then_symptom(kn):
    c = Conv(kn)
    assert {"scheme.pension", "scheme.lpg", "scheme.pm_kisan", "scheme.scholarship", "scheme.other"} == {
        o.id for o in c.r.options}
    c.tap("scheme.lpg")
    assert c.state == "listen_story" and [o.id for o in c.r.options][0] == "symptom.lpg_full_price"
    c.tap("symptom.lpg_full_price")
    assert c.state == "confirm" and c.s.slots.confidence["scheme"] == 1.0


def test_scheme_other_is_out_of_scope(kn):
    c = Conv(kn)
    c.tap("scheme.other")
    assert c.state == "out_of_scope" and c.r.screen.value == "info"


def test_out_of_scope_story_and_back_to_tell(kn):
    c = Conv(kn)
    c.say("Mera ration card nahi ban raha")
    assert c.state == "out_of_scope" and c.s.slots.out_of_scope_tag == "ration" and c.r.prompt.key == "out_of_scope"
    c.tap("oos.tell")
    assert c.state == "listen_story"
    c.say("Mujhe naukri chahiye")
    c.tap("oos.done")
    assert c.state == "done"


def test_off_topic_story_stays(kn):
    c = Conv(kn)
    r = c.say("Cricket ka score kya hua?")
    assert c.state == "listen_story" and r.prompt.key == "off_topic"
    assert r.prompt.text_hi.startswith(kn.prompts["off_topic"].hi)


def test_retry_then_tiles(kn):
    c = Conv(kn)
    assert c.say("hmm").prompt.key == "retry_1"
    assert c.say("aaa").prompt.key == "retry_tiles"
    assert c.state == "listen_story" and c.r.options and c.r.allow_voice


def test_low_asr_confidence_reasks(kn):
    c = Conv(kn)
    r = c.say("Meri pension nahi aayi", conf=0.4)
    assert c.state == "listen_story" and r.prompt.key == "retry_1" and c.s.slots.scheme == "unknown"


# ───────────── confirm and confirm-fix ─────────────

def _to_confirm(kn, text="Meri vidhwa pension do mahine se nahi aayi", **kw):
    c = Conv(kn, **kw)
    c.say(text)
    assert c.state == "confirm"
    return c


def test_confirm_yes_asks_first_question(kn):
    c = _to_confirm(kn)
    r = c.say("Haan ji, sahi hai")
    assert c.state == "ask_q" and r.prompt.key == "q.others_affected"
    assert r.progress.question_index == 1 and r.progress.question_max == 3


def test_confirm_no_fix_scheme_only(kn):
    c = _to_confirm(kn)
    c.tap("no")
    assert c.state == "confirm_fix" and [o.id for o in c.r.options] == ["fix.scheme", "fix.since", "fix.all"]
    c.tap("fix.scheme")
    assert c.state == "ask_scheme" and c.s.slots.scheme == "unknown"
    assert c.s.slots.symptom == "stopped" and c.s.slots.since_months == 2
    c.tap("scheme.pension_oldage")
    assert c.state == "confirm" and c.s.slots.scheme == "pension_oldage" and c.s.slots.since_months == 2


def test_confirm_no_fix_since_only(kn):
    c = _to_confirm(kn)
    c.say("nahi, galat hai")
    c.say("samay galat")
    assert c.state == "ask_q" and c.r.prompt.key == "ask_since" and c.s.slots.scheme == "pension_widow"
    c.say("chhe mahine se")
    assert c.state == "confirm" and c.s.slots.since_months == 6 and c.s.slots.scheme == "pension_widow"
    assert c.s.asked == []


def test_confirm_fix_since_by_tile(kn):
    c = _to_confirm(kn)
    c.tap("no")
    c.tap("fix.since")
    c.tap("since.12")
    assert c.state == "confirm" and c.s.slots.since_months == 12


def test_confirm_fix_all_clears_story(kn):
    c = _to_confirm(kn)
    c.tap("no")
    c.tap("fix.all")
    assert c.state == "listen_story" and c.s.slots.scheme == "unknown" and c.s.slots.symptom == "unknown"


def test_confirm_no_with_correction_fixes_one_slot(kn):
    c = _to_confirm(kn, "Meri budhapa pension teen mahine se nahi aayi")
    c.say("nahi, vidhwa pension hai")
    assert c.state == "confirm" and c.s.slots.scheme == "pension_widow" and c.s.slots.since_months == 3


def test_confirm_loops_capped(kn):
    c = _to_confirm(kn)
    for _ in range(2):
        c.tap("no")
        c.tap("fix.since")
        c.tap("since.3")
    c.tap("no")
    assert c.state not in ("confirm", "confirm_fix")


# ───────────── questions ─────────────

def _to_questions(kn, text="Meri budhapa pension teen mahine se nahi aayi", **kw):
    c = _to_confirm(kn, text, **kw)
    c.tap("yes")
    return c


def test_question_answers_voice_tile_alias(kn):
    c = _to_questions(kn)
    c.say("Sirf meri")
    assert c.s.slots.others_affected == "no" and c.question == "life_cert_done"
    c.tap("unknown")
    assert c.question == "biometric_failed"
    c.send(kind="tile", tile_id="finger")                          # short alias (DECISIONS #54)
    assert c.cause == "PEN_BIOMETRIC_FAIL_VERIFICATION" and c.state == "explain"


def test_question_retry_and_off_topic(kn):
    c = _to_questions(kn)
    assert c.say("hmm").prompt.key == "retry_1" and c.state == "ask_q"
    r = c.say("Aaj mausam kaisa rahega?")
    assert r.prompt.key == "off_topic" and c.s.asked == ["others_affected"] and r.screen.value == "question"


def test_contradiction_once(kn):
    c = _to_questions(kn, "Meri pension kabhi nahi aayi")
    q0 = c.question
    r = c.say("Pehle to aati thi, ab band ho gayi")
    assert c.state == "contradiction" and r.screen.value == "question" and r.prompt.key == "contradiction"
    assert {o.id for o in r.options} == {"symptom.never_started", "symptom.stopped"}
    c.tap("symptom.stopped")
    assert c.s.slots.symptom == "stopped" and c.state == "ask_q" and c.question == q0


def test_second_scheme_mid_flow_is_queued(kn):
    c = _to_questions(kn, "Meri budhapa pension band ho gayi")
    c.say("Aur gas cylinder bhi poore daam par mil raha hai")
    assert c.s.slots.scheme == "pension_oldage" and c.s.slots.queued_schemes == ["lpg"]
    assert c.r.queued_problem == "lpg" and c.state == "ask_q"


def test_two_problems_story_then_another(kn):
    c = Conv(kn)
    r = c.say("Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi")
    assert c.state == "confirm" and c.s.slots.queued_schemes == ["lpg"] and r.prompt.key == "multi_problem"
    assert r.prompt.text_hi.startswith(kn.prompts["multi_problem"].hi)
    c.tap("yes")
    c.tap("others_affected.yes")
    assert c.cause == "STATE_SIDE_BLOCK"
    c.tap("make_slip")
    assert c.state == "slip" and c.r.queued_problem == "lpg"
    c.tap("another.no")
    assert c.state == "another"
    first_ref = c.s.ref
    c.tap("another.yes")
    assert c.state == "listen_story" and c.s.slots.scheme == "lpg" and c.s.decision is None and c.s.ref is None
    c.tap("symptom.lpg_full_price")
    c.tap("yes")
    c.tap("lpg_auth_done.no")
    assert c.cause == "LPG_NOT_AUTHENTICATED" and c.s.ref != first_ref


def test_slip_no_without_queue_is_done(kn):
    c = _to_questions(kn)
    c.tap("others_affected.yes")
    c.say("Haan, parchi bana dijiye")
    assert c.state == "slip"
    c.tap("another.no")
    assert c.state == "done" and [o.id for o in c.r.options] == ["restart"]
    c.tap("restart")
    assert c.state == "listen_story"


def test_status_text_after_three_unknowns_then_fallback(kn):
    c = Conv(kn)
    c.tap("scheme.pension")
    c.tap("symptom.stopped")
    c.tap("yes")
    for _ in range(3):
        c.tap("unknown")
    assert c.state == "status_text" and c.r.screen.value == "status_text"
    c.tap("status.no")
    assert c.cause == "UNKNOWN_GENERAL_CHECK" and c.s.decision.low_confidence
    assert c.r.escalation_url and len(c.s.decision.alternatives) >= 2


def test_status_text_decodes(kn):
    c = _to_confirm(kn, "Inki pension nahi aa rahi", helper_mode=True)
    c.tap("yes")
    assert c.state == "status_text" and c.r.allow_typing
    c.status("Account inoperative")
    assert c.cause == "BANK_KYC_FROZEN" and "BANK_KYC_FROZEN" in c.s.slots.status_text_tags
    assert any(h.kind == "status" for h in c.s.decision.hits)


def test_status_text_unrecognised_continues(kn):
    c = _to_confirm(kn, "Inki pension nahi aa rahi", helper_mode=True)
    c.tap("yes")
    c.status("kuch angrezi mein likha hai samajh nahi aaya")
    assert c.state in ("ask_q", "explain")


# ───────────── explanation / slip ─────────────

def test_explain_and_slip_payload(kn):
    c = Conv(kn)
    c.say("Pension sanction hui thi par ek baar bhi paisa nahi aaya, bank wale bole Aadhaar link karo")
    r = c.tap("yes")
    assert c.state == "explain" and r.screen.value == "explanation" and r.prompt.key == "explain_ready"
    assert r.decision.cause_id == "AADHAAR_NOT_SEEDED_NPCI" and r.explanation.form_id
    assert r.ref == c.s.ref == "HS-T0001"
    assert r.slip_url == "/api/case/sid-test/slip.pdf" and r.form_url == "/api/case/sid-test/consent_form.pdf"
    assert r.escalation_url is None and r.explanation.practice_audio_url.endswith("/practice.mp3")
    assert [o.id for o in r.options] == ["make_slip", "replay"]
    r = c.tap("replay")
    assert c.state == "explain"
    r = c.tap("make_slip")
    assert c.state == "slip" and r.slip_url and r.form_url and r.decision


def test_state_side_has_escalation_and_no_bank_visit(kn):
    c = _to_questions(kn)
    r = c.say("Haan, poore gaon ki")
    assert r.decision.cause_id == "STATE_SIDE_BLOCK" and r.escalation_url and r.explanation.no_bank_visit


def test_outage_decides_at_confirm(kn):
    k = with_outage(kn)
    c = Conv(k)
    c.say("Main Odisha se hoon, teen mahine se pension nahi aayi")
    assert c.s.slots.state_code == "odisha"
    r = c.tap("yes")
    assert c.cause == "STATE_SIDE_BLOCK" and "others_affected" not in c.s.asked
    assert any(w.startswith("outage:") for w in r.explanation.warnings)


def test_helper_state_picker(kn):
    k = with_outage(kn)
    c = Conv(k, helper_mode=True)
    c.tap("state.odisha")
    assert c.s.slots.state_code == "odisha" and c.state == "listen_story"
    c.tap("scheme.pension")
    c.tap("symptom.stopped")
    c.tap("yes")
    assert c.cause == "STATE_SIDE_BLOCK" and c.user_turns == 4


# ───────────── sensitive numbers ─────────────

def test_sensitive_only_number_keeps_state(kn):
    c = Conv(kn)
    r = c.say(f"Mera aadhaar {spaced(AAD)} hai")
    assert r.sensitive_interrupt and c.state == "listen_story" and r.prompt.key == "sensitive"
    assert "[REDACTED_LAST4:5610]" in r.transcript_redacted and AAD not in r.model_dump_json()


def test_sensitive_inside_story_continues(kn):
    c = Conv(kn)
    r = c.say(f"Gas cylinder poore daam par mil raha hai, mera aadhaar {spaced(AAD)} hai")
    assert r.sensitive_interrupt and c.state == "confirm"


def test_sensitive_in_question_does_not_change_asked(kn):
    c = _to_questions(kn)
    asked = list(c.s.asked)
    r = c.say("Mera mobile " + "98765" + "43210" + " hai")
    assert r.sensitive_interrupt and c.s.asked == asked and c.state == "ask_q"


def test_sensitive_never_stored(kn):
    c = Conv(kn)
    c.say(f"aadhaar {AAD} pension band hai")
    c.say("OTP " + "4829" + " aaya")
    blob = c.s.model_dump_json()
    for frag in (AAD[:8], AAD[4:], "4829"):
        assert frag not in blob


# ───────────── global controls from every state ─────────────

def _reach(kn, target):
    """A conversation sitting in `target`."""
    if target == "consent":
        return Conv(kn, consent=False)
    c = Conv(kn)
    if target == "listen_story":
        return c
    if target == "ask_scheme":
        c.say("paisa nahi aaya")
        return c
    if target == "out_of_scope":
        c.say("ration card nahi ban raha")
        return c
    c.say("Meri budhapa pension teen mahine se nahi aayi")
    if target == "confirm":
        return c
    if target == "confirm_fix":
        c.tap("no")
        return c
    c.tap("yes")
    if target == "ask_q":
        return c
    if target == "contradiction":
        c.say("kabhi nahi aayi thi")
        return c
    c.tap("others_affected.yes")
    if target == "explain":
        return c
    c.tap("make_slip")
    if target == "slip":
        return c
    c.tap("another.no")
    return c                                               # done


def _reach_extra(kn, target):
    if target == "exit":
        c = Conv(kn, consent=False)
        c.tap("no")
        return c
    if target == "status_text":
        c = Conv(kn, helper_mode=True)
        c.say("Inki pension nahi aa rahi")
        c.tap("yes")
        return c
    c = Conv(kn)                                            # another
    c.say("Meri pension bhi nahi aayi aur gas ki subsidy bhi nahi aa rahi")
    c.tap("yes")
    c.tap("others_affected.yes")
    c.tap("make_slip")
    c.tap("another.no")
    return c


_base_reach = _reach


def _reach(kn, target):  # noqa: F811
    if target in ("exit", "status_text", "another"):
        return _reach_extra(kn, target)
    return _base_reach(kn, target)


STATES = ["consent", "listen_story", "ask_scheme", "out_of_scope", "confirm", "confirm_fix", "ask_q",
          "contradiction", "status_text", "explain", "slip", "another", "done", "exit"]


@pytest.mark.parametrize("target", STATES)
def test_reach(kn, target):
    assert _reach(kn, target).state == target


@pytest.mark.parametrize("target", STATES)
def test_repeat_everywhere(kn, target):
    c = _reach(kn, target)
    before, slots = c.r, c.s.slots
    r = c.ctrl("repeat")
    assert (r.state, r.screen, r.prompt.key, [o.id for o in r.options]) == (
        before.state, before.screen, before.prompt.key, [o.id for o in before.options])
    assert c.s.slots == slots


@pytest.mark.parametrize("target", STATES)
def test_spoken_dobara_everywhere(kn, target):
    c = _reach(kn, target)
    before = c.r
    r = c.say("dobara")
    assert r.prompt.key == before.prompt.key and r.state == before.state


@pytest.mark.parametrize("target", [s for s in STATES if s not in ("consent", "listen_story", "done", "exit")])
def test_back_everywhere_restores_previous(kn, target):
    c = _reach(kn, target)
    prev_state, prev_slots = c.s.undo_stack[-1][0], c.s.undo_stack[-1][1]
    c.ctrl("back")
    assert c.s.state == prev_state and c.s.slots == prev_slots


@pytest.mark.parametrize("target", [s for s in STATES if s not in ("consent", "listen_story", "done", "exit")])
def test_spoken_wapas_everywhere(kn, target):
    c = _reach(kn, target)
    prev = c.s.undo_stack[-1][0]
    c.say("wapas")
    assert c.s.state == prev


def test_back_at_start_says_nothing_to_undo(kn):
    c = Conv(kn)
    assert c.ctrl("back").prompt.key == "nothing_to_undo" and c.state == "listen_story"


def test_back_from_explain_clears_decision(kn):
    c = _reach(kn, "explain")
    c.ctrl("back")
    assert c.state == "ask_q" and c.s.decision is None and c.r.decision is None


@pytest.mark.parametrize("target", [s for s in STATES if s != "consent"])
def test_restart_everywhere(kn, target):
    c = _reach(kn, target)
    c.s = c.s.model_copy(update={"lang": "en", "helper_mode": True,
                                 "slots": c.s.slots.model_copy(update={"helper_mode": True})})
    r = c.ctrl("restart")
    assert c.state == "listen_story" and r.prompt.key == "restart_confirm"
    assert c.s.slots.scheme == "unknown" and c.s.slots.helper_mode and c.s.lang == "en" and not c.s.asked


@pytest.mark.parametrize("target", [s for s in STATES if s not in ("consent", "done", "exit")])
def test_spoken_shuru_se_everywhere(kn, target):
    c = _reach(kn, target)
    c.say("shuru se")
    assert c.state == "listen_story" and c.s.decision is None


@pytest.mark.parametrize("target", STATES)
def test_switch_lang_everywhere(kn, target):
    c = _reach(kn, target)
    state, slots, asked = c.s.state, c.s.slots, list(c.s.asked)
    c.ctrl("switch_lang")
    assert c.s.lang == "en" and c.s.state == state and c.s.slots == slots and c.s.asked == asked
    c.say("hindi mein")
    assert c.s.lang == "hi"


@pytest.mark.parametrize("target", [s for s in STATES if s not in ("consent", "done", "exit")])
def test_helper_toggle_everywhere(kn, target):
    c = _reach(kn, target)
    c.ctrl("helper_on")
    assert c.s.helper_mode and c.r.allow_typing and c.s.state.value == target
    c.ctrl("helper_off")
    assert not c.s.helper_mode and not c.r.allow_typing


def test_skip_question_counts_as_unknown(kn):
    c = _reach(kn, "ask_q")
    c.ctrl("skip")
    assert c.question == "life_cert_done" and c.s.slots.others_affected == "unknown"


def test_controls_listed(kn):
    c = _reach(kn, "ask_q")
    assert {x.value for x in c.r.controls} >= {"repeat", "back", "restart", "switch_lang", "helper_on", "skip"}
    assert [x.value for x in _reach(kn, "done").r.controls] == ["restart"]


# ───────────── helper mode ─────────────

def test_helper_third_person_and_typing(kn):
    c = Conv(kn, helper_mode=True)
    assert c.r.allow_typing and c.r.prompt.text_hi == kn.prompts["helper.greet"].hi
    r = c.type("Inki budhapa pension band ho gayi")
    assert r.prompt.text_hi.startswith("उनकी बुढ़ापे की पेंशन")
    c.tap("yes")
    assert c.state == "status_text" and c.r.prompt.text_hi == kn.prompts["helper.status_ask"].hi


def test_english_session_has_no_hindi_clips(kn):
    c = Conv(kn.model_copy(update={"audio_clips": frozenset({"prompts/greet.mp3"})}), lang="en")
    assert c.r.prompt.audio_sequence == []


def test_audio_sequence_only_when_all_clips_exist(kn):
    clips = frozenset({"frag/scheme/pension_oldage.mp3", "frag/since/3.mp3", "frag/tail/stopped.mp3",
                       "prompts/confirm_q.mp3"})
    c = Conv(kn.model_copy(update={"audio_clips": clips}))
    r = c.say("Meri budhapa pension teen mahine se nahi aayi")
    assert r.prompt.audio_sequence == ["/audio/frag/scheme/pension_oldage.mp3", "/audio/frag/since/3.mp3",
                                       "/audio/frag/tail/stopped.mp3", "/audio/prompts/confirm_q.mp3"]
    c2 = Conv(kn.model_copy(update={"audio_clips": clips - {"frag/since/3.mp3"}}))
    assert c2.say("Meri budhapa pension teen mahine se nahi aayi").prompt.audio_sequence == []


# ───────────── keypad ─────────────

def test_dtmf(kn):
    c = Conv(kn)
    c.send(kind="dtmf", dtmf="1")                    # first tile: pension
    assert c.s.slots.scheme == "pension_unknown"
    c.send(kind="dtmf", dtmf="*")
    assert c.s.slots.scheme == "unknown"


# ───────────── purity / determinism / speed ─────────────

def test_input_session_not_mutated_and_deterministic(kn):
    s, _ = start(SessionCreateRequest(), kn, NOW, "p")
    req = TurnRequest(session_id="p", turn_id="1", seq=1, kind="tile", tile_id="yes")
    s1, r1 = step(s, req, kn, NOW, lambda: "HS-AAAAA")
    snapshot = s1.model_dump_json()
    req2 = TurnRequest(session_id="p", turn_id="2", seq=2, kind="speech", text="pension band hai", confidence=0.9)
    a = step(s1, req2, kn, NOW, lambda: "HS-AAAAA")
    b = step(s1, req2, kn, NOW, lambda: "HS-AAAAA")
    assert s1.model_dump_json() == snapshot
    assert a[0].model_dump_json() == b[0].model_dump_json() and a[1] == b[1]


def test_step_under_50ms(kn):
    c = _to_confirm(kn)
    worst = 0.0
    texts = ["Haan ji sahi hai", "Sirf meri", "Nahi pata, shayad nahi", "Angootha nahi laga tha e-Mitra pe"]
    s = c.s
    for i, txt in enumerate(texts):
        req = TurnRequest(session_id="sid-test", turn_id=f"p{i}", seq=100 + i, kind="speech", text=txt, confidence=0.9)
        t0 = time.perf_counter()
        s, _ = step(s, req, kn, NOW, lambda: "HS-AAAAA")
        worst = max(worst, time.perf_counter() - t0)
    # docs/03 budget is 50 ms on a dev machine; shared CI runners are slower and noisy, so allow 4x
    import os
    limit = 0.2 if os.environ.get("CI") else 0.05
    assert worst < limit, f"slowest step {worst * 1000:.1f} ms"


def test_every_response_serialises(kn):
    c = _reach(kn, "slip")
    for r in c.history:
        json.loads(r.model_dump_json())
        assert r.prompt.text_hi and r.prompt.text_en and "{" not in r.prompt.text_hi


@pytest.mark.parametrize("target", ["ask_q", "status_text", "contradiction", "explain"])
def test_skip_where_offered(kn, target):
    c = _reach(kn, target)
    assert "skip" in [x.value for x in c.r.controls]
    before, asked_before = c.state, list(c.s.asked)
    c.ctrl("skip")
    # skip moves on: a different state, or (ask_q) the next question / one more answered item
    assert c.state != before or c.s.asked != asked_before or c.r.prompt.key != "q.unknown"


@pytest.mark.parametrize("target", ["listen_story", "confirm", "slip"])
def test_skip_elsewhere_is_repeat(kn, target):
    c = _reach(kn, target)
    before = c.r
    r = c.ctrl("skip")
    assert r.state == before.state and r.prompt.key == before.prompt.key


def test_contradiction_tiles_exist_for_every_lexicon_value(kn):
    """Every (slot, value) the lexicon can emit renders as a contradiction tile (no KeyError)."""
    from app.engine.state_machine import _tile
    lex = kn.lexicon
    pairs = [("symptom", v) for v in lex["symptom"]]
    pairs += [(slot, str(v)) for slot, vals in lex["slots"].items() for v in vals]
    for slot, v in pairs:
        _tile(kn, f"{slot}.{v}")


def test_partial_contradiction_does_not_crash(kn):
    c = _to_questions(kn, "Meri pension band ho gayi")
    r = c.say("kam paisa aaya")
    assert c.state == "contradiction" and {o.id for o in r.options} == {"symptom.stopped", "symptom.partial"}


def test_both_alias_accepted(kn):
    c = _to_questions(kn)
    c.tap("others_affected.no")
    c.tap("unknown")
    c.send(kind="tile", tile_id="both")
    assert c.s.slots.biometric_failed == "both"


def test_form_rule_matches_slip_renderer(kn):
    from app.contracts import Alternative, Decision, Session
    from app.engine.explain import form_cause_id
    from app.slip.render import form_for
    decs = [Decision(cause_id=c.id, confidence=0.9, low_confidence=False, verified=True) for c in kn.causes]
    decs.append(Decision(cause_id="UNKNOWN_GENERAL_CHECK", confidence=0.4, low_confidence=True, verified=True,
                         alternatives=[Alternative(cause_id="BANK_KYC_FROZEN", confidence=0.5, check_hi="x", check_en="x"),
                                       Alternative(cause_id="AADHAAR_NOT_SEEDED_NPCI", confidence=0.4,
                                                   check_hi="x", check_en="x")]))
    for d in decs:
        s = Session(id="f", created_at=NOW, updated_at=NOW, decision=d, ref="HS-F", state=State.EXPLAIN)
        mine = form_cause_id(d, kn)
        theirs = form_for(s, kn)
        assert (mine is None) == (theirs is None), d.cause_id
