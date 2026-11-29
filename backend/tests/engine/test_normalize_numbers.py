"""normalize.py + numbers.py (scout: hindi-normalisation, hindi-number-words)."""
from datetime import datetime, timezone

import pytest

from app.engine.normalize import normalize, tokens
from app.engine.numbers import digit_string, parse_since_months, word_to_int

NOW = datetime(2026, 11, 29, tzinfo=timezone.utc)


@pytest.mark.parametrize("a,b", [
    ("Aadhaar", "aadhar"), ("AADHAR", "adhar"), ("nahee", "nahi"), ("पेन्शन", "पेंशन"),
    ("नहीं", "नहिं"), ("e-KYC", "ekyc"), ("Re-KYC", "rekyc"), ("pension!!", "pension"),
    ("ज़मीन", "जमीन"), ("पाँच", "पांच"), ("Jeevan Pramaan", "jivan praman"), ("phir", "fir"),
    ("budhaapa", "budhapa"), ("waapas", "vapas"),
])
def test_variants_fold_to_same_form(a, b):
    assert normalize(a) == normalize(b)


def test_digits_are_never_folded():
    assert normalize("2000 ki kisht") == "2000 ki kisht"
    assert normalize("११२२") == "1122"


def test_devanagari_tokens_stay_whole():
    assert tokens("पेंशन नहीं आई।") == ["पेंशन", "नहिं", "आइ"]


def test_punctuation_and_danda_removed():
    assert normalize("हाँ, सही है। ok?") == "हां सहि है ok"


@pytest.mark.parametrize("word,n", [
    ("teen", 3), ("तीन", 3), ("do", 2), ("दो", 2), ("barah", 12), ("बारह", 12), ("chhe", 6),
    ("das", 10), ("bees", 20), ("pachas", 50), ("nabbe", 90), ("three", 3), ("12", 12),
])
def test_word_to_int(word, n):
    assert word_to_int(normalize(word)) == n


@pytest.mark.parametrize("text,months", [
    ("teen mahine se nahi aayi", 3), ("तीन महीने से", 3), ("2 saal se", 24), ("do saal", 24),
    ("dedh saal", 18), ("chhe mahine se", 6), ("six months", 6), ("do teen mahine", 3),
    ("saal bhar se", 12), ("pichhle saal se", 12), ("barah mahine", 12), ("8 hafte", 2),
    ("march se nahi aayi", 8), ("मार्च से", 8), ("ek mahine se", 1),
])
def test_since_months(text, months):
    assert parse_since_months(tokens(text), NOW) == months


@pytest.mark.parametrize("text", [
    "pension nahi aayi", "2000 ki kisht nahi aayi", "do baar gaya bank", "paisa de do", "kai mahine se",
])
def test_no_duration(text):
    assert parse_since_months(tokens(text), NOW) is None


def test_digit_string():
    assert digit_string("ek") == "1" and digit_string("nau") == "9" and digit_string("shunya") == "0"
    assert digit_string("bank") is None and digit_string("sau") is None
