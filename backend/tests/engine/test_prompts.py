"""prompts.yaml lint: hi + en everywhere, Devanagari Hindi, ≤12-word sentences, female persona,
every key the engine can emit exists."""
import re

from app.engine.questions import QUESTIONS, SINCE_TILES
from app.engine.state_machine import ICONS, SCHEME_TILES, STORY_TILES, SYMPTOM_TILES

REQUIRED = """greet consent consent_yes consent_no confirm retry_1 retry_tiles sensitive off_topic status_ask
explain_intro unsure state_side slip_ready mic_explain mic_denied no_speech_support example_story ask_scheme
confirm_what_wrong out_of_scope multi_problem contradiction thinking network_lost network_retry explain_ready
practice_intro form_ready slip_saved another_problem done_followup did_it_work did_it_work_yes repeat_hint
back_hint restart_confirm session_lost rate_limited noise_hint tell ask_symptom ask_since confirm_q exit
another_queued tell_queued nothing_to_undo done""".split()
MALE = re.compile(r"करूँगा|करूंगा|करता हूँ|करता हूं|रहा हूँ|रहा हूं|karunga|karta hoon|bataunga|dunga")


def test_required_keys(kn):
    missing = [k for k in REQUIRED if k not in kn.prompts]
    assert not missing, missing
    for q in QUESTIONS:
        assert q.prompt_key in kn.prompts


def test_every_tile_has_label(kn):
    ids = list(STORY_TILES) + list(SCHEME_TILES) + [t for v in SYMPTOM_TILES.values() for t in v]
    ids += [t for q in QUESTIONS for t, _ in q.tiles] + [t for t, _ in SINCE_TILES]
    ids += ["fix.scheme", "fix.since", "fix.all", "status.no", "make_slip", "replay", "another.yes", "another.no",
            "oos.tell", "oos.done", "restart", "confirm_yes", "confirm_no"]
    for t in ids:
        assert f"tile.{t}" in kn.prompts or f"tile.{t.split('.')[-1]}" in kn.prompts, t


def test_frags_cover_all_values(kn):
    from typing import get_args

    from app.contracts import SchemeValue, SymptomValue
    for v in get_args(SchemeValue):
        assert f"frag.scheme.{v}" in kn.prompts and f"helper.frag.scheme.{v}" in kn.prompts
    for v in get_args(SymptomValue):
        assert f"frag.tail.{v}" in kn.prompts
    for n in range(1, 25):
        assert f"frag.since.{n}" in kn.prompts


def test_hindi_is_devanagari_and_short(kn):
    for key, lt in kn.prompts.items():
        assert lt.hi.strip() and lt.en.strip(), key
        letters = re.findall(r"[A-Za-z\u0900-\u097F]", re.sub(r"\{[^}]*\}", "", lt.hi))
        dev = [c for c in letters if "ऀ" <= c <= "ॿ"]
        assert len(dev) >= 0.6 * len(letters), f"{key}: Hindi should be Devanagari: {lt.hi}"
        for sent in re.split(r"[।?!.]+", lt.hi):
            assert len(sent.split()) <= 12, f"{key}: >12 words: {sent}"


def test_female_persona(kn):
    for key, lt in kn.prompts.items():
        assert not MALE.search(lt.hi), key


def test_tile_icons_from_frontend_list():
    allowed = set("old user users flame wheat landmark id-card book-open file-text camera smartphone stamp map "
                  "clipboard-list check x circle-help phone printer mic".split())
    assert set(ICONS.values()) <= allowed
