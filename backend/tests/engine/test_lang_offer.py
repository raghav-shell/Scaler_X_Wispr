"""F16 language-switch offer (DECISIONS #72): detector, streak, offer, yes/no, back, ignored inputs."""
from app.contracts import Control
from app.engine.lang_detect import classify_tokens, detect_lang, next_streak

from .helpers import Conv

HI_STORY = "मेरी पेंशन तीन महीने से नहीं आई"
HI_MORE = "बैंक वालों ने कुछ नहीं बताया"
EN_STORY = "my pension has not come for three months"
EN_MORE = "the bank did not tell me anything"
KN_STORY = "ನನ್ನ ಪಿಂಚಣಿ ಮೂರು ತಿಂಗಳಿಂದ ಬಂದಿಲ್ಲ"
KN_MORE = "ಬ್ಯಾಂಕ್ ಅವರು ಏನೂ ಹೇಳಲಿಲ್ಲ"


# ── detector ──

def test_detect_by_script_and_words():
    assert detect_lang(HI_STORY) == "hi"
    assert detect_lang(KN_STORY) == "kn"
    assert detect_lang(EN_STORY) == "en"
    assert detect_lang("meri pension teen mahine se nahi aayi") == "hi"       # Hinglish counts as Hindi


def test_detect_ignores_digits_neutral_words_and_short_answers():
    assert detect_lang("1234") is None
    assert detect_lang("१२३४ ೧೨೩೪") is None
    assert detect_lang("pension bank KYC Aadhaar") is None                   # shared words are neutral
    assert detect_lang("नहीं") is None                                       # one classified token
    assert detect_lang("yes") is None
    assert detect_lang("") is None
    assert detect_lang("पेंशन 12 months ago and 3 times") == "en"           # digits never counted


def test_detect_needs_a_majority():
    assert classify_tokens("मेरी पेंशन my pension") == {"hi": 2, "en": 1, "kn": 0}
    assert detect_lang("मेरी पेंशन नहीं आई the money stopped") == "hi"        # 4 hi vs 2 en: hi wins
    assert detect_lang("मेरी पेंशन my money") is None                        # 2 vs 2: no majority


def test_next_streak():
    assert next_streak(None, 0, "en", "hi") == ("hi", 1)
    assert next_streak("hi", 1, "en", "hi") == ("hi", 2)
    assert next_streak("hi", 1, "en", "kn") == ("kn", 1)                      # another language restarts
    assert next_streak("hi", 1, "en", "en") == (None, 0)                      # same as session resets
    assert next_streak("hi", 1, "en", None) == ("hi", 1)                      # neutral keeps it


def test_offer_prompts_exist_in_three_languages(kn):
    for target in ("hi", "en", "kn"):
        lt = kn.prompts[f"offer_lang.{target}"]
        assert lt.hi and lt.en and lt.kn


# ── the offer ──

def _to_offer_in_english_ui(kn):
    """English session; the person answers twice in Hindi."""
    c = Conv(kn, lang="en")
    c.say(HI_STORY)
    assert c.r.prompt.key == "confirm"
    assert c.s.lang_streak == 1 and c.s.lang_offer is None
    c.say("हाँ सही है बिल्कुल")
    return c


def test_two_hindi_answers_in_english_session_offer_hindi(kn):
    c = _to_offer_in_english_ui(kn)
    assert c.r.prompt.key == "offer_lang.hi"
    assert [o.id for o in c.r.options] == ["yes", "no"]
    assert c.s.lang_offer == "hi" and c.s.lang == "en"
    assert "Hindi" in c.r.prompt.text_en and "हिंदी" in c.r.prompt.text_hi
    assert c.r.lang == "en"


def test_one_answer_is_not_enough(kn):
    c = Conv(kn, lang="en")
    c.say(HI_STORY)
    assert c.r.prompt.key == "confirm" and c.s.lang_offer is None


def test_offer_is_not_a_question_and_not_an_undo_step(kn):
    ref = Conv(kn, lang="en")
    ref.say(HI_STORY)
    ref.say("yes that is right")                                   # same path without the streak
    c = _to_offer_in_english_ui(kn)
    assert c.s.asked == ref.s.asked                                # offer adds no marker or question
    assert len(c.s.undo_stack) == len(ref.s.undo_stack)
    c.tap("yes", count=False)
    assert c.s.asked == ref.s.asked and len(c.s.undo_stack) == len(ref.s.undo_stack)


def test_yes_switches_language_and_repeats_the_current_question(kn):
    c = _to_offer_in_english_ui(kn)
    pending_question = c.s.asked[-1] if c.s.asked else None
    c.tap("yes", count=False)
    assert c.s.lang == "hi" and c.s.lang_offer is None and c.s.lang_offer_declined is False
    assert c.r.lang == "hi"
    assert c.r.prompt.key.startswith("q.") or c.r.state.value != "ask_q"
    assert (c.s.asked[-1] if c.s.asked else None) == pending_question   # same question, nothing consumed
    assert c.r.prompt.text_hi                                          # served in Hindi from now on


def test_no_declines_for_the_session(kn):
    c = _to_offer_in_english_ui(kn)
    c.tap("no", count=False)
    assert c.s.lang == "en" and c.s.lang_offer is None and c.s.lang_offer_declined is True
    assert not c.r.prompt.key.startswith("offer_lang")
    for _ in range(3):                                             # more Hindi: never offered again
        c.say(HI_MORE)
        assert c.s.lang_offer is None and not c.r.prompt.key.startswith("offer_lang")


def test_spoken_yes_and_no_answer_the_offer(kn):
    c = _to_offer_in_english_ui(kn)
    c.say("हाँ")
    assert c.s.lang == "hi" and c.s.lang_offer is None
    d = _to_offer_in_english_ui(kn)
    d.say("नहीं")
    assert d.s.lang == "en" and d.s.lang_offer_declined is True


def test_offer_is_made_once_per_streak(kn):
    c = _to_offer_in_english_ui(kn)
    assert c.s.lang_offer == "hi" and c.s.lang_streak == 0 and c.s.lang_streak_lang is None


def test_tiles_controls_digits_do_not_count(kn):
    c = Conv(kn, lang="en")
    c.say(HI_STORY)                                                 # streak 1
    c.tap("yes")                                                    # tile: ignored
    assert c.s.lang_streak == 1
    c.ctrl(Control.repeat)                                          # control: ignored
    assert c.s.lang_streak == 1
    c.say("३")                                                      # digits: neutral
    assert c.s.lang_streak == 1 and c.s.lang_offer is None
    c.send(kind="status_text", text=HI_MORE)                        # status text: ignored
    assert c.s.lang_streak == 1 and c.s.lang_offer is None


def test_answer_in_session_language_resets_the_streak(kn):
    c = Conv(kn, lang="en")
    c.say(HI_STORY)
    c.say("yes that is right and the money has not come")           # English = session language
    assert c.s.lang_streak == 0 and c.s.lang_offer is None
    c.say(HI_MORE)
    assert c.s.lang_streak == 1 and c.s.lang_offer is None


def test_back_clears_the_offer_and_undoes_the_triggering_answer(kn):
    c = _to_offer_in_english_ui(kn)
    c.ctrl(Control.back)
    assert c.s.lang_offer is None and c.s.lang == "en"
    assert c.r.state.value == "confirm"                             # the answer that triggered it is undone
    assert not c.r.prompt.key.startswith("offer_lang")


def test_back_after_a_yes_still_works(kn):
    c = _to_offer_in_english_ui(kn)
    c.tap("yes", count=False)
    c.ctrl(Control.back)
    assert c.r.state.value == "confirm" and c.s.lang == "hi"        # language stays switched


def test_restart_and_repeat_with_pending_offer(kn):
    c = _to_offer_in_english_ui(kn)
    c.ctrl(Control.repeat)
    assert c.r.prompt.key == "offer_lang.hi" and c.s.lang_offer == "hi"
    c.ctrl(Control.restart)
    assert c.s.lang_offer is None and c.r.state.value == "listen_story"


def test_other_input_dismisses_without_declining(kn):
    c = _to_offer_in_english_ui(kn)
    c.say("बैंक वालों ने कल बुलाया है")                             # no yes/no in it
    assert c.s.lang_offer is None and c.s.lang_offer_declined is False and c.s.lang == "en"


def test_hindi_session_offers_english_and_kannada(kn):
    c = Conv(kn, lang="hi")
    c.say(EN_STORY)
    c.say("yes that is right and the money has not come")
    assert c.r.prompt.key == "offer_lang.en"
    d = Conv(kn, lang="hi")
    d.say(KN_STORY)
    d.say(KN_MORE)
    assert d.r.prompt.key == "offer_lang.kn"
    d.tap("yes", count=False)
    assert d.s.lang == "kn" and d.r.lang == "kn"


def test_two_different_languages_do_not_combine(kn):
    c = Conv(kn, lang="en")
    c.say(HI_STORY)
    c.say(KN_MORE)
    assert c.s.lang_offer is None and c.s.lang_streak == 1 and c.s.lang_streak_lang == "kn"


def test_helper_mode_never_offers(kn):
    c = Conv(kn, lang="hi", helper_mode=True)
    c.type(EN_STORY)
    c.type(EN_MORE)
    assert c.s.lang_offer is None and not c.r.prompt.key.startswith("offer_lang")


def test_no_offer_at_consent_or_after_decision(kn):
    c = Conv(kn, lang="en", consent=False)
    c.say(HI_STORY)
    c.say(HI_MORE)
    assert c.s.lang_offer is None                                    # consent screen: not eligible
    # after a decision: two Hindi answers in an English session still offer nothing
    d = Conv(kn, lang="en")
    d.say("my pension has not come for three months, everyone in the village is affected")
    for _ in range(6):
        if d.s.decision is not None:
            break
        ids = [o.id for o in d.r.options]
        d.tap("yes" if "yes" in ids else ids[0])
    assert d.s.decision is not None
    d.say(HI_STORY)
    d.say(HI_MORE)
    assert d.s.lang_offer is None                                    # after a decision: not eligible


def test_deterministic(kn):
    a = _to_offer_in_english_ui(kn)
    b = _to_offer_in_english_ui(kn)
    assert a.r.model_dump() == b.r.model_dump()
