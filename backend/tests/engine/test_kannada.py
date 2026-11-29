"""F19 Kannada (DECISIONS #65, #66): normaliser, numbers, redaction, lexicon, engine fields,
language switching, audio paths, prompts lint, golden flows G1/G3 in Kannada."""
import re
from pathlib import Path

import pytest
import yaml

from app.contracts import Control, SessionCreateRequest
from app.engine import audio
from app.engine.extract_rules import extract
from app.engine.normalize import normalize, tokens
from app.engine.numbers import parse_since_months, word_to_int
from app.engine.redact import redact, redact_detail
from app.engine.state_machine import start

from .helpers import NOW, Conv

KN_RE = re.compile(r"[ಀ-೿]")
DATA = Path(__file__).resolve().parents[2] / "app" / "data"


def _kn_share(text: str) -> float:
    letters = re.findall(r"[A-Za-zऀ-ॿಀ-೿]", re.sub(r"\{[^}]*\}", "", text))
    return sum(1 for c in letters if "ಀ" <= c <= "೿") / max(1, len(letters))


# ───────────── normaliser ─────────────

def test_normalize_keeps_kannada():
    assert normalize("ನನ್ನ ಪಿಂಚಣಿ").split()[-1] == "ಪಿಂಚಣಿ" and len(normalize("ನನ್ನ ಪಿಂಚಣಿ").split()) == 2
    assert tokens("ಪಿಂಚಣಿ, ಬಂದಿಲ್ಲ!") == [normalize("ಪಿಂಚಣಿ"), normalize("ಬಂದಿಲ್ಲ")]


def test_normalize_kannada_digits_and_vowel_length():
    assert normalize("೧೨೩") == "123"
    assert normalize("ಮೂರು") == normalize("ಮುರು")          # long/short u fold
    assert normalize("ಏಳು") == normalize("ಎಳು")
    assert normalize("ಪೆನ್ಷನ್") == normalize("ಪೆಂಷನ್")      # half nasal → anusvara
    assert normalize("ಪಾಸ್‌ಬುಕ್") == normalize("ಪಾಸ್ಬುಕ್")   # ZWNJ dropped


# ───────────── numbers ─────────────

@pytest.mark.parametrize("word,n", [
    ("ಸೊನ್ನೆ", 0), ("ಒಂದು", 1), ("ಎರಡು", 2), ("ಮೂರು", 3), ("ನಾಲ್ಕು", 4), ("ಐದು", 5), ("ಆರು", 6),
    ("ಏಳು", 7), ("ಎಂಟು", 8), ("ಒಂಬತ್ತು", 9), ("ಹತ್ತು", 10), ("ಹನ್ನೆರಡು", 12), ("ಹದಿನೈದು", 15),
    ("ಹತ್ತೊಂಬತ್ತು", 19), ("ಇಪ್ಪತ್ತು", 20), ("ಇಪ್ಪತ್ತೊಂದು", 21), ("ಮೂವತ್ತಮೂರು", 33), ("ನಲವತ್ತೈದು", 45),
    ("ಐವತ್ತು", 50), ("ಅರವತ್ತಾರು", 66), ("ಎಪ್ಪತ್ತೇಳು", 77), ("ಎಂಬತ್ತೆಂಟು", 88), ("ತೊಂಬತ್ತೊಂಬತ್ತು", 99),
    ("ನೂರು", 100), ("mooru", 3), ("eradu", 2), ("hattu", 10), ("ippattu", 20),
])
def test_kannada_number_words(word, n):
    assert word_to_int(normalize(word)) == n


def test_kannada_numbers_cover_0_to_100():
    from app.engine.numbers import KN_WORDS
    assert sorted(KN_WORDS) == list(range(0, 101))


def test_kannada_numbers_do_not_shadow_hindi():
    for w, n in {"teen": 3, "do": 2, "das": 10, "saat": 7, "तीन": 3, "बारह": 12}.items():
        assert word_to_int(normalize(w)) == n


@pytest.mark.parametrize("text,months", [
    ("ಮೂರು ತಿಂಗಳಿಂದ", 3), ("ಮೂರು ತಿಂಗಳು", 3), ("೩ ತಿಂಗಳಿಂದ", 3), ("ಆರು ತಿಂಗಳಾಯಿತು", 6),
    ("ಒಂದು ವರ್ಷದಿಂದ", 12), ("ಎರಡು ವರ್ಷದಿಂದ", 24), ("ಒಂದೂವರೆ ವರ್ಷದಿಂದ", 18), ("ಎರಡು ವಾರದಿಂದ", 1),
    ("mooru tingalinda", 3), ("eradu varshadinda", 24),
])
def test_kannada_since(text, months):
    assert parse_since_months(tokens(text), NOW) == months


def test_kannada_month_since():
    # NOW is 29 Nov 2026 → since March = 8 months
    assert parse_since_months(tokens("ಮಾರ್ಚ್‌ನಿಂದ ಬಂದಿಲ್ಲ"), NOW) == 8
    assert parse_since_months(tokens("ಜನವರಿಯಿಂದ"), NOW) == 10


# ───────────── redaction ─────────────

def test_redact_kannada_digits_aadhaar():
    clean, kinds = redact_detail("ನನ್ನ ಆಧಾರ್ ೧೨೩೪ ೫೬೭೮ ೯೦೧೨")
    assert kinds == ["aadhaar"] and "[REDACTED_LAST4:9012]" in clean and "೧೨೩೪" not in clean


def test_redact_kannada_number_words_aadhaar():
    words = "ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು ಆರು ಏಳು ಎಂಟು ಒಂಬತ್ತು ಸೊನ್ನೆ ಒಂದು ಎರಡು"
    clean, kinds = redact_detail(f"ನನ್ನ ನಂಬರ್ {words}")
    assert kinds == ["aadhaar"] and "ಒಂಬತ್ತು" not in clean and "[REDACTED_LAST4:9012]" in clean


def test_redact_kannada_mobile_and_account():
    assert redact_detail("ಮೊಬೈಲ್ ೯೮೭೬೫೪೩೨೧೦")[1] == ["mobile"]
    clean, kinds = redact_detail("ಖಾತೆ ಸಂಖ್ಯೆ ೧೧೧೧೨೨೨೨೩೩೩೩೪")
    assert kinds == ["account"] and clean.endswith("[REDACTED_LAST4:3334]")


@pytest.mark.parametrize("text", ["ಒಟಿಪಿ ೪೫೬೭", "ಓಟಿಪಿ ನಾಲ್ಕು ಐದು ಆರು ಏಳು", "ನನ್ನ ಪಿನ್ ೧೨೩೪", "otp ondu eradu mooru nalku"])
def test_redact_kannada_otp(text):
    clean, kinds = redact_detail(text)
    assert kinds == ["otp"] and "[REDACTED_OTP]" in clean


def test_redact_leaves_kannada_story_alone():
    text = "ನನ್ನ ಪಿಂಚಣಿ ಮೂರು ತಿಂಗಳಿಂದ ಬಂದಿಲ್ಲ"
    assert redact(text) == (text, False)


# ───────────── lexicon ─────────────

KN_UTTERANCES = [
    # (text, expected facts)
    ("ನನ್ನ ವೃದ್ಧಾಪ್ಯ ವೇತನ ಮೂರು ತಿಂಗಳಿಂದ ಬಂದಿಲ್ಲ", {"scheme": "pension_oldage", "symptom": "stopped", "since": 3}),
    ("ನನ್ನ ಪಿಂಚಣಿ ನಿಂತು ಹೋಗಿದೆ", {"scheme": "pension_unknown", "symptom": "stopped"}),
    ("ಪೆನ್ಷನ್ ಬರುತ್ತಿಲ್ಲ", {"scheme": "pension_unknown", "symptom": "stopped"}),
    ("ಮಾಸಾಶನ ಬರ್ತಿಲ್ಲ", {"scheme": "pension_unknown", "symptom": "stopped"}),
    ("ಸಂಧ್ಯಾ ಸುರಕ್ಷಾ ಹಣ ನಿಂತಿದೆ", {"scheme": "pension_oldage", "symptom": "stopped"}),
    ("ವಿಧವಾ ವೇತನ ಒಮ್ಮೆಯೂ ಬಂದಿಲ್ಲ", {"scheme": "pension_widow", "symptom": "never_started"}),
    ("ಅಂಗವಿಕಲ ವೇತನ ಇನ್ನೂ ಬಂದಿಲ್ಲ", {"scheme": "pension_disability", "symptom": "never_started"}),
    ("ಗ್ಯಾಸ್ ಸಿಲಿಂಡರ್ ಪೂರ್ತಿ ಬೆಲೆಗೆ ಸಿಗುತ್ತಿದೆ", {"scheme": "lpg", "symptom": "lpg_full_price"}),
    ("ಗ್ಯಾಸ್ ಸಬ್ಸಿಡಿ ಖಾತೆಗೆ ಬಂದಿಲ್ಲ", {"scheme": "lpg", "symptom": "lpg_subsidy_missing"}),
    ("ಗ್ಯಾಸ್ ಬುಕಿಂಗ್ ಆಗುತ್ತಿಲ್ಲ", {"scheme": "lpg", "symptom": "lpg_booking_blocked"}),
    ("ಪಿಎಂ ಕಿಸಾನ್ ಹಣ ಬಂದಿಲ್ಲ", {"scheme": "pm_kisan", "symptom": "stopped"}),
    ("ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ಕಂತು ನಿಂತಿದೆ", {"scheme": "pm_kisan", "symptom": "stopped"}),
    ("ವಿದ್ಯಾರ್ಥಿ ವೇತನ ಬಂದಿಲ್ಲ", {"scheme": "scholarship", "symptom": "stopped"}),
    ("ಪಿಂಚಣಿ ಪಾಸ್‌ಬುಕ್‌ನಲ್ಲಿ ಬಂದಿದೆ ಆದರೆ ತೆಗೆಯಲು ಆಗುತ್ತಿಲ್ಲ", {"scheme": "pension_unknown", "symptom": "credited_cant_withdraw"}),
    ("ಬ್ಯಾಂಕ್‌ನವರು ಹಣ ತೆಗೆಯಲು ಬಿಡುತ್ತಿಲ್ಲ, ಕೆವೈಸಿ ಅಂತಾರೆ", {"symptom": "credited_cant_withdraw", "bank_said": "kyc"}),
    ("ಬ್ಯಾಂಕ್‌ನವರು ಆಧಾರ್ ಲಿಂಕ್ ಮಾಡಿ ಅಂದರು", {"bank_said": "aadhaar"}),
    ("ಹೆಬ್ಬೆಟ್ಟು ಹತ್ತಲಿಲ್ಲ", {"slot": ("biometric_failed", "finger")}),
    ("ಮುಖ ಸ್ಕ್ಯಾನ್ ಆಗಲಿಲ್ಲ", {"slot": ("biometric_failed", "face")}),
    ("ಇಡೀ ಊರಿನ ಪಿಂಚಣಿ ನಿಂತಿದೆ", {"slot": ("others_affected", "yes")}),
    ("ನನ್ನದು ಮಾತ್ರ", {"slot": ("others_affected", "no")}),
    ("ಹೆಸರು ತಪ್ಪಾಗಿದೆ", {"slot": ("name_mismatch", "yes")}),
    ("ಹೊಸ ಖಾತೆ ತೆರೆದಿದ್ದೇನೆ", {"slot": ("account_changed", "yes")}),
    ("ನನ್ನನ್ನು ಮೃತ ಎಂದು ಬರೆದಿದ್ದಾರೆ", {"slot": ("marked_dead_or_moved", "yes")}),
    ("ನಾನು ಕರ್ನಾಟಕದಿಂದ", {"state": "karnataka"}),
    ("ಕೆನರಾ ಬ್ಯಾಂಕ್", {"bank": "Canara Bank"}),
    # Kanglish (typed by a helper)
    ("nanna pinchani mooru tingalinda bandilla", {"scheme": "pension_unknown", "symptom": "stopped", "since": 3}),
    ("gas cylinder purti bele", {"scheme": "lpg", "symptom": "lpg_full_price"}),
    ("vruddhapya vetana ommeyu bandilla", {"scheme": "pension_oldage", "symptom": "never_started"}),
    # code-mixing: Hindi words in a Kannada sentence and vice versa
    ("ನನ್ನ pension band ho gayi", {"scheme": "pension_unknown", "symptom": "stopped"}),
    ("meri ಪಿಂಚಣಿ ಬಂದಿಲ್ಲ", {"scheme": "pension_unknown", "symptom": "stopped"}),
]


@pytest.mark.parametrize("text,exp", KN_UTTERANCES)
def test_kannada_lexicon(lex, text, exp):
    ex = extract(redact(text)[0], lex, NOW)
    if "scheme" in exp:
        assert ex.scheme and ex.scheme[0] == exp["scheme"], ex.schemes
    if "symptom" in exp:
        assert ex.symptom and ex.symptom[0] == exp["symptom"], ex.symptom
    if "since" in exp:
        assert ex.since_months == exp["since"]
    if "bank_said" in exp:
        assert exp["bank_said"] in [t for t, _ in ex.bank_said]
    if "slot" in exp:
        slot, val = exp["slot"]
        assert ex.slots.get(slot, (None,))[0] == val, ex.slots
    if "state" in exp:
        assert ex.state_code == exp["state"]
    if "bank" in exp:
        assert exp["bank"] in ex.banks


@pytest.mark.parametrize("text,answer", [
    ("ಹೌದು", "yes"), ("ಹೌದು, ಸರಿ", "yes"), ("ಸರಿ ಇದೆ", "yes"), ("houdu", "yes"),
    ("ಇಲ್ಲ", "no"), ("ಸರಿ ಇಲ್ಲ", "no"), ("ತಪ್ಪು", "no"), ("illa", "no"),
    ("ಗೊತ್ತಿಲ್ಲ", "unknown"), ("ನೆನಪಿಲ್ಲ", "unknown"), ("gottilla", "unknown"),
])
def test_kannada_answers(lex, text, answer):
    assert extract(text, lex, NOW).answer[0] == answer


@pytest.mark.parametrize("text,ctrl", [
    ("ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ", "repeat"), ("ಇನ್ನೊಮ್ಮೆ", "repeat"), ("ಹಿಂದೆ", "back"), ("ಹಿಂದೆ ಹೋಗಿ", "back"),
    ("ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ", "restart"), ("ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ", "lang_kn"), ("kannada", "lang_kn"),
    ("ಇಂಗ್ಲಿಷ್", "lang_en"), ("ಹಿಂದಿಯಲ್ಲಿ", "lang_hi"), ("ಮುಂದಿನ ಪ್ರಶ್ನೆ", "skip"),
])
def test_kannada_controls(lex, text, ctrl):
    assert extract(text, lex, NOW).control == ctrl


def test_kannada_control_inside_story_is_not_a_control(lex):
    assert extract("ಹಿಂದೆ ಪಿಂಚಣಿ ಬರುತ್ತಿತ್ತು ಈಗ ಬರುತ್ತಿಲ್ಲ", lex, NOW).control is None


@pytest.mark.parametrize("text,tag", [("ರೇಷನ್ ಕಾರ್ಡ್ ಬೇಕು", "ration"), ("ನರೇಗಾ ಕೆಲಸದ ಹಣ", "mgnrega"),
                                      ("ಸಾಲ ಬೇಕು", "loan"), ("ಆಸ್ಪತ್ರೆ ಖರ್ಚು", "health")])
def test_kannada_out_of_scope(lex, text, tag):
    assert extract(text, lex, NOW).out_of_scope == tag


def test_kannada_off_topic(lex):
    assert extract("ಇವತ್ತು ಕ್ರಿಕೆಟ್ ಸ್ಕೋರ್ ಏನು", lex, NOW).off_topic


# ───────────── audio paths ─────────────

def test_clip_paths_hi_unchanged_kn_segmented():
    assert audio.clip_path_for_key("greet") == "prompts/greet.mp3"
    assert audio.clip_path_for_key("greet", lang="hi") == "prompts/greet.mp3"
    assert audio.clip_path_for_key("greet", lang="kn") == "prompts/kn/greet.mp3"
    assert audio.clip_path_for_key("tile.yes", lang="kn") == "tiles/kn/yes.mp3"
    assert audio.clip_path_for_key("frag.since.3", lang="kn") == "frag/kn/since/3.mp3"
    assert audio.clip_path_for_key("helper.frag.scheme.lpg", lang="kn") == "frag/kn/scheme/helper.lpg.mp3"
    assert audio.clip_path_for_key("cause.BANK_KYC_FROZEN.explain", lang="kn") == "causes/kn/BANK_KYC_FROZEN/explain.mp3"


def test_audio_sequence_per_language(kn):
    k = kn.model_copy(update={"audio_clips": frozenset({"prompts/greet.mp3", "prompts/kn/greet.mp3", "tiles/kn/yes.mp3"})})
    assert audio.sequence(["greet"], k, "hi") == ["/audio/prompts/greet.mp3"]
    assert audio.sequence(["greet"], k, "kn") == ["/audio/prompts/kn/greet.mp3"]
    assert audio.sequence(["greet"], k, "en") == []
    assert audio.sequence(["tell"], k, "kn") == []
    assert audio.tile_audio("yes", k, "kn") == "/audio/tiles/kn/yes.mp3"
    assert audio.tile_audio("yes", k) is None


# ───────────── prompts.yaml lint (raw YAML) ─────────────

def _leaves(raw, prefix=""):
    for k, v in raw.items():
        full = f"{prefix}{k}"
        if isinstance(v, dict) and ("hi" in v or "en" in v):
            yield full, v
        elif isinstance(v, dict):
            yield from _leaves(v, f"{full}.")


def test_every_prompt_has_kannada():
    raw = yaml.safe_load((DATA / "prompts.yaml").read_text(encoding="utf-8"))
    missing = [k for k, v in _leaves(raw) if not str(v.get("kn") or "").strip()]
    assert not missing, missing


def test_kannada_prompts_are_kannada_script_and_short(kn):
    for key, lt in kn.prompts.items():
        assert lt.kn, key
        assert not re.search(r"[ऀ-ॿ]", lt.kn), f"{key}: Devanagari in kn: {lt.kn}"
        assert _kn_share(lt.kn) >= 0.6, f"{key}: kn should be Kannada script: {lt.kn}"
        for sent in re.split(r"[।?!.]+", lt.kn):
            assert len(sent.split()) <= 12, f"{key}: >12 words: {sent}"


# ───────────── engine: fields and language ─────────────

def _all_kn(r):
    assert r.lang == "kn"
    assert r.prompt.text_kn and KN_RE.search(r.prompt.text_kn), r.prompt
    for o in r.options:
        assert o.label_kn, o
    if r.explanation is not None:
        e = r.explanation
        assert e.title_kn and e.office_kn and e.explain.text_kn and e.ask.text_kn
        assert all(d.label_kn for d in e.documents) and all(h.label_kn for h in e.helplines)
    if r.decision is not None:
        assert all(a.check_kn for a in r.decision.alternatives)


def test_start_in_kannada(kn):
    s, r = start(SessionCreateRequest(lang="kn"), kn, NOW, "sid")
    assert s.lang == "kn" and r.lang == "kn" and r.state.value == "consent"
    _all_kn(r)
    assert r.prompt.text_kn == kn.prompts["consent"].kn


def test_hindi_session_still_fills_kn_and_lang(kn):
    s, r = start(SessionCreateRequest(), kn, NOW, "sid")
    assert r.lang == "hi" and r.prompt.text_hi == kn.prompts["consent"].hi
    assert r.prompt.text_kn == kn.prompts["consent"].kn


def test_kn_falls_back_to_hindi_when_missing(kn):
    from app.knowledge import LocalText
    prompts = dict(kn.prompts)
    prompts["consent"] = LocalText(hi=prompts["consent"].hi, en=prompts["consent"].en)
    k = kn.model_copy(update={"prompts": prompts})
    _, r = start(SessionCreateRequest(lang="kn"), k, NOW, "sid")
    assert r.prompt.text_kn == prompts["consent"].hi


def test_lang_switch_hi_kn_en(kn):
    c = Conv(kn)
    c.say("Pension band hai")
    assert c.r.lang == "hi"
    c.send(count=False, kind="control", control=Control.switch_lang, lang_target="kn")
    assert c.s.lang == "kn" and c.r.lang == "kn" and c.state == "confirm"
    _all_kn(c.r)
    c.send(count=False, kind="control", control=Control.switch_lang, lang_target="en")
    assert c.s.lang == "en" and c.r.lang == "en"
    c.ctrl(Control.switch_lang)                     # no target: hi↔en toggle
    assert c.s.lang == "hi"
    c.ctrl(Control.switch_lang)
    assert c.s.lang == "en"


def test_spoken_kannada_lang_control(kn):
    c = Conv(kn)
    c.say("ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ")
    assert c.s.lang == "kn" and c.state == "listen_story"
    c.say("hindi mein")
    assert c.s.lang == "hi"


def test_switch_to_kn_after_decision_shows_kn_explanation(kn):
    c = Conv(kn)
    for t in ["Pension aati hai passbook mein, par bank wale nikalne nahi dete, KYC bolte hain", "Haan"]:
        c.say(t)
    assert c.state == "explain"
    c.send(count=False, kind="control", control=Control.switch_lang, lang_target="kn")
    _all_kn(c.r)
    assert c.r.explanation.title_kn


def test_kannada_extraction_in_hindi_session(kn):
    c = Conv(kn)                                     # hi session, Kannada speech: lexicon runs for all languages
    c.say("ನನ್ನ ಪಿಂಚಣಿ ಬಂದಿಲ್ಲ")
    assert c.state == "confirm" and c.s.slots.scheme == "pension_unknown"


def test_kannada_sensitive_number_interrupts(kn):
    c = Conv(kn, lang="kn")
    r = c.say("ನನ್ನ ಆಧಾರ್ ಸಂಖ್ಯೆ ೧೨೩೪ ೫೬೭೮ ೯೦೧೨")
    assert r.sensitive_interrupt and r.prompt.key == "sensitive"
    assert "೫೬೭೮" not in (r.transcript_redacted or "") and "5678" not in (r.transcript_redacted or "")
    assert r.prompt.text_kn == kn.prompts["sensitive"].kn


# ───────────── golden flows in Kannada ─────────────

KN_VOICE = {
    "G1": (["ನನ್ನ ವೃದ್ಧಾಪ್ಯ ವೇತನ ಮೂರು ತಿಂಗಳಿಂದ ಬಂದಿಲ್ಲ", "ಹೌದು, ಸರಿ", "ನನ್ನದು ಮಾತ್ರ", "ಗೊತ್ತಿಲ್ಲ",
            "ಹೆಬ್ಬೆಟ್ಟು ಹತ್ತಲಿಲ್ಲ"], "PEN_BIOMETRIC_FAIL_VERIFICATION"),
    "G3": (["ಗ್ಯಾಸ್ ಸಿಲಿಂಡರ್ ಈಗ ಪೂರ್ತಿ ಬೆಲೆಗೆ ಸಿಗುತ್ತಿದೆ, ಸಬ್ಸಿಡಿ ಇಲ್ಲ", "ಹೌದು", "ಇಲ್ಲ"], "LPG_NOT_AUTHENTICATED"),
}
KN_TILES = {
    "G1": (["scheme.pension", "symptom.stopped", "yes", "others_affected.no", "unknown", "biometric_failed.finger"],
           "PEN_BIOMETRIC_FAIL_VERIFICATION"),
    "G3": (["scheme.lpg", "symptom.lpg_full_price", "yes", "lpg_auth_done.no"], "LPG_NOT_AUTHENTICATED"),
}


@pytest.mark.parametrize("gid", sorted(KN_VOICE))
def test_kannada_golden_voice(kn, gid):
    turns, cause = KN_VOICE[gid]
    c = Conv(kn, lang="kn")
    for t in turns:
        c.say(t)
        _all_kn(c.r)
    assert c.cause == cause and c.state == "explain" and c.user_turns <= 6
    c.tap("make_slip")
    assert c.state == "slip" and c.r.slip_url
    _all_kn(c.r)


@pytest.mark.parametrize("gid", sorted(KN_TILES))
def test_kannada_golden_tiles(kn, gid):
    taps, cause = KN_TILES[gid]
    c = Conv(kn, lang="kn")
    for t in taps:
        c.tap(t)
        _all_kn(c.r)
    assert c.cause == cause and c.state == "explain" and c.user_turns <= 6
    c.tap("make_slip")
    assert c.state == "slip"


def test_kannada_demo_script_replays(kn):
    from .test_demo_scripts import replay, scripts
    d = next(x for x in scripts(kn) if x.id == "G1-KN")
    for turns in (d.turns, d.turns_misheard):
        cause, n, last = replay(kn, turns, d.lang)
        assert cause == d.expected_cause_id == "PEN_BIOMETRIC_FAIL_VERIFICATION"
        assert last.screen.value == "slip" and last.lang == "kn"
        _all_kn(last)
    assert d.lang == "kn" and replay(kn, d.turns, d.lang)[1] <= 5


# ───────────── speaking a Kannada tile label works like tapping it ─────────────

def test_spoken_kannada_consent_decline(kn):
    c = Conv(kn, consent=False, lang="kn")
    c.say(kn.prompts["consent_no"].kn)
    assert c.state == "exit"


def test_spoken_kannada_consent_accept(kn):
    c = Conv(kn, consent=False, lang="kn")
    c.say(kn.prompts["consent_yes"].kn)
    assert c.state == "listen_story"


@pytest.mark.parametrize("tile,question,check", [
    ("scheme.pension", None, lambda ex: ex.scheme[0] == "pension_unknown"),
    ("scheme.lpg", None, lambda ex: ex.scheme[0] == "lpg"),
    ("scheme.pension_oldage", None, lambda ex: ex.scheme[0] == "pension_oldage"),
    ("scheme.pm_kisan", None, lambda ex: ex.scheme[0] == "pm_kisan"),
    ("symptom.stopped", None, lambda ex: ex.symptom[0] == "stopped"),
    ("symptom.never_started", None, lambda ex: ex.symptom[0] == "never_started"),
    ("symptom.credited_cant_withdraw", None, lambda ex: ex.symptom[0] == "credited_cant_withdraw"),
    ("symptom.lpg_full_price", None, lambda ex: ex.symptom[0] == "lpg_full_price"),
    ("symptom.lpg_subsidy_missing", None, lambda ex: ex.symptom[0] == "lpg_subsidy_missing"),
    ("symptom.lpg_booking_blocked", None, lambda ex: ex.symptom[0] == "lpg_booking_blocked"),
    ("yes", None, lambda ex: ex.answer[0] == "yes"),
    ("no", None, lambda ex: ex.answer[0] == "no"),
    ("unknown", None, lambda ex: ex.answer[0] == "unknown"),
    ("confirm_yes", None, lambda ex: ex.answer[0] == "yes"),
    ("confirm_no", None, lambda ex: ex.answer[0] == "no"),
    ("others_affected.yes", "others_affected", lambda ex: ex.slots["others_affected"][0] == "yes"),
    ("others_affected.no", "others_affected", lambda ex: ex.slots["others_affected"][0] == "no"),
    ("lpg_auth_done.no", "lpg_auth_done", lambda ex: (ex.qslot or ex.slots.get("lpg_auth_done") or ex.answer)[0] == "no"),
    ("lpg_auth_done.tried_failed", "lpg_auth_done", lambda ex: ex.slots["lpg_auth_done"][0] == "tried_failed"),
    ("make_slip", None, lambda ex: ex.make_slip),
    ("fix.scheme", None, lambda ex: ex.fix == "scheme"),
    ("fix.since", None, lambda ex: ex.fix == "since"),
    ("fix.all", None, lambda ex: ex.fix == "all"),
])
def test_spoken_kannada_tile_labels(kn, lex, tile, question, check):
    label = kn.prompts[f"tile.{tile}"].kn
    assert check(extract(label, lex, NOW, question=question)), (tile, label)


@pytest.mark.parametrize("tile", ["face", "both", "no", "finger"])
def test_spoken_biometric_tile_labels(kn, lex, tile):
    ex = extract(kn.prompts[f"tile.biometric_failed.{tile}"].kn, lex, NOW, question="biometric_failed")
    got = ex.slots.get("biometric_failed", (None,))[0] or (ex.answer[0] if ex.answer else None)
    assert got == tile
