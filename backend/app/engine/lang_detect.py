"""Which supported language (hi / en / kn) is a spoken or typed answer mostly in? (F16, DECISIONS #72). Pure.

Used only for the language-switch offer: after two consecutive answers mostly in a language
other than the session's, the state machine offers to switch. Detection is by script and a small
word list, never by an LLM:

* Devanagari tokens → hi, Kannada-script tokens → kn (digits of both scripts are ignored).
* Latin tokens → en when in `EN_WORDS`, hi when in `ROMAN_HI_WORDS` (Hinglish), otherwise neutral
  (so "pension", "bank", "KYC", "Aadhaar" and romanised Kannada never swing the result).
* The language is the one holding more than half of the classified tokens, and at least
  `MIN_TOKENS` tokens must be classified. Anything shorter or evenly split → None (neutral:
  it neither extends nor resets the streak).

`next_streak` folds one detection into the (language, count) streak kept on the Session.
"""

from __future__ import annotations

import re

LANGS = ("hi", "en", "kn")
MIN_TOKENS = 2
OFFER_AFTER = 2          # consecutive answers in another language before the offer

_DEV = re.compile("[\u0900-\u0963\u0970-\u097f]+")     # Devanagari without dandas and digits
_KAN = re.compile("[\u0c80-\u0ce5\u0cf0-\u0cff]+")     # Kannada without digits
_LAT = re.compile(r"[a-z]+")

# Unambiguous English function words and common story words. Words that are also Hindi
# ("is", "the", "to", "do", "me", "main", "he", "so") are deliberately left out.
EN_WORDS = frozenset("""
a an and or but for from since with without of in on at by about after before because
i am are was were be been being has have had having not never still already again
my your our their his her its we you they it this that these those there here
what why how when where who which will would can could cannot should
months month years year weeks week days day ago last
stopped stop come came coming get got getting received receive paid pay
money bank account problem help please said told asked tell say
nothing anything everything someone people
""".split())

# Romanised Hindi / Hinglish markers (typed or transliterated by the ASR).
ROMAN_HI_WORDS = frozenset("""
hai hain hoon hun nahi nahin nhi
mera meri mere mujhe mujhko humko hamara hamari hamare apna apni
ka ki ke ko se par pe bhi aur lekin magar
aaya aayi aaye aya ayi gaya gayi gaye raha rahi rahe
kya kyun kyu kab kaise kaisa kitne kitna kuch koi
mahine mahina mahinon saal din hafte baar abhi bahut bohot tak
band ruk ruka ruki bata batao batana boliye bolo karo karna kar diya liya mila mili
wala wali haan ji paisa paise dikkat thi tha yeh woh ye wo
""".split())


def classify_tokens(text: str) -> dict[str, int]:
    """Counts of classified tokens per language (neutral Latin words and digits are not counted)."""
    low = (text or "").lower()
    counts = {"hi": 0, "en": 0, "kn": 0}
    counts["hi"] += len(_DEV.findall(low))
    counts["kn"] += len(_KAN.findall(low))
    for w in _LAT.findall(low):
        if w in EN_WORDS:
            counts["en"] += 1
        elif w in ROMAN_HI_WORDS:
            counts["hi"] += 1
    return counts


def detect_lang(text: str) -> str | None:
    """The language the text is mostly in, or None when too short, mixed evenly or neutral."""
    counts = classify_tokens(text)
    total = sum(counts.values())
    if total < MIN_TOKENS:
        return None
    lang, n = max(counts.items(), key=lambda kv: (kv[1], kv[0]))
    return lang if n * 2 > total else None


def next_streak(streak_lang: str | None, streak: int, current_lang: str, detected: str | None) -> tuple[str | None, int]:
    """Fold one detection into the streak of consecutive answers in the same other language."""
    if detected is None:
        return streak_lang, streak              # neutral: leaves the streak as it was
    if detected == current_lang:
        return None, 0
    if detected == streak_lang:
        return detected, streak + 1
    return detected, 1


__all__ = ["EN_WORDS", "LANGS", "MIN_TOKENS", "OFFER_AFTER", "ROMAN_HI_WORDS", "classify_tokens", "detect_lang",
           "next_streak"]
